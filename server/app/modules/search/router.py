from typing import Annotated

from fastapi import APIRouter, Query

from app.shared.contracts import Page
from app.shared.deps import Database
from app.modules.auth.deps import Viewer, require_admin

from .schema import SearchQuery, SearchResultItem
from .service import search

router = APIRouter(prefix="/search", tags=["全站搜索"])


@router.get("", response_model=Page[SearchResultItem])
async def global_search(db: Database, viewer: Viewer, query: Annotated[SearchQuery, Query()]):
    if query.type == "media":
        require_admin(viewer)
    return await search(db, query, include_media=bool(viewer and viewer.role == "admin"))
