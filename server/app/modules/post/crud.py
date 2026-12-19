from sqlalchemy import func, select, update
from sqlalchemy.orm import defer

from app.common.repository import page, related
from app.modules import Post, PostCategory, PostTag, post_to_post_tags

from .schema import PostQuery, PostStats

SORTS = {
    "createdAt": Post.created_at,
    "publishedAt": Post.published_at,
    "title": Post.title,
    "views": Post.views,
    "readingTime": Post.reading_time,
}


async def get_posts(db, query: PostQuery):
    stmt = select(Post).where(
        Post.deleted_at.is_not(None) if query.trash else Post.deleted_at.is_(None)
    )
    if query.q:
        stmt = stmt.where(
            Post.title.icontains(query.q, autoescape=True)
            | Post.slug.icontains(query.q, autoescape=True)
            | Post.content.icontains(query.q, autoescape=True)
        )
    if query.published is True:
        stmt = stmt.where(Post.public()).order_by(Post.pinned.desc())
    if query.published is not None:
        stmt = stmt.where(Post.published == query.published)
    if query.featured is not None:
        stmt = stmt.where(Post.featured == query.featured)
    if query.category:
        stmt = stmt.join(Post.category).where(PostCategory.slug == query.category)
    if query.tag:
        stmt = stmt.join(Post.tags).where(PostTag.slug == query.tag)
    sort = query.sort or ("publishedAt" if query.published else "createdAt")
    return await page(db, stmt, query, SORTS[sort], Post.id)


async def get_archive_posts(db):
    return await db.scalars(
        select(Post)
        .options(defer(Post.content))
        .where(Post.public())
        .order_by(Post.published_at.desc(), Post.id)
    )


async def get_related_posts(db, source_id):
    links = post_to_post_tags.c
    return await related(
        db, select(Post).where(Post.public()), Post.id, links.post_id, links.post_tag_id, source_id
    )


async def stats(db):
    stmt = select(
        func.count(Post.id),
        func.coalesce(func.sum(Post.word_count), 0),
        func.coalesce(func.sum(Post.views), 0),
    ).where(Post.public())
    posts, words, views = (await db.execute(stmt)).one()
    return PostStats(posts=posts, words=words, views=views)


async def increment_views(db, condition):
    # 原子递增，阅读不会修改文章最后编辑时间。
    stmt = (
        update(Post)
        .where(condition)
        .values(views=Post.views + 1, updated_at=Post.updated_at)
        .returning(Post.id)
    )
    identifier = await db.scalar(stmt)
    await db.commit()
    return identifier
