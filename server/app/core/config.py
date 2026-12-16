"""启动时读取配置。进程环境优先于本地 .env 文件。"""

import os
import tomllib
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel, Field

BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")
VERSION = tomllib.loads((BASE_DIR / "pyproject.toml").read_text())["project"]["version"]
API_PREFIX = "/api/v2"
LEGACY_PREFIX = "/api/v1"
PROJECT_NAME = "AdoruWorld"
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite+aiosqlite:///{BASE_DIR}/adoruworld.db")
UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", BASE_DIR / "uploads")).resolve()
UPLOAD_URL_PREFIX = os.getenv("UPLOAD_URL_PREFIX", "/adoru-world").rstrip("/")
CORS_ORIGINS = [s.strip() for s in os.getenv("CORS_ORIGINS", "").split(",") if s.strip()]


class Settings(BaseModel):
    docs: bool = True
    legacy_api: bool = True
    auto_migrate: bool = True
    uploads: bool = True
    max_upload_bytes: int = Field(64 * 1024 * 1024, gt=0)


settings = Settings.model_validate(
    {key: os.environ[key.upper()] for key in Settings.model_fields if key.upper() in os.environ}
)
