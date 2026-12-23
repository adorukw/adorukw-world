from datetime import datetime
from typing import Any, Literal

from pydantic import Field

from app.shared.contracts import MAX_LIMIT, Identifiers, Input, Label, Output, Slug, SortedPage
from app.modules.taxonomy import Term

from .enums import MediaType


class MediaQuery(SortedPage):
    media_type: MediaType | None = None
    tag_slug: str | None = None
    sort: Literal["title", "fileSize", "uploadedAt"] = "uploadedAt"
    limit: int = Field(MAX_LIMIT, ge=1, le=MAX_LIMIT)


class MediaCreate(Input):
    description: str | None = None
    original_name: Label | None = None
    alt_text: str | None = None
    slug: Slug
    title: Label
    file_path: str = Field(min_length=1)
    file_size: int = Field(ge=0)
    mime_type: Label
    media_type: MediaType
    meta_data: dict[str, Any] = Field(default_factory=dict)
    tag_ids: Identifiers = Field(default_factory=list)


class MediaUpdate(Input):
    description: str | None = None
    alt_text: str | None = None
    required_values = {"slug", "title", "meta_data", "tag_ids"}
    slug: Slug | None = None
    title: Label | None = None
    meta_data: dict[str, Any] | None = None
    tag_ids: Identifiers | None = None


class MediaFile(Output):
    file_path: str
    file_size: int
    media_type: MediaType
    mime_type: str
    extension: str


class MediaResponse(MediaFile):
    original_name: str | None
    file_hash: str | None
    description: str | None
    alt_text: str | None
    updated_at: datetime | None
    id: str
    slug: str
    title: str
    meta_data: dict[str, Any]
    uploaded_at: datetime
    tags: list[Term]


class MediaUploadResponse(MediaFile):
    original_name: str
    file_hash: str
    reused: bool = False
    metadata: dict[str, Any]
