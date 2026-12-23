from pathlib import PurePosixPath

from sqlalchemy import delete, func, or_, select

from app.shared.errors import DomainError
from app.shared.repository import require
from app.core.database import utcnow
from app.modules import Dex, Media, Post, PostCategory, PostRevision, post_to_dex

from .schema import Usage

HISTORY_LIMIT = 10


async def snapshot(db, post):
    db.add(PostRevision(post_id=post.id, title=post.title, content=post.content))
    await db.flush()
    old = (
        select(PostRevision.id)
        .where(PostRevision.post_id == post.id)
        .order_by(PostRevision.created_at.desc(), PostRevision.id.desc())
        .offset(HISTORY_LIMIT)
    )
    await db.execute(delete(PostRevision).where(PostRevision.id.in_(old)))


async def bind_cover(db, values):
    if "cover_image" not in values:
        return
    path = values["cover_image"]
    media = await db.scalar(select(Media).where(Media.file_path == path)) if path else None
    if media and media.deleted_at:
        raise DomainError("该封面已在回收站，请先恢复", 409)
    if media and media.media_type != "image":
        raise DomainError("封面必须是图片")
    values["cover_media_id"] = media.id if media else None


async def usage(db, media):
    def count(model):
        same = model.cover_image == media.file_path
        if model is not PostCategory:
            same = or_(same, model.cover_media_id == media.id)
        return select(func.count(model.id)).where(same).scalar_subquery()

    rows = (await db.execute(select(count(Post), count(Dex), count(PostCategory)))).one()
    name = PurePosixPath(media.file_path).name
    inline = await db.scalar(
        select(func.count(Post.id)).where(Post.content.contains(name, autoescape=True))
    )
    return Usage(posts=rows[0], dex=rows[1], categories=rows[2], inline=inline)


async def recycle(db, row):
    if row.deleted_at:
        raise DomainError("记录已在回收站", 409)
    if isinstance(row, Media) and any((await usage(db, row)).model_dump().values()):
        raise DomainError("该媒体仍被封面或文章正文引用，请先解除关联（包括回收站中的内容）", 409)
    row.deleted_at = utcnow()
    await db.commit()


async def restore(db, kind, identifier):
    model = {"posts": Post, "dex": Dex, "media": Media}[kind]
    row = await require(db, model, id=identifier)
    if row.deleted_at is None:
        raise DomainError("记录未被删除", 409)
    row.deleted_at = None
    await db.commit()


async def link_entries(db, identifier, ids):
    await require(db, Post, id=identifier, deleted_at=None)
    unique = set(ids)
    if unique:
        found = await db.scalar(
            select(func.count(Dex.id)).where(Dex.id.in_(unique), Dex.deleted_at.is_(None))
        )
        if found != len(unique):
            raise DomainError("关联的图鉴不存在或已被删除")
    # 选择器只列出正常图鉴，保留回收站里的隐藏关联，以便恢复。
    await db.execute(
        post_to_dex.delete().where(
            post_to_dex.c.post_id == identifier,
            post_to_dex.c.dex_id.in_(select(Dex.id).where(Dex.deleted_at.is_(None))),
        )
    )
    if unique:
        await db.execute(post_to_dex.insert(), [dict(post_id=identifier, dex_id=i) for i in unique])
    await db.commit()
