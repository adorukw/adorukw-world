"""独立的开发库、身份、媒体目录与端口。"""

import os
from pathlib import Path

import uvicorn

if __name__ == "__main__":
    folder = Path(__file__).resolve().parents[1] / ".development"
    folder.mkdir(mode=0o700, exist_ok=True)
    os.environ.update(
        DATABASE_URL=f"sqlite+aiosqlite:///{folder}/content.db",
        AUTH_DIR=str(folder / "instance"),
        UPLOAD_DIR=str(folder / "uploads"),
        ISOLATED="true",
        AI_URL="",
        AI_KEY="",
        AI_MODEL="",
        COOKIE_SECURE="false",
        AUTO_MIGRATE="true",
    )
    uvicorn.run("app.main:app", host="127.0.0.1", port=8001, reload=True, reload_dirs=["app"])
