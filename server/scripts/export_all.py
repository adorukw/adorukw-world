"""uv run python -m scripts.export_all [-o backup.zip]"""

import argparse
import asyncio
from datetime import datetime
from pathlib import Path

from app.core.config import BASE_DIR
from app.core.database import async_session, init_db
from app.modules.backup.archive import write_archive
from app.modules.backup.data import collect_data


async def export(output_path):
    await init_db()
    async with async_session() as db:
        data = await collect_data(db)
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    for missing in write_archive(out, data):
        print(f"缺少媒体文件 {missing}")
    print(f"已导出 {sum(map(len, data.values()))} 条记录至 {out}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="导出数据库与媒体文件")
    parser.add_argument(
        "-o",
        "--output",
        default=BASE_DIR / "exports" / f"adoruworld-{datetime.now():%Y%m%d-%H%M%S}.zip",
    )
    asyncio.run(export(parser.parse_args().output))
