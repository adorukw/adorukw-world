from datetime import date, datetime
from typing import Literal

from pydantic import Field, field_validator

from app.shared.contracts import Identifiers, Input, Label, Output, WebLink


class Links(Input):
    dex_ids: Identifiers


class Revision(Output):
    id: str
    title: str
    content: str
    created_at: datetime


class LogInput(Input):
    log_date: date
    progress: int | None = Field(None, ge=0)
    content: str = Field(min_length=1, max_length=4000)

    @field_validator("content")
    @classmethod
    def check_text(cls, value):
        if not value.strip():
            raise ValueError("请填写感想")
        return value.strip()


class Log(Output):
    id: str
    content: str
    log_date: str
    progress: int | None


class Friend(Input):
    name: Label
    url: WebLink


class Site(Input):
    site_name: Label = "AdoruWorld"
    site_description: str = Field("", max_length=300)
    site_logo: WebLink | None = None
    site_started_at: date | None = None
    announcement: str = Field("", max_length=500)
    github_url: WebLink = "https://github.com/adorukw"
    default_background: Literal["classic", "town"] = "classic"
    default_music: bool = False
    friends: list[Friend] = Field(default_factory=list, max_length=50)


class Usage(Output):
    inline: int
    posts: int
    dex: int
    categories: int
