import hashlib
from pathlib import Path
from uuid import uuid4

from sqlalchemy import select
from starlette.concurrency import run_in_threadpool

from app.shared.errors import DomainError
from app.shared.repository import references, save
from app.modules import Media, MediaTag

from . import storage
from .schema import MediaCreate, MediaUpdate


def fingerprint(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


async def write(db, data: MediaCreate | MediaUpdate, media: Media | None = None):
    values = data.model_dump(exclude_unset=media is not None)
    if "file_path" in values:
        path = storage.local_path(values["file_path"])
        if not path or not path.is_file():
            raise DomainError("请选择已上传的文件")
        values["extension"] = path.suffix.lower()
        if values["extension"] not in storage.EXTENSIONS.get(values["media_type"], set()):
            raise DomainError("文件类型和扩展名不一致")
        values["file_size"] = path.stat().st_size
        values["file_hash"] = await run_in_threadpool(fingerprint, path)
        existing = await db.scalar(select(Media).where(Media.file_hash == values["file_hash"]))
        if existing and existing.deleted_at:
            raise DomainError("该文件已在回收站，请先恢复", 409)
        if existing:
            raise DomainError(f"媒体库中已有「{existing.title}」，请直接复用", 409)
    if "tag_ids" in values:
        values["tags"] = await references(db, MediaTag, values.pop("tag_ids"))
    return await save(db, media or Media(), values)


async def upload(db, file, cover):
    if cover and Path(file.filename or "").suffix.lower() not in storage.EXTENSIONS["image"]:
        raise DomainError("封面必须是图片", 415)
    info = await run_in_threadpool(storage.store, file.file, file.filename or "", file.content_type)
    path = storage.local_path(info.file_path)
    # 只移除本次请求刚写入的临时副本，不删除原始文件。
    duplicates = await db.scalars(select(Media).where(Media.file_hash == info.file_hash))
    for item in duplicates:
        original = storage.local_path(item.file_path)
        if original and original.is_file() and item.media_type == info.media_type:
            path.unlink(missing_ok=True)
            if item.deleted_at:
                raise DomainError("该文件已在回收站，请先恢复", 409)
            info.file_path = item.file_path
            info.extension = item.extension
            info.mime_type = item.mime_type
            info.reused = True
            return info
    if cover:
        row = Media(
            title=info.original_name,
            slug="cover-" + uuid4().hex,
            meta_data=info.metadata,
            **info.model_dump(exclude={"metadata", "reused"}),
        )
        db.add(row)
        try:
            await db.commit()
        except Exception:
            path.unlink(missing_ok=True)
            raise
    return info
