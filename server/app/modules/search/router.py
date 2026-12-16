from typing import Annotated

from fastapi import APIRouter, Query

from app.common.contracts import Page
from app.common.deps import Database

from .schema import SearchQuery, SearchResultItem
from .service import search

router = APIRouter(prefix="/search", tags=["全站搜索"])


@router.get("", response_model=Page[SearchResultItem])
async def global_search(db: Database, query: Annotated[SearchQuery, Query()]):
    return await search(db, query)
