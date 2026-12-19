import hashlib
import logging
import re
import uuid
from io import BytesIO
from pathlib import Path
from typing import BinaryIO

import mutagen
from PIL import Image, ImageOps

from app.common.errors import DomainError
from app.core.config import UPLOAD_DIR, UPLOAD_URL_PREFIX, settings

from .enums import EXTENSIONS
from .schema import MediaUploadResponse

log = logging.getLogger(__name__)
CHUNK_SIZE = 1024 * 1024


def local_path(url: str) -> Path | None:
    """只解析本站上传目录中的路径，兼容早期无站点前缀的记录。"""
    for prefix in (f"{UPLOAD_URL_PREFIX}/uploads/", "/uploads/", "uploads/"):
        if url.startswith(prefix):
            path = (UPLOAD_DIR / url.removeprefix(prefix)).resolve()
            if path.is_relative_to(UPLOAD_DIR) and path != UPLOAD_DIR:
                return path
    return None


SUPPORTED = set().union(*EXTENSIONS.values())


def inline_paths(text):
    """定位上传器生成的正文地址，供磁盘检查和 ZIP 归档使用。"""
    for link in re.findall(r"/uploads/media/[\w-]+/[\w-]+\.[A-Za-z0-9]+", text):
        if Path(link).suffix.lower() in SUPPORTED and (path := local_path(link)):
            yield path


def thumbnail(url, kind):
    path = local_path(url)
    if kind != "image" or not path or not path.is_file():
        raise DomainError("缩略图不可用", 404)
    try:
        with Image.open(path) as image:
            if image.width * image.height > 24000000:
                raise DomainError("图片过大，请查看原图", 413)
            image.thumbnail((256, 256))
            out = BytesIO()
            ImageOps.exif_transpose(image).save(out, format="WEBP", quality=82)
            return out.getvalue()
    except (OSError, ValueError, Image.DecompressionBombError) as exc:
        raise DomainError("无法生成缩略图", 415) from exc


def metadata(path: Path, kind: str) -> dict:
    try:
        if kind == "image":
            with Image.open(path) as img:
                return dict(width=img.width, height=img.height, format=img.format, mode=img.mode)
        if kind == "audio":
            audio = mutagen.File(path)
            if audio:
                info = audio.info
                fields = {
                    k.lower(): str(v[0])
                    for k, v in (audio.tags or {}).items()
                    if isinstance(v, list) and v
                }
                fields.update(
                    duration=int(getattr(info, "length", 0)),
                    bitrate=getattr(info, "bitrate", 0),
                    channels=getattr(info, "channels", 0),
                )
                return fields
        if kind == "book":
            return {"pages": 0, "chapters": 0}
    except (OSError, ValueError, mutagen.MutagenError, Image.DecompressionBombError):
        log.warning("无法提取媒体信息 %s", path.name)
    return {}


def store(stream: BinaryIO, filename: str, mime: str | None) -> MediaUploadResponse:
    if not settings.uploads:
        raise DomainError("上传已关闭", 403)
    ext = Path(filename).suffix.lower()
    kind = next((key for key, exts in EXTENSIONS.items() if ext in exts), None)
    if not kind:
        raise DomainError("不支持的文件类型", 415)
    relative = f"media/{kind}/{uuid.uuid4().hex}{ext}"
    path = UPLOAD_DIR / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    hasher = hashlib.sha256()
    size = 0
    try:
        with path.open("xb") as output:
            while chunk := stream.read(CHUNK_SIZE):
                size += len(chunk)
                if size > settings.max_upload_bytes:
                    raise DomainError("文件过大", 413)
                hasher.update(chunk)
                output.write(chunk)
        return MediaUploadResponse(
            original_name=Path(filename).name[:255],
            file_hash=hasher.hexdigest(),
            file_path=f"{UPLOAD_URL_PREFIX}/uploads/{relative}",
            file_size=size,
            mime_type=mime or "application/octet-stream",
            extension=ext,
            media_type=kind,
            metadata=metadata(path, kind),
        )
    except Exception:
        path.unlink(missing_ok=True)
        raise
