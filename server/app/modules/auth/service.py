import secrets

from app.common.errors import DomainError

from . import security, store


def setup(data, previous):
    with store.connect(write=True) as db:
        if not store.empty(db):
            raise DomainError("管理员已初始化", 409)
        code = store.SETUP_FILE.read_text().strip()
        if not code or not secrets.compare_digest(
            code.encode(), data.code.get_secret_value().encode()
        ):
            raise DomainError("初始化码无效", 403)
        password_hash = security.hash_password(data.password.get_secret_value())
        user = store.insert_user(db, data.username, password_hash, "admin")
        token = store.issue(db, user.id, previous)
        user = store.account(db, user.id)
    store.SETUP_FILE.unlink(missing_ok=True)
    return user, token


def login(data, previous):
    security.check_attempts(data.username)
    with store.connect() as db:
        row = db.execute(
            "SELECT id,password_hash FROM users WHERE username=? AND active=1", (data.username,)
        ).fetchone()
    if not security.matches(data.password.get_secret_value(), row and row["password_hash"]):
        raise DomainError("用户名或密码错误，或账户已停用", 401)
    with store.connect(write=True) as db:
        # 密码计算期间账户可能已被重置或停用。
        if not db.execute(
            "SELECT 1 FROM users WHERE id=? AND password_hash=? AND active=1",
            (row["id"], row["password_hash"]),
        ).fetchone():
            raise DomainError("账户已变更，请重新登录", 401)
        token = store.issue(db, row["id"], previous)
        user = store.account(db, row["id"])
    security.clear_attempts(data.username)
    return user, token


def change_password(user, data):
    security.check_attempts(user.username)
    with store.connect() as db:
        row = db.execute("SELECT password_hash FROM users WHERE id=?", (user.id,)).fetchone()
    if not row or not security.matches(data.current_password.get_secret_value(), row[0]):
        raise DomainError("原密码错误", 403)
    encoded = security.hash_password(data.password.get_secret_value())
    with store.connect(write=True) as db:
        if not db.execute(
            "UPDATE users SET password_hash=?, updated_at=CURRENT_TIMESTAMP WHERE id=? AND password_hash=?",
            (encoded, user.id, row[0]),
        ).rowcount:
            raise DomainError("账户已变更，请重新登录", 401)
        store.revoke(db, user.id)
    security.clear_attempts(user.username)


def check_actor(db, actor_id, target_id=None):
    if target_id == actor_id:
        raise DomainError("不能在用户管理中修改或删除自己，请使用修改密码功能", 409)
    actor = store.account(db, actor_id)
    if not actor.active or actor.role != "admin":
        raise DomainError("需要管理员权限", 403)


def create_user(actor, data):
    encoded = security.hash_password(data.password.get_secret_value())
    with store.connect(write=True) as db:
        check_actor(db, actor.id)
        return store.insert_user(db, data.username, encoded, data.role)


def update_user(actor, user_id, data):
    if not data.model_fields_set:
        raise DomainError("没有需要更新的字段")
    if not data.model_fields_set.intersection({"role", "active", "password"}):
        with store.connect(write=True) as db:
            check_actor(db, actor.id)
            return update_profile(db, user_id, data)
    encoded = security.hash_password(data.password.get_secret_value()) if data.password else None
    with store.connect(write=True) as db:
        check_actor(db, actor.id, user_id)
        store.account(db, user_id)
        db.execute(
            """UPDATE users SET updated_at=CURRENT_TIMESTAMP, role=coalesce(?,role), active=coalesce(?,active),
                      password_hash=coalesce(?,password_hash) WHERE id=?""",
            (data.role, data.active, encoded, user_id),
        )
        store.revoke(db, user_id)
        user = update_profile(db, user_id, data)
    security.clear_attempts(user.username)
    return user


def delete_user(actor, user_id):
    with store.connect(write=True) as db:
        check_actor(db, actor.id, user_id)
        store.account(db, user_id)
        db.execute("DELETE FROM users WHERE id=?", (user_id,))


def update_profile(db, user_id, data):
    for field in ("nickname", "avatar", "bio"):
        if field in data.model_fields_set:
            db.execute(
                f"UPDATE users SET {field}=?,updated_at=CURRENT_TIMESTAMP WHERE id=?",
                (getattr(data, field), user_id),
            )
    return store.account(db, user_id)
