"""本地开发入口。主机和端口使用 UVICORN_HOST、UVICORN_PORT 配置。"""

import os

import uvicorn

from app.core.config import BASE_DIR

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=os.getenv("UVICORN_HOST", "127.0.0.1"),
        port=int(os.getenv("UVICORN_PORT", "8000")),
        reload=True,
        reload_dirs=[str(BASE_DIR / "app")],
    )
