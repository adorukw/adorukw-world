"""媒体盘点只处理上传目录中的常规文件。隔离前按当前引用和指纹再次检查。"""

import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import unquote
from uuid import uuid4

from fastapi.concurrency import run_in_threadpool
from sqlalchemy import select

from app.shared.errors import DomainError
from app.core.config import UPLOAD_DIR
from app.modules import Dex, DexLog, Media, Post, PostCategory, PostRevision, SiteSettings

from .storage import inline_paths, local_path


def quarantine():
    return UPLOAD_DIR.parent / ("." + UPLOAD_DIR.name + "-quarantine")


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def regular(path, root):
    return path.is_file() and path.resolve() == path and path.is_relative_to(root)


async def references(db):
    # 包括未发布、回收站和历史正文。正文采用保守的文件名匹配，宁可保留。
    registered = {}
    for url, kind, checksum in await db.execute(
        select(Media.file_path, Media.media_type, Media.file_hash)
    ):
        if path := local_path(url):
            registered[path] = (kind, checksum)
    covers = set()
    for model in (Post, Dex, PostCategory):
        for url in await db.scalars(
            select(model.cover_image).where(model.cover_image.is_not(None))
        ):
            if path := local_path(url):
                covers.add(path)
    text = []
    for stmt in (
        select(Post.content, Post.description),
        select(PostRevision.content),
        select(Dex.comment, Dex.summary, Dex.private_note),
        select(DexLog.content),
        select(SiteSettings.config),
    ):
        for row in await db.execute(stmt):
            text.extend(
                unquote(v if isinstance(v, str) else json.dumps(v, ensure_ascii=False))
                for v in row
                if v
            )
    return registered, covers, "\n".join(text)


def inspect(registered, covers, text):
    groups = defaultdict(list)
    sizes = Counter()
    orphan = []
    changed = []
    files = set()
    inline = []
    for path in UPLOAD_DIR.rglob("*"):
        if not regular(path, UPLOAD_DIR):
            continue
        files.add(path)
        rel = path.relative_to(UPLOAD_DIR).as_posix()
        size = path.stat().st_size
        checksum = digest(path)
        groups[checksum].append(rel)
        kind, expected = registered.get(path, ("other", None))
        sizes[kind] += size
        if expected and checksum != expected:
            changed.append(rel)
        if path.name in text:
            inline.append(rel)
        elif path not in registered and path not in covers:
            orphan.append(dict(path=rel, checksum=checksum, size=size))
    covers.update(inline_paths(text))
    missing = sorted(
        p.relative_to(UPLOAD_DIR).as_posix() for p in (set(registered) | covers) - files
    )
    held = quarantine()
    isolated = [p.relative_to(held).as_posix() for p in held.rglob("*") if regular(p, held)]
    return dict(
        sizes=dict(sizes),
        total=sum(sizes.values()),
        missing=missing,
        changed=changed,
        inline=inline,
        orphans=orphan,
        duplicates=[paths for paths in groups.values() if len(paths) > 1],
        isolated=isolated,
    )


async def report(db):
    return await run_in_threadpool(inspect, *await references(db))


def move(name, checksum, restore, refs):
    held = quarantine()
    if held.is_symlink() or held.resolve() != held:
        raise DomainError("隔离目录无效")
    root = held if restore else UPLOAD_DIR
    relative = Path(name)
    if (
        relative.is_absolute()
        or ".." in relative.parts
        or (
            restore
            and (len(relative.parts) < 2 or not re.fullmatch("[a-f0-9]{32}", relative.parts[0]))
        )
    ):
        raise DomainError("路径无效")
    src = root / relative
    dest = UPLOAD_DIR / Path(*relative.parts[1:]) if restore else held / uuid4().hex / relative
    if not regular(src, root) or dest.exists() or dest.resolve() != dest:
        raise DomainError("文件已变化或目标已存在，请重新扫描", 409)
    if not restore:
        registered, covers, text = refs
        if src in registered or src in covers or src.name in text or digest(src) != checksum:
            raise DomainError("文件已有引用或内容变化，已取消", 409)
        held.mkdir(mode=0o700, exist_ok=True)
    dest.parent.mkdir(parents=True, exist_ok=True)
    # 同一文件系统上以排他方式建立目标，避免覆盖刚上传的同名文件。
    try:
        dest.hardlink_to(src)
        src.unlink()
    except OSError as exc:
        raise DomainError("移动失败，请核对目录权限及磁盘位置", 409) from exc
