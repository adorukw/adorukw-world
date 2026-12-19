import os
from tempfile import TemporaryDirectory

import pytest
from fastapi.testclient import TestClient

# 在导入应用及 Alembic 前固定临时测试目录，避免写入站点数据库。
sandbox = TemporaryDirectory()
os.environ.update(
    DATABASE_URL=f"sqlite+aiosqlite:///{sandbox.name}/test.db",
    UPLOAD_DIR=f"{sandbox.name}/uploads",
    AUTO_MIGRATE="true",
    AI_URL="",
    AI_MODEL="",
    AI_KEY="",
    DOCS="true",
    AUTH_DIR=f"{sandbox.name}/instance",
    COOKIE_SECURE="false",
    UPLOADS="true",
    UPLOAD_URL_PREFIX="/adoru-world",
)


@pytest.fixture(scope="session")
def client():
    from app.main import app
    from app.modules.auth.store import SETUP_FILE

    with TestClient(app, headers={"X-Adoru-Request": "1"}) as http:
        res = http.post(
            "/api/v2/auth/setup",
            json={
                "username": "tester",
                "password": "only-for-unit-tests",
                "code": SETUP_FILE.read_text().strip(),
            },
        )
        assert res.status_code == 201, res.text
        assert not SETUP_FILE.exists()
        assert (
            "HttpOnly" in res.headers["set-cookie"]
            and "SameSite=strict" in res.headers["set-cookie"]
        )
        yield http


@pytest.fixture
def guest(client):
    from app.main import app

    return TestClient(app, headers={"X-Adoru-Request": "1"})
