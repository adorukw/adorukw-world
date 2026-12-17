"""uv run python -m scripts.import_all backup.zip [--dry-run] [--clear]"""

import argparse
import asyncio
import zipfile

from app.core.database import async_session, init_db
from app.modules.backup.archive import read_manifest, stage_files
from app.modules.backup.data import restore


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
