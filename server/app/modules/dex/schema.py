from datetime import date, datetime
from typing import Literal

from pydantic import Field, field_validator

from app.common.contracts import Identifiers, Input, Label, Output, Slug, SortedPage
from app.common.taxonomy import Term

from .enums import Category, Status


class DexQuery(SortedPage):
    category: Category | None = None
    status: Status | None = None
    sort: Literal["title", "rating", "year", "createdAt"] = "title"
    order: Literal["asc", "desc"] = "asc"


class DexFields(Input):
    original_title: str | None = None
    start_date: str | None = None
    finish_date: str | None = None
    comment: str | None = None
    summary: str | None = None
    creator: str | None = None
    year: int | None = Field(None, ge=1, le=9999)
    genre_ids: Identifiers = Field(default_factory=list)

    @field_validator("start_date", "finish_date")
    @classmethod
    def iso_date(cls, value):
        return date.fromisoformat(value).isoformat() if value else None


class DexCreate(DexFields):
    slug: Slug
    title: Label
    cover_image: str
    category: Category
    status: Status
    rating: float = Field(0, ge=0, le=10)


class DexUpdate(DexFields):
    required_values = {"slug", "title", "cover_image", "category", "status", "rating"}
    slug: Slug | None = None
    title: Label | None = None
    cover_image: str | None = None
    category: Category | None = None
    status: Status | None = None
    rating: float | None = Field(None, ge=0, le=10)


class DexCard(Output):
    id: str
    slug: str
    title: str
    original_title: str | None
    cover_image: str
    category: Category
    status: Status
    rating: float
    start_date: str | None
    finish_date: str | None
    creator: str | None
    year: int | None
    genres: list[Term]


class DexResponse(DexCard):
    comment: str | None
    summary: str | None


class DexArchiveResponse(DexCard):
    created_at: datetime | None


class DexStats(Output):
    total: int
    by_category: dict[str, int]
    by_status: dict[str, int]
    average_rating: float
