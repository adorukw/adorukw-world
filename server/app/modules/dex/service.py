from collections import Counter

from sqlalchemy import select

from app.common.errors import DomainError
from app.common.repository import references, save
from app.modules import Dex, DexGenre

from . import crud
from .schema import DexCreate, DexStats, DexUpdate


async def write(db, data: DexCreate | DexUpdate, entry: Dex | None = None):
    values = data.model_dump(exclude_unset=entry is not None)
    if "genre_ids" in values:
        values["genres"] = await references(db, DexGenre, values.pop("genre_ids"))
    return await save(db, entry or Dex(), values)


async def stats(db):
    categories, statuses = Counter(), Counter()
    total = rating = 0
    for category, status, count, subtotal in await crud.grouped_stats(db):
        categories[category] += count
        statuses[status] += count
        rating += subtotal
        total += count
    return DexStats(
        total=total,
        by_category=categories,
        by_status=statuses,
        average_rating=round(rating / total, 1) if total else 0,
    )


async def recommendations(db, slug):
    identifier = await db.scalar(select(Dex.id).where(Dex.slug == slug))
    if not identifier:
        raise DomainError("图鉴不存在", 404)
    return await crud.get_related_dex(db, identifier)
