from collections import Counter

from sqlalchemy import select

from app.shared.errors import DomainError
from app.shared.repository import references, save
from app.modules import Dex, DexGenre
from app.modules.library.service import bind_cover

from . import crud
from .details import validate_details
from .schema import DexCreate, DexStats, DexUpdate


async def write(db, data: DexCreate | DexUpdate, entry: Dex | None = None):
    values = data.model_dump(exclude_unset=entry is not None)
    await bind_cover(db, values)

    # 部分更新时把新值与原记录合并后再校验跨字段关系。
    def field(name):
        return values.get(name, getattr(entry, name, None))

    if entry:
        if "details" not in values and field("category") != entry.category:
            values["details"] = {}
        if "details" in values:
            try:
                values["details"] = validate_details(field("category"), values["details"])
            except ValueError as exc:
                raise DomainError("图鉴补充资料与分类不匹配或超出范围") from exc
    start, finish = field("start_date"), field("finish_date")
    if start and finish and start > finish:
        raise DomainError("完成日期不能早于开始日期")
    progress, total = field("progress"), field("progress_total")
    if progress is not None and total is not None and progress > total:
        raise DomainError("当前进度不能超过总进度")
    if "genre_ids" in values:
        values["genres"] = await references(db, DexGenre, values.pop("genre_ids"))
    row = await save(db, entry or Dex(), values)
    await db.refresh(row, ["cover_alt"])
    return row


async def stats(db):
    categories, statuses = Counter(), Counter()
    total = rating = rated = 0
    for category, status, count, number, subtotal in await crud.grouped_stats(db):
        categories[category] += count
        statuses[status] += count
        rating += subtotal or 0
        rated += number
        total += count
    return DexStats(
        total=total,
        by_category=categories,
        by_status=statuses,
        rated_count=rated,
        average_rating=round(rating / rated, 1) if rated else None,
    )


async def recommendations(db, slug):
    identifier = await db.scalar(select(Dex.id).where(Dex.slug == slug, Dex.deleted_at.is_(None)))
    if not identifier:
        raise DomainError("图鉴不存在", 404)
    return await crud.get_related_dex(db, identifier)
