from datetime import datetime
from typing import Literal

from pydantic import Field

from app.common.contracts import Identifiers, Input, Label, Output, Slug, SortedPage
from app.common.taxonomy import CountedTerm
from app.modules.post_category.schema import PostCategoryResponse


class PostQuery(SortedPage):
    published: bool | None = None
    featured: bool | None = None
    category: str | None = None
    tag: str | None = None
    sort: Literal["createdAt", "title", "views", "readingTime"] = "createdAt"


class PostCreate(Input):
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
    required_values = {
        "slug",
        "title",
        "content",
        "published",
        "featured",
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
