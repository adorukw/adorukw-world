from typing import Annotated

from fastapi import APIRouter, Query, Response

from app.common.contracts import Page, Pagination
from app.core.config import settings

from . import service, store
from .deps import COOKIE, Account, Admin, Token, Viewer
from .schema import (
    Credentials,
    PasswordChange,
    Profile,
    SessionInfo,
    Setup,
    User,
    UserCreate,
    UserUpdate,
)
from .security import digest

router = APIRouter(prefix="/auth", tags=["登录与会话"])
users = APIRouter(prefix="/users", tags=["用户管理"])


def signed_in(response, result):
    user, token = result
    response.set_cookie(
        COOKIE,
        token,
        max_age=settings.session_hours * 3600,
        httponly=True,
        secure=settings.cookie_secure,
        samesite="strict",
    )
    return user


@router.get("/session", response_model=SessionInfo)
def session(viewer: Viewer):
    with store.connect() as db:
        return SessionInfo(user=viewer, needs_setup=store.empty(db))


@router.post("/setup", response_model=User, status_code=201)
def setup(data: Setup, response: Response, token: Token):
    return signed_in(response, service.setup(data, token))


@router.post("/login", response_model=User)
def login(data: Credentials, response: Response, token: Token):
    return signed_in(response, service.login(data, token))


@router.post("/logout", status_code=204)
def logout(response: Response, token: Token):
    if token:
        with store.connect(write=True) as db:
            db.execute("DELETE FROM sessions WHERE digest=?", (digest(token),))
    response.delete_cookie(COOKIE, secure=settings.cookie_secure, httponly=True, samesite="strict")


@router.put("/password", status_code=204)
def change_password(data: PasswordChange, response: Response, user: Account):
    service.change_password(user, data)
    response.delete_cookie(COOKIE, secure=settings.cookie_secure, httponly=True, samesite="strict")


@users.get("", response_model=Page[User])
def list_users(query: Annotated[Pagination, Query()]):
    with store.connect() as db:
        rows = db.execute(
            f"SELECT {store.PUBLIC_COLUMNS} FROM users ORDER BY username LIMIT ? OFFSET ?",
            (query.limit, query.skip),
        )
        items = [User(**row) for row in rows]
        total = db.execute("SELECT count(*) FROM users").fetchone()[0]
        return dict(items=items, total=total, skip=query.skip, limit=query.limit)


@users.post("", response_model=User, status_code=201)
def add_user(data: UserCreate, actor: Admin):
    return service.create_user(actor, data)


@users.put("/{user_id}", response_model=User)
def edit_user(user_id: str, data: UserUpdate, actor: Admin):
    return service.update_user(actor, user_id, data)


@users.delete("/{user_id}", status_code=204)
def delete_user(user_id: str, actor: Admin):
    service.delete_user(actor, user_id)


@router.put("/profile", response_model=User)
def profile(data: Profile, user: Admin):
    with store.connect(write=True) as db:
        return service.update_profile(db, user.id, data)
