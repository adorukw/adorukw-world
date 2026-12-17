"""共享查询与写入原语。由业务模块提供排序白名单、字段与关系。"""

from typing import TypeVar

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import Base

from .contracts import RELATED_LIMIT, SortedPage
from .errors import DomainError

Entity = TypeVar("Entity", bound=Base)


async def require(db: AsyncSession, model: type[Entity], **key) -> Entity:
    row = await db.scalar(select(model).filter_by(**key))
    if row is None:
        raise DomainError("记录不存在", 404)
    return row


async def references(db: AsyncSession, model: type[Entity], ids: list[str]) -> list[Entity]:
    unique = set(ids)
    if not unique:
        return []
    rows = list(await db.scalars(select(model).where(model.id.in_(unique))))
    if len(rows) != len(unique):
        raise DomainError("关联的分类、标签或流派不存在")
    return rows


async def page(db: AsyncSession, stmt, params: SortedPage, column, identifier) -> dict:
    # 只对主键计数，排序字段相同的记录按主键稳定分页。
    ids = stmt.order_by(None).with_only_columns(identifier, maintain_column_froms=True).subquery()
    total = await db.scalar(select(func.count()).select_from(ids))
    order = column.desc() if params.order == "desc" else column.asc()
    query = stmt.order_by(order, identifier).offset(params.skip).limit(params.limit)
    return dict(
        items=list(await db.scalars(query)), total=total, skip=params.skip, limit=params.limit
    )


async def related(db, stmt, entity_id, link_id, facet_id, source_id):
    """用关系表自查询统计共有标签，避免先载入整篇文章或完整图鉴。"""
    facets = select(facet_id).where(link_id == source_id)
    ranks = (
        select(link_id.label("item"), func.count().label("score"))
        .where(link_id != source_id, facet_id.in_(facets))
        .group_by(link_id)
        .subquery()
    )
    query = (
        stmt.join(ranks, entity_id == ranks.c.item)
        .order_by(ranks.c.score.desc(), entity_id)
        .limit(RELATED_LIMIT)
    )
    return list(await db.scalars(query))


async def save(db: AsyncSession, row: Entity, values: dict) -> Entity:
    for field, value in values.items():
        setattr(row, field, value)
    db.add(row)
    await db.commit()
    return row


async def remove(db: AsyncSession, row: Base):
    await db.delete(row)
    await db.commit()
