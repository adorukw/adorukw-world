"""分类、标签和流派共用的字典查询与写入。"""

from fastapi import APIRouter
from sqlalchemy import func, select

from .contracts import Color, Input, Label, Output, Slug
from .deps import Database
from .errors import DomainError
from .repository import remove, require, save


class TermCreate(Input):
    name: Label
    slug: Slug
    color: Color | None = None


class TermUpdate(Input):
    required_values = {"name", "slug"}
    name: Label | None = None
    slug: Slug | None = None
    color: Color | None = None


class Term(Output):
    id: str
    name: str
    slug: str
    color: str | None = None


class CountedTerm(Term):
    count: int = 0


def term_router(
    prefix,
    model,
    *,
    create=TermCreate,
    update=TermUpdate,
    output=Term,
    count_column=None,
    protect_links=False,
):
    """按关联键预聚合计数，空分类由外连接保留，避免逐项查询。"""
    router = APIRouter(prefix=prefix, tags=[prefix.strip("/")])
    stmt = select(model)
    if count_column is not None:
        counts = (
            select(count_column.label("key"), func.count().label("n"))
            .group_by(count_column)
            .subquery()
        )
        stmt = select(model, counts.c.n).outerjoin(counts, counts.c.key == model.id)

    def serialize(row):
        dto = output.model_validate(row[0])
        if count_column is not None:
            dto.count = row[1] or 0
        return dto

    async def one(db, condition):
        row = (await db.execute(stmt.where(condition))).one_or_none()
        if row is None:
            raise DomainError("记录不存在", 404)
        return serialize(row)

    @router.get("", response_model=list[output])
    async def list_terms(db: Database):
        return [serialize(row) for row in await db.execute(stmt.order_by(model.name, model.id))]

    @router.get("/slug/{slug}", response_model=output)
    async def by_slug(slug: str, db: Database):
        return await one(db, model.slug == slug)

    @router.get("/{item_id}", response_model=output)
    async def by_id(item_id: str, db: Database):
        return await one(db, model.id == item_id)

    @router.post("", response_model=output, status_code=201)
    async def create_term(data: create, db: Database):
        return await save(db, model(), data.model_dump())

    @router.put("/{item_id}", response_model=output)
    async def update_term(item_id: str, data: update, db: Database):
        item = await require(db, model, id=item_id)
        await save(db, item, data.model_dump(exclude_unset=True))
        return await one(db, model.id == item_id) if count_column is not None else item

    @router.delete("/{item_id}", status_code=204)
    async def delete_term(item_id: str, db: Database):
        item = await require(db, model, id=item_id)
        if protect_links and await db.scalar(
            select(count_column).where(count_column == item_id).limit(1)
        ):
            raise DomainError("请先将该分类下的文章移至其他分类", 409)
        await remove(db, item)

    return router
