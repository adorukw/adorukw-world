"""管理页面的备份预览、导入和清空。ZIP 解析与压缩在线程池执行。"""

import hashlib
import zipfile
import zlib
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory

from fastapi.concurrency import contextmanager_in_threadpool, run_in_threadpool
from pydantic import ValidationError
from sqlalchemy import DateTime, func, select
from sqlalchemy.exc import IntegrityError, StatementError

from app.shared.errors import DomainError
from app.modules.taxonomy import TermCreate
from app.core.config import settings
from app.modules.dex.schema import DexCreate
from app.modules.library.schema import LogInput
from app.modules.media.enums import EXTENSIONS
from app.modules.media.schema import MediaCreate
from app.modules.media.storage import local_path
from app.modules.post.schema import PostCreate
from app.modules.post_category.schema import PostCategoryCreate

from .archive import media_paths, read_manifest, stage_files, write_archive
from .data import TABLES, collect_data, restore

MAX_MANIFEST = 16 * 1024 * 1024
MAX_EXPANDED = 512 * 1024 * 1024
MAX_ENTRIES = 5000
SCHEMAS = {
    "postCategories": PostCategoryCreate,
    "postTags": TermCreate,
    "mediaTags": TermCreate,
    "dexGenres": TermCreate,
    "posts": PostCreate,
    "dexs": DexCreate,
    "medias": MediaCreate,
    "dexLogs": LogInput,
}


async def totals(db):
    columns = [
        select(func.count()).select_from(model).scalar_subquery().label(key)
        for key, model in TABLES.items()
    ]
    return dict((await db.execute(select(*columns))).mappings().one())


async def download(db):
    directory = TemporaryDirectory(prefix="adoru-backup-")
    path = Path(directory.name) / "backup.zip"
    try:
        data = await collect_data(db)
        await db.rollback()  # 下载期间不持有 SQLite 读事务。
        missing = await run_in_threadpool(write_archive, path, data)
        with zipfile.ZipFile(path) as archive:
            entries = archive.infolist()
            large = (
                path.stat().st_size > settings.max_backup_bytes
                or len(entries) > MAX_ENTRIES
                or sum(item.file_size for item in entries) > MAX_EXPANDED
                or archive.getinfo("manifest.json").file_size > MAX_MANIFEST
            )
        return directory, path, len(missing), large
    except BaseException:
        directory.cleanup()
        raise


def check_rows(data):
    """对来自浏览器的备份复用业务字段校验，尤其是链接和枚举。"""
    for key, rows in data.items():
        if key not in TABLES:
            raise DomainError("备份包含未知的数据段")
        table = TABLES[key].__table__
        schema = SCHEMAS.get(key)
        ids = set()
        for row in rows:
            if not isinstance(row["id"], str) or not row["id"] or row["id"] in ids:
                raise DomainError("备份记录的标识无效或重复")
            ids.add(row["id"])
            if schema:
                schema.model_validate({k: row[k] for k in schema.model_fields if k in row})
            for column in table.c:
                if column.name not in row:
                    if not column.nullable and not column.default and not column.server_default:
                        raise DomainError(f"备份缺少字段 {key}.{column.name}")
                    continue
                value = row[column.name]
                if value is None:
                    if not column.nullable:
                        raise DomainError(f"备份字段 {key}.{column.name} 不能为空")
                elif isinstance(column.type, DateTime):
                    datetime.fromisoformat(value)
                elif not isinstance(value, column.type.python_type):
                    # JSON 中的整型评分也可写入浮点列。
                    if not (column.type.python_type is float and isinstance(value, int)):
                        raise DomainError(f"备份字段 {key}.{column.name} 类型有误")


