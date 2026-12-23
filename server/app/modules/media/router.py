from typing import Annotated

from fastapi import APIRouter, Query, UploadFile
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import Response

from app.shared.contracts import Input, Page
from app.shared.deps import Database
from app.shared.repository import require
from app.modules import Media
from app.modules.library.service import recycle

from . import audit, crud, service, storage
from .schema import MediaCreate, MediaQuery, MediaResponse, MediaUpdate, MediaUploadResponse

router = APIRouter(prefix="/media", tags=["媒体"])


@router.get("", response_model=Page[MediaResponse])
async def list_media(db: Database, query: Annotated[MediaQuery, Query()]):
    return await crud.get_media(db, query)


@router.get("/slug/{slug}", response_model=MediaResponse)
async def get_media_by_slug(slug: str, db: Database):
    return await require(db, Media, slug=slug, deleted_at=None)


class MoveFile(Input):
    path: str
    checksum: str = ""
    restore: bool = False


@router.get("/audit", response_model=dict, summary="检查磁盘文件与媒体引用")
async def audit_files(db: Database):
    return await audit.report(db)


@router.post("/audit/move", status_code=204, summary="隔离未引用文件或移回原处")
async def move_file(data: MoveFile, db: Database):
    refs = None if data.restore else await audit.references(db)
    await run_in_threadpool(audit.move, data.path, data.checksum, data.restore, refs)


@router.get(
    "/{item_id}/thumbnail",
    response_class=Response,
    summary="管理页缩略图",
    responses={
        200: {"content": {"image/webp": {"schema": {"type": "string", "format": "binary"}}}}
    },
)
async def preview_image(item_id: str, db: Database):
    item = await require(db, Media, id=item_id)
    image = await run_in_threadpool(storage.thumbnail, item.file_path, item.media_type)
    return Response(content=image, media_type="image/webp")


@router.get("/{item_id}", response_model=MediaResponse)
async def get_media(item_id: str, db: Database):
    return await require(db, Media, id=item_id, deleted_at=None)


@router.post("", response_model=MediaResponse, status_code=201)
async def create_media(data: MediaCreate, db: Database):
    return await service.write(db, data)


@router.put("/{item_id}", response_model=MediaResponse)
async def update_media(item_id: str, data: MediaUpdate, db: Database):
    return await service.write(db, data, await require(db, Media, id=item_id, deleted_at=None))


@router.delete("/{item_id}", status_code=204)
async def delete_media(item_id: str, db: Database):
    await recycle(db, await require(db, Media, id=item_id, deleted_at=None))


@router.post("/upload", response_model=MediaUploadResponse, status_code=201)
async def upload_media(file: UploadFile, db: Database, cover: bool = False):
    return await service.upload(db, file, cover)
