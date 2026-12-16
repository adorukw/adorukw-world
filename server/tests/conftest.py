import os
from tempfile import TemporaryDirectory

import pytest
from fastapi.testclient import TestClient

# 在导入应用及 Alembic 前固定测试目录，永远不连接开发数据库。
sandbox = TemporaryDirectory()
os.environ.update(
    DATABASE_URL=f"sqlite+aiosqlite:///{sandbox.name}/test.db",
    UPLOAD_DIR=f"{sandbox.name}/uploads",
    AUTO_MIGRATE="true",
    DOCS="true",
    LEGACY_API="true",
    UPLOADS="true",
    UPLOAD_URL_PREFIX="/adoru-world",
)


@pytest.fixture(scope="session")
def client():
    from app.main import app

    with TestClient(app) as http:
        yield http
