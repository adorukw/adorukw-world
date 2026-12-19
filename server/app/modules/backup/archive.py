"""命令行和管理页共用 ZIP 协议与媒体文件回滚。"""

import json
import shutil
import zipfile
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

from app.core.config import UPLOAD_DIR
from app.modules.media.storage import inline_paths, local_path

from .data import upgrade_legacy, validate


def media_paths(data):
    urls = {row["file_path"] for row in data["medias"]}
    urls.update(
        row.get("cover_image") for key in ("posts", "dexs", "postCategories") for row in data[key]
    )
    # 补齐正文中直接粘贴的本站上传地址，包括旧版未登记到媒体库的插图。
    for key, fields in (
        ("posts", ("content", "description")),
        ("postRevisions", ("content",)),
        ("dexLogs", ("content",)),
        ("dexs", ("summary", "comment", "private_note")),
    ):
        for row in data.get(key, []):
            for field in fields:
                yield from inline_paths(row.get(field) or "")
    for url in sorted(filter(None, urls)):
        path = local_path(url)
        if path:
            yield path


def write_archive(out, data):
    missing = []
    manifest = dict(
        version="1.1", project="AdoruWorld", exportedAt=datetime.now(timezone.utc), data=data
    )
    with zipfile.ZipFile(out, "x", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(
            "manifest.json", json.dumps(manifest, ensure_ascii=False, default=datetime.isoformat)
        )
        for path in sorted(set(media_paths(data))):
            if path.is_file():
                archive.write(path, Path("uploads") / path.relative_to(UPLOAD_DIR))
            else:
                missing.append(path)
    return missing


def read_manifest(archive):
    manifest = json.loads(archive.read("manifest.json"))
    if manifest.get("project", "AdoruWorld") != "AdoruWorld":
        raise ValueError("备份来自其他项目")
    if manifest.get("version") not in {"1.0", "1.1"}:
        raise ValueError("不支持的备份版本")
    data = manifest["data"]
    if manifest["version"] == "1.0":
        upgrade_legacy(data)
    validate(data)
    files = {}
    for entry in archive.infolist():
        if entry.filename == "manifest.json" or entry.is_dir():
            continue
        target = local_path(entry.filename) or local_path("/" + entry.filename)
        if not target or ".." in Path(entry.filename).parts or target in files:
            raise ValueError(f"非法或重复的媒体路径 {entry.filename}")
        files[target] = entry
    return data, files


@contextmanager
def stage_files(archive, files):
    """仅替换清单内的文件。若数据库提交失败，在退出时恢复被覆盖的文件。"""
    if not files:
        yield
        return
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=UPLOAD_DIR) as staging:
        changes = []
        try:
            for i, (target, entry) in enumerate(files.items()):
                temp = Path(staging) / str(i)
                with archive.open(entry) as src, temp.open("wb") as dest:
                    shutil.copyfileobj(src, dest)
                target.parent.mkdir(parents=True, exist_ok=True)
                previous = target.replace(temp.with_suffix(".old")) if target.is_file() else None
                changes.append((target, previous))
                temp.replace(target)
            yield
        except BaseException:
            for target, previous in reversed(changes):
                if previous:
                    previous.replace(target)
                elif target.is_file():
                    target.unlink()
            raise