def check_archive(archive):
    entries = archive.infolist()
    if len(entries) > MAX_ENTRIES or sum(item.file_size for item in entries) > MAX_EXPANDED:
        raise DomainError("备份解压后过大或文件过多，请使用命令行导入", 413)
    if sum(item.filename == "manifest.json" for item in entries) != 1:
        raise DomainError("请选择包含唯一 manifest.json 的站点备份")
    if archive.getinfo("manifest.json").file_size > MAX_MANIFEST:
        raise DomainError("备份清单过大，请使用命令行导入", 413)
    if any(
        item.flag_bits & 1 or item.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)
        for item in entries
    ):
        raise DomainError("请选择未加密的标准 ZIP 备份")
    data, files = read_manifest(archive)
    check_rows(data)
    expected = set(media_paths(data))
    if files.keys() - expected:
        raise DomainError("备份中有清单以外的文件")
    allowed = set().union(*EXTENSIONS.values())
    for target in expected:
        if target.suffix.lower() not in allowed or target.is_dir():
            raise DomainError("备份中包含不支持的媒体文件")
    hashes = {}
    for path, info in files.items():
        with archive.open(info) as stream:
            hashes[path] = hashlib.file_digest(stream, "sha256").hexdigest()
    for row in data["medias"]:
        path = local_path(row["file_path"])
        if not path or path.suffix.lower() not in EXTENSIONS.get(row["media_type"], set()):
            raise DomainError("媒体路径或类型有误")
        if path in files and (
            files[path].file_size != row["file_size"]
            or (row.get("file_hash") and row["file_hash"] != hashes[path])
        ):
            raise DomainError("媒体文件大小或指纹与备份清单不一致")
    return data, files, hashes, len(expected - files.keys())


@dataclass
class Package:
    archive: zipfile.ZipFile
    digest: str
    data: dict
    files: dict[Path, zipfile.ZipInfo]
    hashes: dict[Path, str]
    missing: int

    def new_files(self):
        # 清空记录时保留了磁盘原件，追加时复用完全相同的文件。
        pending = {}
        for path, entry in self.files.items():
            if not path.exists():
                pending[path] = entry
                continue
            with path.open("rb") as stream:
                if hashlib.file_digest(stream, "sha256").hexdigest() != self.hashes[path]:
                    raise DomainError("同名文件内容不同，追加导入已取消", 409)
        return pending


@contextmanager
def inspect_upload(upload):
    if upload.size is None or upload.size > settings.max_backup_bytes:
        raise DomainError("备份超过网页上传限制，请使用命令行导入", 413)
    try:
        upload.file.seek(0)
        digest = hashlib.file_digest(upload.file, "sha256").hexdigest()
        upload.file.seek(0)
        with zipfile.ZipFile(upload.file) as archive:
            yield Package(archive, digest, *check_archive(archive))
    except (
        zipfile.BadZipFile,
        NotImplementedError,
        zlib.error,
        EOFError,
        ValidationError,
        ValueError,
        KeyError,
        TypeError,
        AttributeError,
        RecursionError,
        OverflowError,
    ) as exc:
        raise DomainError("备份格式、字段或关联有误，请使用本站导出的 ZIP 文件") from exc


async def preview(upload):
    async with contextmanager_in_threadpool(inspect_upload(upload)) as package:
        return dict(
            counts={key: len(package.data[key]) for key in TABLES},
            files=len(package.files),
            digest=package.digest,
            missing_files=package.missing,
        )


async def import_backup(db, upload, expected_digest, replace, allow_missing):
    async with contextmanager_in_threadpool(inspect_upload(upload)) as package:
        if package.digest != expected_digest:
            raise DomainError("文件与预览不一致，请重新选择备份", 409)
        if package.missing and not allow_missing:
            raise DomainError("备份缺少媒体文件，请先确认是否保留缺失的引用")
        if package.files and not settings.uploads:
            raise DomainError("站点已关闭媒体上传，无法导入包含文件的备份", 403)
        try:
            await restore(db, package.data, clear=replace)
            files = package.files if replace else await run_in_threadpool(package.new_files)
            async with contextmanager_in_threadpool(stage_files(package.archive, files)):
                await db.commit()
        except IntegrityError as exc:
            raise DomainError("数据重复或违反关联约束，本次导入已取消", 409) from exc
        except StatementError as exc:
            raise DomainError("备份数据无法写入，本次导入已取消") from exc
        except OSError as exc:
            raise DomainError("媒体文件写入失败，请检查磁盘空间与目录权限", 500) from exc
