from sqlalchemy import func, select
from sqlalchemy.orm import defer

from app.common.repository import page, related
from app.modules import Dex, dex_to_dex_genres

from .schema import DexQuery

SORTS = {"title": Dex.title, "rating": Dex.rating, "year": Dex.year, "createdAt": Dex.created_at}


async def get_dex(db, query: DexQuery):
    stmt = select(Dex).where(
        Dex.deleted_at.is_not(None) if query.trash else Dex.deleted_at.is_(None)
    )
    if query.q:
        stmt = stmt.where(
            Dex.title.icontains(query.q, autoescape=True)
            | Dex.slug.icontains(query.q, autoescape=True)
            | Dex.original_title.icontains(query.q, autoescape=True)
        )
    if query.favorite is not None:
        stmt = stmt.where(Dex.favorite == query.favorite)
    if query.category:
        stmt = stmt.where(Dex.category == query.category)
    if query.status:
        stmt = stmt.where(Dex.status == query.status)
    if query.sort == "rating":
        stmt = stmt.order_by(Dex.rating.is_(None))
    return await page(db, stmt, query, SORTS[query.sort], Dex.id)


async def get_archive_dex(db):
    return list(
        await db.scalars(
            select(Dex)
            .where(Dex.deleted_at.is_(None))
            .options(defer(Dex.comment), defer(Dex.summary), defer(Dex.private_note))
        )
    )


async def grouped_stats(db):
    return await db.execute(
        select(Dex.category, Dex.status, func.count(), func.count(Dex.rating), func.sum(Dex.rating))
        .where(Dex.deleted_at.is_(None))
        .group_by(Dex.category, Dex.status)
    )


async def get_related_dex(db, source_id):
    links = dex_to_dex_genres.c
    return await related(
        db,
        select(Dex).where(Dex.deleted_at.is_(None)),
        Dex.id,
        links.dex_id,
        links.dex_genre_id,
        source_id,
    )
