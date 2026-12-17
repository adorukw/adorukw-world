"""独立的身份库。内容导入、导出和演示数据脚本都不接触账号及会话。"""

import os
import secrets
import sqlite3
from contextlib import contextmanager
from time import time
from uuid import uuid4

from app.common.errors import DomainError
from app.core.config import AUTH_DIR, UPLOAD_DIR, settings

from .schema import User
from .security import digest

DATABASE = AUTH_DIR / "accounts.db"
SETUP_FILE = AUTH_DIR / "setup-code"
PUBLIC_COLUMNS = (
    "id, username, role, active, nickname, avatar, bio, created_at, updated_at, last_login_at"
)


@contextmanager
def connect(write=False):
    db = sqlite3.connect(DATABASE, timeout=5)
    db.row_factory = sqlite3.Row
    try:
        db.execute("PRAGMA foreign_keys=ON")
        if write:
            # 先取得写锁，串行化首次建号及管理员相互修改权限的操作。
            db.execute("BEGIN IMMEDIATE")
        with db:
            yield db
    except sqlite3.IntegrityError as exc:
        raise DomainError("用户名已存在", 409) from exc
    finally:
        db.close()


def initialize():
    if AUTH_DIR.is_relative_to(UPLOAD_DIR):
        raise RuntimeError("AUTH_DIR 不能在公开上传目录中")
    AUTH_DIR.mkdir(mode=0o700, parents=True, exist_ok=True)
    DATABASE.touch(mode=0o600, exist_ok=True)
    with connect(write=True) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY, username TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('admin','user')), active INTEGER NOT NULL DEFAULT 1)""")
        # 身份库独立于内容库，升级旧账户时不推测过去的注册时间。
        columns = {row[1] for row in db.execute("PRAGMA table_info(users)")}
        for field in ("nickname", "avatar", "bio", "created_at", "updated_at", "last_login_at"):
            if field not in columns:
                db.execute(f"ALTER TABLE users ADD COLUMN {field} TEXT")
        db.execute("""CREATE TABLE IF NOT EXISTS sessions (
            digest TEXT PRIMARY KEY, user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            expires INTEGER NOT NULL)""")
        db.execute("CREATE INDEX IF NOT EXISTS session_user ON sessions(user_id)")
        db.execute("DELETE FROM sessions WHERE expires <= ?", (int(time()),))
        if not empty(db):
            SETUP_FILE.unlink(missing_ok=True)
        elif not SETUP_FILE.exists():
            fd = os.open(SETUP_FILE, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, "w") as out:
                out.write(secrets.token_urlsafe(32) + "\n")


def empty(db):
    return not db.execute("SELECT 1 FROM users LIMIT 1").fetchone()


def account(db, user_id):
    row = db.execute(f"SELECT {PUBLIC_COLUMNS} FROM users WHERE id=?", (user_id,)).fetchone()
    if not row:
        raise DomainError("账户不存在", 404)
    return User(**row)


def insert_user(db, username, password_hash, role):
    user_id = str(uuid4())
    db.execute(
        "INSERT INTO users(id, username, password_hash, role,created_at,updated_at) VALUES(?,?,?,?,CURRENT_TIMESTAMP,CURRENT_TIMESTAMP)",
        (user_id, username, password_hash, role),
    )
    return account(db, user_id)


def current(token: str | None):
    if not token:
        return None
    with connect() as db:
        row = db.execute(
            f"""SELECT {PUBLIC_COLUMNS} FROM users
            JOIN sessions ON users.id = sessions.user_id
            WHERE digest=? AND expires>? AND active=1""",
            (digest(token), int(time())),
        ).fetchone()
        return User(**row) if row else None


def issue(db, user_id, previous):
    db.execute("UPDATE users SET last_login_at=CURRENT_TIMESTAMP WHERE id=?", (user_id,))
    token = secrets.token_urlsafe(32)
    now = int(time())
    db.execute("DELETE FROM sessions WHERE expires<=? OR digest=?", (now, digest(previous or "")))
    db.execute(
        "INSERT INTO sessions VALUES (?,?,?)",
        (digest(token), user_id, now + settings.session_hours * 3600),
    )
    return token


def revoke(db, user_id):
    db.execute("DELETE FROM sessions WHERE user_id=?", (user_id,))
