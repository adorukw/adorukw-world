"""仅供持有身份库文件权限的服务器维护者重置已启用管理员的密码。"""

import argparse
from getpass import getpass

from pydantic import TypeAdapter, ValidationError

from app.shared.errors import DomainError
from app.modules.auth import security, store
from app.modules.auth.schema import PASSWORD_MAX, PASSWORD_MIN, Password


def reset(username, password):
    secret = TypeAdapter(Password).validate_python(password)
    encoded = security.hash_password(secret.get_secret_value())
    with store.connect(write=True) as db:
        row = db.execute(
            "SELECT id FROM users WHERE username=? AND active=1 AND role='admin'",
            (username.strip().lower(),),
        ).fetchone()
        if not row:
            raise DomainError("没有找到已启用的管理员")
        db.execute(
            "UPDATE users SET password_hash=?,updated_at=CURRENT_TIMESTAMP WHERE id=?",
            (encoded, row["id"]),
        )
        store.revoke(db, row["id"])


def main():
    parser = argparse.ArgumentParser(description="重置管理员密码并注销全部会话")
    parser.add_argument("username", help="现有管理员用户名")
    args = parser.parse_args()
    if not store.DATABASE.is_file():
        raise SystemExit("找不到身份库，请检查 AUTH_DIR 并确认服务已初始化。")
    length = f"{PASSWORD_MIN} 至 {PASSWORD_MAX} 个字符"
    password = getpass(f"新密码（{length}）: ")
    if password != getpass("再次输入新密码: "):
        raise SystemExit("两次密码不一致")
    try:
        reset(args.username, password)
    except ValidationError:
        raise SystemExit(f"密码长度应为 {length}") from None
    except DomainError as exc:
        raise SystemExit(str(exc)) from None
    print("密码已重置，该账户的所有会话已注销。")


if __name__ == "__main__":
    main()
