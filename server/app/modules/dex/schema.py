from datetime import date, datetime
from typing import Literal

from pydantic import Field, field_validator, model_validator

from app.shared.contracts import Identifiers, Input, Label, Output, Slug, SortedPage, WebLink
from app.modules.taxonomy import Term

from .details import validate_details
from .enums import Category, Status


class DexQuery(SortedPage):
    favorite: bool | None = None
    category: Category | None = None
    status: Status | None = None
    sort: Literal["title", "rating", "year", "createdAt"] = "title"
    order: Literal["asc", "desc"] = "asc"


class DexFields(Input):
    details: dict[str, str | int | float] = Field(default_factory=dict)
    progress: int | None = Field(None, ge=0)
    progress_total: int | None = Field(None, ge=1)
    progress_unit: Label | None = None
    platform: Label | None = None
    country: Label | None = None
    source_url: WebLink | None = None
    private_note: str | None = None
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
    @model_validator(mode="after")
    def check_details(self):
        self.details = validate_details(self.category, self.details)
        return self

    slug: Slug
    title: Label
    cover_image: str = Field(min_length=1, max_length=2048)
    category: Category
    status: Status
    rating: float | None = Field(None, ge=0, le=10)
    favorite: bool = False


class DexUpdate(DexFields):
    favorite: bool | None = None
    required_values = {"slug", "title", "cover_image", "category", "status", "favorite"}
    slug: Slug | None = None
    title: Label | None = None
    cover_image: str | None = Field(None, min_length=1, max_length=2048)
    category: Category | None = None
    status: Status | None = None
    rating: float | None = Field(None, ge=0, le=10)


class DexCard(Output):
    details: dict[str, str | int | float]
    id: str
    slug: str
    title: str
    original_title: str | None
    cover_image: str
    category: Category
    status: Status
    rating: float | None
    favorite: bool
    progress: int | None
    progress_total: int | None
    progress_unit: str | None
    platform: str | None
    country: str | None
    source_url: str | None
    cover_media_id: str | None
    cover_alt: str | None
    start_date: str | None
    finish_date: str | None
    creator: str | None
    year: int | None
    genres: list[Term]


class DexResponse(DexCard):
    comment: str | None
    summary: str | None


class DexAdmin(DexResponse):
    private_note: str | None
    updated_at: datetime | None
    created_at: datetime | None


class DexArchiveResponse(DexCard):
    created_at: datetime | None


class DexStats(Output):
    total: int
    by_category: dict[str, int]
    by_status: dict[str, int]
    rated_count: int
    average_rating: float | None
