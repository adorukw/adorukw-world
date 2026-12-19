from typing import Annotated

from fastapi import Depends
from fastapi.security import APIKeyCookie, APIKeyHeader

from app.common.errors import DomainError
from app.core.config import settings

from . import store
from .schema import User

COOKIE = "adoru_dev_session" if settings.isolated else "adoru_session"
Token = Annotated[str | None, Depends(APIKeyCookie(name=COOKIE, auto_error=False))]
WriteHeader = Annotated[
    str | None,
    Depends(APIKeyHeader(name="X-Adoru-Request", auto_error=False, description="写入请求请填入 1")),
]


def verify_write(header: WriteHeader):
    # 浏览器跨站发送自定义请求头须先通过 CORS 预检。
    if header != "1":
        raise DomainError("缺少有效的请求标识", 403)


def identify(token: Token):
    return store.current(token)


Viewer = Annotated[User | None, Depends(identify)]


def require_user(viewer: Viewer):
    if not viewer:
        raise DomainError("请先登录", 401)
    return viewer


Account = Annotated[User, Depends(require_user)]


def require_admin(viewer: Viewer):
    user = require_user(viewer)
    if user.role != "admin":
        raise DomainError("需要管理员权限", 403)
    return user


Admin = Annotated[User, Depends(require_admin)]
