from datetime import datetime
from typing import Annotated, Literal

from fastapi import APIRouter, Form, UploadFile
from fastapi.responses import FileResponse
from starlette.background import BackgroundTask

from app.shared.contracts import Input, Output
from app.shared.deps import Database
from app.shared.errors import DomainError

from . import service
from .data import clear_data

router = APIRouter(prefix="/system/data", tags=["站点数据"])


class Preview(Output):
    counts: dict[str, int]
    files: int
    missing_files: int
    digest: str


class Clear(Input):
    scope: Literal["content", "all"]
    confirmation: Literal["清空数据"]


@router.get("", response_model=dict[str, int], summary="统计站点记录（含回收站）")
async def totals(db: Database):
    return await service.totals(db)


@router.get(
    "/export",
    response_class=FileResponse,
    summary="下载内容与媒体备份",
    responses={
        200: {"content": {"application/zip": {"schema": {"type": "string", "format": "binary"}}}}
    },
)
async def export_data(db: Database):
    directory, path, missing, large = await service.download(db)
    return FileResponse(
        path,
        media_type="application/zip",
        headers={"X-Missing-Files": str(missing), "X-Backup-CLI": str(int(large))},
        filename=f"adoruworld-{datetime.now():%Y%m%d-%H%M%S}.zip",
        background=BackgroundTask(directory.cleanup),
    )


@router.post("/preview", response_model=Preview, summary="校验 ZIP 并预览记录数")
async def preview(file: UploadFile):
    return await service.preview(file)


@router.post("/import", status_code=204, summary="导入已预览的备份")
async def import_data(
    db: Database,
    file: UploadFile,
    digest: Annotated[str, Form(pattern=r"^[a-f0-9]{64}$")],
    mode: Annotated[Literal["append", "replace"], Form()],
    confirmation: Annotated[str, Form()] = "",
    allow_missing: Annotated[bool, Form(alias="allowMissing")] = False,
):
    if mode == "replace" and confirmation != "覆盖导入":
        raise DomainError("请输入「覆盖导入」确认替换站点数据")
    await service.import_backup(db, file, digest, mode == "replace", allow_missing)


@router.post("/clear", status_code=204, summary="清空内容或全部站点记录，保留账户和上传原文件")
async def clear(db: Database, data: Clear):
    await clear_data(db, content_only=data.scope == "content")
    await db.commit()
