from typing import Annotated

from fastapi import APIRouter, Query

from app.common.contracts import Page
from app.common.deps import Database
from app.common.repository import require
from app.modules import Dex
from app.modules.library.service import recycle

from . import crud, service
from .schema import (
    DexAdmin,
    DexArchiveResponse,
    DexCreate,
    DexQuery,
    DexResponse,
    DexStats,
    DexUpdate,
)

router = APIRouter(prefix="/dex", tags=["图鉴"])


@router.get("", response_model=Page[DexAdmin])
async def list_dex(db: Database, query: Annotated[DexQuery, Query()]):
    return await crud.get_dex(db, query)


@router.get("/stats", response_model=DexStats)
async def statistics(db: Database):
    return await service.stats(db)


@router.get("/archives", response_model=list[DexArchiveResponse])
async def list_archives(db: Database):
    return await crud.get_archive_dex(db)


@router.get("/slug/{slug}", response_model=DexResponse)
async def get_dex_by_slug(slug: str, db: Database):
    return await require(db, Dex, slug=slug, deleted_at=None)


@router.get("/slug/{slug}/related", response_model=list[DexResponse])
async def get_related_dex(slug: str, db: Database):
    return await service.recommendations(db, slug)


@router.get("/{item_id}", response_model=DexAdmin)
async def get_dex(item_id: str, db: Database):
    return await require(db, Dex, id=item_id, deleted_at=None)


@router.post("", response_model=DexAdmin, status_code=201)
async def create_dex(data: DexCreate, db: Database):
    return await service.write(db, data)


@router.put("/{item_id}", response_model=DexAdmin)
async def update_dex(item_id: str, data: DexUpdate, db: Database):
    return await service.write(db, data, await require(db, Dex, id=item_id, deleted_at=None))


@router.delete("/{item_id}", status_code=204)
async def delete_dex(item_id: str, db: Database):
    await recycle(db, await require(db, Dex, id=item_id, deleted_at=None))
