import math
import re
from itertools import groupby

from sqlalchemy import select

from app.common.errors import DomainError
from app.common.repository import references, require, save
from app.core.database import utcnow
from app.modules import Post, PostCategory, PostTag
from app.modules.library.service import bind_cover, snapshot

from . import crud
from .schema import ArchiveItem, PostCreate, PostUpdate

CHARS_PER_MINUTE = 300
SECONDS_PER_IMAGE = 12


def calculate_reading_time(content: str) -> int:
    """代码不计时，图片按张增加时间；空正文为零分钟。"""
    if not content.strip():
        return 0
    text = re.sub(r"```[\s\S]*?```|`[^`]+`", "", content)
    images = len(re.findall(r"!\[.*?\]\(.*?\)", text))
    text = re.sub(r"!?\[([^\]]*)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"^\s*(?:#+|[-*+>]|\d+\.)\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"(\*\*|__|\*|_)(.+?)\1", r"\2", text)
    return max(1, math.ceil(len(text.strip()) / CHARS_PER_MINUTE + images * SECONDS_PER_IMAGE / 60))


async def write(db, data: PostCreate | PostUpdate, post: Post | None = None):
    values = data.model_dump(exclude_unset=post is not None)
    await bind_cover(db, values)
    if values.get("published") and (post is None or not post.published_at):
        values["published_at"] = utcnow()
    if post and any(k in values and getattr(post, k) != values[k] for k in ("title", "content")):
        await snapshot(db, post)
    if "category_id" in values:
        category_id = values.pop("category_id")
        values["category"] = (await references(db, PostCategory, [category_id]))[0]
    if "tag_ids" in values:
        values["tags"] = await references(db, PostTag, values.pop("tag_ids"))
    if "content" in values:
        values["word_count"] = len(values["content"].strip())
        values["reading_time"] = calculate_reading_time(values["content"])
    row = await save(db, post or Post(), values)
    await db.refresh(row, ["cover_alt"])
    return row


async def archives(db):
    rows = await crud.get_archive_posts(db)

    def month(post):
        date = post.published_at or post.created_at
        return date.year, date.month

    return [
        ArchiveItem(year=y, month=m, posts=list(group)) for (y, m), group in groupby(rows, month)
    ]


async def read_by_slug(db, slug):
    identifier = await crud.increment_views(db, (Post.slug == slug) & Post.public())
    if not identifier:
        raise DomainError("文章不存在", 404)
    return await require(
        db, Post, id=identifier, published=True, visibility="public", deleted_at=None
    )


async def recommendations(db, slug):
    identifier = await db.scalar(select(Post.id).where(Post.slug == slug, Post.public()))
    if not identifier:
        raise DomainError("文章不存在", 404)
    return await crud.get_related_posts(db, identifier)
