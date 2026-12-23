from datetime import datetime
from typing import Literal

from pydantic import Field

from app.shared.contracts import Identifiers, Input, Label, Output, Slug, SortedPage, WebLink
from app.modules.taxonomy import CountedTerm
from app.modules.post_category.schema import PostCategoryResponse


class PostQuery(SortedPage):
    published: bool | None = None
    featured: bool | None = None
    category: str | None = None
    tag: str | None = None
    sort: Literal["createdAt", "publishedAt", "title", "views", "readingTime"] | None = None


class PostCreate(Input):
    visibility: Literal["public", "private"] = "public"
    pinned: bool = False
    source_url: WebLink | None = None
    title: Label
    slug: Slug
    description: str | None = None
    content: str
    cover_image: str | None = None
    published: bool = False
    featured: bool = False
    category_id: Label
    tag_ids: Identifiers = Field(default_factory=list)


class PostUpdate(Input):
    visibility: Literal["public", "private"] | None = None
    pinned: bool | None = None
    source_url: WebLink | None = None
    required_values = {
        "slug",
        "title",
        "content",
        "published",
        "featured",
        "pinned",
        "visibility",
        "category_id",
        "tag_ids",
    }
    slug: Slug | None = None
    title: Label | None = None
    description: str | None = None
    content: str | None = None
    cover_image: str | None = None
    published: bool | None = None
    featured: bool | None = None
    category_id: Label | None = None
    tag_ids: Identifiers | None = None


class PostArchiveResponse(Output):
    visibility: str
    published_at: datetime | None
    pinned: bool
    cover_media_id: str | None
    cover_alt: str | None
    source_url: str | None
    id: str
    slug: str
    title: str
    description: str | None
    cover_image: str | None
    created_at: datetime
    updated_at: datetime
    published: bool
    category: PostCategoryResponse | None
    tags: list[CountedTerm]
    reading_time: int
    word_count: int
    views: int
    featured: bool


class PostResponse(PostArchiveResponse):
    content: str


class ArchiveItem(Output):
    year: int
    month: int
    posts: list[PostArchiveResponse]


class PostStats(Output):
    posts: int
    words: int
    views: int
