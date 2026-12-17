"""uv run python -m scripts.export_all [-o backup.zip]"""

import argparse
import asyncio
import json
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from app.core.config import BASE_DIR, UPLOAD_DIR
from app.core.database import init_db
from app.modules.media.storage import local_path
from scripts.backup import collect_data


def media_paths(data):
    urls = {row["file_path"] for row in data["medias"]}
    urls.update(
        row.get("cover_image") for key in ("posts", "dexs", "postCategories") for row in data[key]
    )
    for url in sorted(filter(None, urls)):
        path = local_path(url)
        if path:
            yield path


async def export(output_path):
    await init_db()
    data = await collect_data()
    manifest = dict(
        version="1.1", project="AdoruWorld", exportedAt=datetime.now(timezone.utc), data=data
    )
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "x", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(
            "manifest.json", json.dumps(manifest, ensure_ascii=False, default=datetime.isoformat)
        )
        for path in sorted(set(media_paths(data))):
            if path.is_file():
                archive.write(path, Path("uploads") / path.relative_to(UPLOAD_DIR))
            else:
                print(f"缺少媒体文件 {path}")
    print(f"已导出 {sum(map(len, data.values()))} 条记录至 {out}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="导出数据库与媒体文件")
    parser.add_argument(
        "-o",
        "--output",
        default=BASE_DIR / "exports" / f"adoruworld-{datetime.now():%Y%m%d-%H%M%S}.zip",
    )
    asyncio.run(export(parser.parse_args().output))
