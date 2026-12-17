"""uv run python -m scripts.import_all backup.zip [--dry-run] [--clear]"""

import argparse
import asyncio
import json
import shutil
import zipfile
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

from app.core.config import UPLOAD_DIR
from app.core.database import async_session, init_db
from app.modules.media.storage import local_path
from scripts.backup import restore, upgrade_legacy, validate


def read_manifest(archive):
    manifest = json.loads(archive.read("manifest.json"))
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


async def import_main(zip_path, clear=False, dry_run=False):
    with zipfile.ZipFile(zip_path) as archive:
        data, files = read_manifest(archive)
        print(f"已校验 {sum(map(len, data.values()))} 条记录，{len(files)} 个媒体文件")
        if dry_run:
            return
        await init_db()
        async with async_session() as db:
            await restore(db, data, clear)
            with stage_files(archive, files):
                await db.commit()
    print("导入完成")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="导入已验证的备份")
    parser.add_argument("input")
    parser.add_argument("--dry-run", action="store_true", help="仅校验，不迁移、不写入")
    parser.add_argument(
        "--clear", action="store_true", help="在同一事务中替换现有数据，保留无关上传文件"
    )
    args = parser.parse_args()
    asyncio.run(import_main(args.input, args.clear, args.dry_run))
