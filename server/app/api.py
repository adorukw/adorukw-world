"""只注册 v2。新增业务接口默认需要管理员权限，公开读接口逐项声明。"""

from functools import wraps
from inspect import iscoroutinefunction

from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse, Response
from fastapi.routing import APIRoute

from app.shared.contracts import Failure, Success
from app.core.config import API_PREFIX
from app.modules.auth import router as auth
from app.modules.auth.deps import require_admin, verify_write
from app.modules.backup import router as backup
from app.modules.dex import router as dex
from app.modules.dex_genre import router as genres
from app.modules.library import router as library
from app.modules.media import router as media
from app.modules.media_tag import router as media_tags
from app.modules.post import router as posts
from app.modules.post_category import router as categories
from app.modules.post_tag import router as tags
from app.modules.search import router as search
from app.modules.system import router as system

RESOURCES = (
    posts.router,
    categories.router,
    tags.router,
    dex.router,
    genres.router,
    media.router,
    media_tags.router,
    search.router,
    system.router,
    auth.router,
    auth.users,
    library.router,
    backup.router,
)
PUBLIC_READS = {
    "/system/info",
    "/system/site",
    "/posts/slug/{slug}/dex",
    "/dex/slug/{slug}/posts",
    "/dex/slug/{slug}/logs",
    "/search",
    "/posts",
    "/post-categories",
    "/post-tags",
    "/posts/stats",
    "/posts/summaries",
    "/posts/archives",
    "/posts/slug/{slug}",
    "/posts/slug/{slug}/related",
    "/dex/stats",
    "/dex/archives",
    "/dex/slug/{slug}",
    "/dex/slug/{slug}/related",
}
ERRORS = {
    code: {"model": Failure}
    for code in (400, 401, 403, 404, 409, 413, 415, 422, 429, 500, 502, 503)
}


def envelope(endpoint):
    # 同步的密码计算和身份库操作保留在线程池，避免占用事件循环。
    @wraps(endpoint)
    async def run_async(**kwargs):
        return {"data": await endpoint(**kwargs)}

    @wraps(endpoint)
    def run_sync(**kwargs):
        return {"data": endpoint(**kwargs)}

    return run_async if iscoroutinefunction(endpoint) else run_sync


def register(app):
    current = APIRouter(prefix=API_PREFIX, responses=ERRORS)
    for resource in RESOURCES:
        for route in resource.routes:
            if not isinstance(route, APIRoute):
                continue
            read = route.methods == {"GET"}
            checks = []
            if resource is not auth.router and not (read and route.path in PUBLIC_READS):
                checks.append(Depends(require_admin))
            if not read:
                checks.append(Depends(verify_write))
            # 归档和缩略图直接传输，仍沿用同一套权限与错误响应。
            raw = route.status_code == 204 or route.response_class in (FileResponse, Response)
            current.add_api_route(
                route.path,
                route.endpoint if raw else envelope(route.endpoint),
                methods=route.methods,
                responses=route.responses,
                response_model=None if raw else Success[route.response_model],
                response_class=route.response_class,
                status_code=route.status_code,
                tags=route.tags,
                dependencies=checks,
                summary=route.summary,
                description=route.description,
            )
    app.include_router(current)
