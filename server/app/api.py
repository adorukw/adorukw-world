"""统一注册业务路由。v1 只适配历史地址和成功响应，业务逻辑共用。"""

from functools import wraps

from fastapi import APIRouter
from fastapi.routing import APIRoute
from pydantic import BaseModel

from app.common.contracts import Failure, Success
from app.core.config import API_PREFIX, LEGACY_PREFIX, settings
from app.modules.dex import router as dex
from app.modules.dex_genre import router as genres
from app.modules.media import router as media
from app.modules.media_tag import router as media_tags
from app.modules.post import router as posts
from app.modules.post_category import router as categories
from app.modules.post_tag import router as tags
from app.modules.search import router as search
from app.modules.system import router as system

RESOURCES = (
    (posts.router, "/posts"),
    (categories.router, "/post_categories"),
    (tags.router, "/post_tags"),
    (dex.router, "/dexs"),
    (genres.router, "/dex_genres"),
    (media.router, "/medias"),
    (media_tags.router, "/media_tags"),
    (system.router, "/system"),
    (search.router, "/search"),
)
ERRORS = {code: {"model": Failure} for code in (400, 403, 404, 409, 413, 415, 422, 500)}


def adapt(endpoint, transform):
    @wraps(endpoint)
    async def run(**kwargs):
        return transform(await endpoint(**kwargs))

    return run


def bind(router, path, route, model, transform=None, status=None):
    router.add_api_route(
        path,
        adapt(route.endpoint, transform) if transform else route.endpoint,
        methods=route.methods,
        response_model=model,
        status_code=status or route.status_code,
        tags=route.tags,
        summary=route.summary,
        description=route.description,
    )


class LegacySystemInfo(BaseModel):
    launch_date: str


def bind_legacy(router, path, route):
    if path in ("/posts", "/dexs", "/medias") and "GET" in route.methods:
        model = route.response_model.model_fields["items"].annotation
        bind(router, path, route, model, lambda page: page["items"])
    elif path == "/system/info":
        bind(
            router,
            path,
            route,
            LegacySystemInfo,
            lambda info: {"launch_date": info.launch_date.isoformat()},
        )
    else:
        status = (
            200 if path in ("/media_tags", "/medias/upload") and "POST" in route.methods else None
        )
        bind(router, path, route, route.response_model, status=status)


def register(app):
    current = APIRouter(prefix=API_PREFIX, responses=ERRORS)
    legacy = APIRouter(prefix=LEGACY_PREFIX, deprecated=True, responses=ERRORS)
    if settings.legacy_api:
        legacy.include_router(posts.legacy)
    for resource, old_prefix in RESOURCES:
        for route in resource.routes:
            if not isinstance(route, APIRoute):
                continue
            if route.status_code == 204:
                bind(current, route.path, route, None)
            else:
                bind(
                    current,
                    route.path,
                    route,
                    Success[route.response_model],
                    lambda result: {"data": result},
                )
            if settings.legacy_api:
                bind_legacy(legacy, old_prefix + route.path.removeprefix(resource.prefix), route)
    app.include_router(current)
    if settings.legacy_api:
        app.include_router(legacy)
