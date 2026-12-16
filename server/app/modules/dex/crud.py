from sqlalchemy import func, select
from sqlalchemy.orm import defer

from app.common.repository import page, related
from app.modules import Dex, dex_to_dex_genres

from .schema import DexQuery

SORTS = {"title": Dex.title, "rating": Dex.rating, "year": Dex.year, "createdAt": Dex.created_at}


async def get_dex(db, query: DexQuery):
    stmt = select(Dex)
    if query.category:
        stmt = stmt.where(Dex.category == query.category)
    if query.status:
        stmt = stmt.where(Dex.status == query.status)
    return await page(db, stmt, query, SORTS[query.sort], Dex.id)


async def get_archive_dex(db):
    return list(await db.scalars(select(Dex).options(defer(Dex.comment), defer(Dex.summary))))


async def grouped_stats(db):
    return await db.execute(
        select(Dex.category, Dex.status, func.count(), func.sum(Dex.rating)).group_by(
            Dex.category, Dex.status
        )
    )


async def get_related_dex(db, source_id):
    links = dex_to_dex_genres.c
    return await related(db, select(Dex), Dex.id, links.dex_id, links.dex_genre_id, source_id)
