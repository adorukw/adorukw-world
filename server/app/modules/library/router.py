from typing import Literal

from fastapi import APIRouter
from sqlalchemy import select

from app.common.deps import Database
from app.common.errors import DomainError
from app.common.repository import remove, require, save
from app.modules import Dex, DexLog, Media, Post, PostRevision, SiteSettings, post_to_dex
from app.modules.dex.schema import DexCard
from app.modules.post.schema import PostArchiveResponse, PostUpdate
from app.modules.post.service import write

from . import service
from .assistant import Answer, Question, answer
from .schema import Links, Log, LogInput, Revision, Site, Usage

router = APIRouter(tags=["个人内容管理"])


@router.post("/trash/{kind}/{identifier}/restore", status_code=204)
async def restore(kind: Literal["posts", "dex", "media"], identifier: str, db: Database):
    await service.restore(db, kind, identifier)


@router.get("/posts/{identifier}/history", response_model=list[Revision])
async def history(identifier: str, db: Database):
    return await db.scalars(
        select(PostRevision)
        .where(PostRevision.post_id == identifier)
        .order_by(PostRevision.created_at.desc())
    )


@router.post("/posts/{identifier}/history/{revision_id}/restore", status_code=204)
async def restore_history(identifier: str, revision_id: str, db: Database):
    item = await require(db, PostRevision, post_id=identifier, id=revision_id)
    post = await require(db, Post, id=identifier, deleted_at=None)
    await write(db, PostUpdate(title=item.title, content=item.content), post)


@router.get("/posts/{identifier}/dex", response_model=list[str])
async def linked_ids(identifier: str, db: Database):
    return await db.scalars(
        select(post_to_dex.c.dex_id)
        .join(Dex, Dex.id == post_to_dex.c.dex_id)
        .where(post_to_dex.c.post_id == identifier, Dex.deleted_at.is_(None))
    )


@router.put("/posts/{identifier}/dex", status_code=204)
async def link_entries(identifier: str, data: Links, db: Database):
    await service.link_entries(db, identifier, data.dex_ids)


@router.get("/posts/slug/{slug}/dex", response_model=list[DexCard])
async def linked_dex(slug: str, db: Database):
    return await db.scalars(
        select(Dex)
        .join(post_to_dex)
        .join(Post)
        .where(Post.public(), Post.slug == slug, Dex.deleted_at.is_(None))
        .order_by(Dex.title)
    )


@router.get("/dex/slug/{slug}/posts", response_model=list[PostArchiveResponse])
async def linked_posts(slug: str, db: Database):
    return await db.scalars(
        select(Post)
        .join(post_to_dex)
        .join(Dex)
        .where(Post.public(), Dex.slug == slug, Dex.deleted_at.is_(None))
        .order_by(Post.published_at.desc())
    )


@router.get("/dex/slug/{slug}/logs", response_model=list[Log])
async def logs(slug: str, db: Database):
    return await db.scalars(
        select(DexLog)
        .join(Dex)
        .where(Dex.slug == slug, Dex.deleted_at.is_(None))
        .order_by(DexLog.log_date.desc(), DexLog.created_at.desc())
    )


@router.post("/dex/{identifier}/logs", response_model=Log, status_code=201)
async def add_log(identifier: str, data: LogInput, db: Database):
    entry = await require(db, Dex, id=identifier, deleted_at=None)
    if (
        data.progress is not None
        and entry.progress_total is not None
        and data.progress > entry.progress_total
    ):
        raise DomainError("记录进度不能超过总进度")
    return await save(db, DexLog(dex_id=identifier), data.model_dump(mode="json"))


@router.delete("/dex/{identifier}/logs/{log_id}", status_code=204)
async def delete_log(identifier: str, log_id: str, db: Database):
    await remove(db, await require(db, DexLog, id=log_id, dex_id=identifier))


@router.get("/media/{identifier}/usage", response_model=Usage)
async def usage(identifier: str, db: Database):
    return await service.usage(db, await require(db, Media, id=identifier))


@router.post("/knowledge/ask", response_model=Answer, summary="根据选中的检索片段回答问题")
def ask(data: Question):
    return answer(data)


@router.get("/system/site", response_model=Site)
async def read_site(db: Database):
    site = await db.get(SiteSettings, "site")
    return Site.model_validate(site.config if site else {})


@router.put("/system/site", response_model=Site)
async def write_site(db: Database, data: Site):
    row = await db.get(SiteSettings, "site")
    await save(db, row or SiteSettings(id="site"), dict(config=data.model_dump(mode="json")))
    return data
