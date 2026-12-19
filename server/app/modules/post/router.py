from typing import Annotated

from fastapi import APIRouter, Query
from sqlalchemy import select
from sqlalchemy.orm import defer

from app.common.contracts import Page
from app.common.deps import Database
from app.common.repository import require
from app.modules import Post
from app.modules.auth.deps import Viewer, require_admin
from app.modules.library.service import recycle

from . import crud, service
from .schema import (
    ArchiveItem,
    PostArchiveResponse,
    PostCreate,
    PostQuery,
    PostResponse,
    PostStats,
    PostUpdate,
)

router = APIRouter(prefix="/posts", tags=["文章"])


@router.get("", response_model=Page[PostResponse])
async def list_posts(db: Database, viewer: Viewer, query: Annotated[PostQuery, Query()]):
    if not viewer or viewer.role != "admin":
        if query.published is False or query.trash:
            require_admin(viewer)
        query.published = True
    return await crud.get_posts(db, query)


@router.get("/summaries", response_model=list[PostArchiveResponse])
async def summaries(
    db: Database, featured: bool = False, limit: Annotated[int, Query(ge=1, le=100)] = 6
):
    stmt = select(Post).where(Post.public()).options(defer(Post.content))
    if featured:
        stmt = stmt.where(Post.featured.is_(True))
    return await db.scalars(
        stmt.order_by(Post.pinned.desc(), Post.published_at.desc(), Post.id.desc()).limit(limit)
    )


@router.get("/stats", response_model=PostStats)
async def statistics(db: Database):
    return await crud.stats(db)


@router.get("/archives", response_model=list[ArchiveItem])
async def list_archives(db: Database):
    return await service.archives(db)


@router.get("/slug/{slug}", response_model=PostResponse)
async def get_post_by_slug(slug: str, db: Database):
    return await service.read_by_slug(db, slug)


@router.get("/slug/{slug}/related", response_model=list[PostResponse])
async def get_related_posts(slug: str, db: Database):
    return await service.recommendations(db, slug)


@router.get("/{item_id}", response_model=PostResponse)
async def get_post(item_id: str, db: Database):
    return await require(db, Post, id=item_id, deleted_at=None)


@router.post("", response_model=PostResponse, status_code=201)
async def create_post(data: PostCreate, db: Database):
    return await service.write(db, data)


@router.put("/{item_id}", response_model=PostResponse)
async def update_post(item_id: str, data: PostUpdate, db: Database):
    return await service.write(db, data, await require(db, Post, id=item_id, deleted_at=None))


@router.delete("/{item_id}", status_code=204)
async def delete_post(item_id: str, db: Database):
    await recycle(db, await require(db, Post, id=item_id, deleted_at=None))
