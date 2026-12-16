from typing import Annotated

from fastapi import APIRouter, Query

from app.common.contracts import Page
from app.common.deps import Database
from app.common.errors import DomainError
from app.common.repository import remove, require
from app.modules import Post

from . import crud, service
from .schema import ArchiveItem, PostCreate, PostQuery, PostResponse, PostStats, PostUpdate

router = APIRouter(prefix="/posts", tags=["文章"])
legacy = APIRouter(prefix="/posts", tags=["旧版文章统计"])


@router.get("", response_model=Page[PostResponse])
async def list_posts(db: Database, query: Annotated[PostQuery, Query()]):
    return await crud.get_posts(db, query)


@router.get("/stats", response_model=PostStats)
async def statistics(db: Database):
    return await crud.stats(db)


@legacy.get("/total-posts-count", response_model=int)
async def total_posts(db: Database):
    return (await crud.stats(db)).posts


@legacy.get("/total-words", response_model=int)
async def total_words(db: Database):
    return (await crud.stats(db)).words


@legacy.get("/total-views", response_model=int)
async def total_views(db: Database):
    return (await crud.stats(db)).views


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
    return await require(db, Post, id=item_id)


@router.post("", response_model=PostResponse, status_code=201)
async def create_post(data: PostCreate, db: Database):
    return await service.write(db, data)


@router.put("/{item_id}", response_model=PostResponse)
async def update_post(item_id: str, data: PostUpdate, db: Database):
    return await service.write(db, data, await require(db, Post, id=item_id))


@router.delete("/{item_id}", status_code=204)
async def delete_post(item_id: str, db: Database):
    await remove(db, await require(db, Post, id=item_id))


@legacy.post("/increment-views/{item_id}", status_code=204)
async def increment_views(item_id: str, db: Database):
    if not await crud.increment_views(db, Post.id == item_id):
        raise DomainError("文章不存在", 404)
