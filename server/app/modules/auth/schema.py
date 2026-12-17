from datetime import datetime
from typing import Annotated, Literal

from pydantic import Field, SecretStr, StringConstraints, field_validator

from app.common.contracts import Input, Output, WebLink

Role = Literal["admin", "user"]
Username = Annotated[
    str, StringConstraints(strip_whitespace=True, pattern=r"^[a-zA-Z0-9_.-]{3,32}$")
]
Password = Annotated[SecretStr, Field(min_length=12, max_length=128)]


class Credentials(Input):
    username: Username
    password: Annotated[SecretStr, Field(min_length=1, max_length=128)]

    @field_validator("username")
    @classmethod
    def normalize(cls, value):
        return value.lower()


class Setup(Credentials):
    code: Annotated[SecretStr, Field(min_length=1, max_length=128)]
    password: Password


class UserCreate(Credentials):
    password: Password
    role: Role = "user"


class Profile(Input):
    nickname: str | None = Field(None, max_length=64)
    avatar: WebLink | None = None
    bio: str | None = Field(None, max_length=500)


class UserUpdate(Profile):
    required_values = {"role", "active", "password"}
    role: Role | None = None
    active: bool | None = None
    password: Password | None = None


class PasswordChange(Input):
    current_password: Annotated[SecretStr, Field(min_length=1, max_length=128)]
    password: Password


class User(Output):
    nickname: str | None
    avatar: str | None
    bio: str | None
    created_at: datetime | None
    updated_at: datetime | None
    last_login_at: datetime | None
    id: str
    username: str
    role: Role
    active: bool


class SessionInfo(Output):
    user: User | None
    needs_setup: bool
