from typing import Annotated

from fastapi import APIRouter, Query, UploadFile

from app.common.contracts import Page
from app.common.deps import Database
from app.common.repository import remove, require
from app.modules import Media

from . import crud, service, storage
from .schema import MediaCreate, MediaQuery, MediaResponse, MediaUpdate, MediaUploadResponse

router = APIRouter(prefix="/media", tags=["媒体"])


@router.get("", response_model=Page[MediaResponse])
async def list_media(db: Database, query: Annotated[MediaQuery, Query()]):
    return await crud.get_media(db, query)


@router.get("/slug/{slug}", response_model=MediaResponse)
async def get_media_by_slug(slug: str, db: Database):
    return await require(db, Media, slug=slug)


@router.get("/{item_id}", response_model=MediaResponse)
async def get_media(item_id: str, db: Database):
    return await require(db, Media, id=item_id)


@router.post("", response_model=MediaResponse, status_code=201)
async def create_media(data: MediaCreate, db: Database):
    return await service.write(db, data)


@router.put("/{item_id}", response_model=MediaResponse)
async def update_media(item_id: str, data: MediaUpdate, db: Database):
    return await service.write(db, data, await require(db, Media, id=item_id))


@router.delete("/{item_id}", status_code=204)
async def delete_media(item_id: str, db: Database):
    await remove(db, await require(db, Media, id=item_id))


@router.post("/upload", response_model=MediaUploadResponse, status_code=201)
async def upload_media(file: UploadFile):
    from starlette.concurrency import run_in_threadpool

    return await run_in_threadpool(storage.store, file.file, file.filename or "", file.content_type)
