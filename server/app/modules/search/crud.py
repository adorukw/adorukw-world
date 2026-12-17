"""各来源只合并 ID 和排序列。分页之后才加载当前页实体及其关联。"""

from dataclasses import dataclass

from sqlalchemy import func, literal, or_, select, union_all

from app.modules import Dex, DexGenre, Media, MediaTag, Post, PostCategory, PostTag

from .schema import SearchQuery


@dataclass(frozen=True)
class Source:
    model: type
    fields: tuple
    facets: tuple
    timestamp: object

    def matches(self, word: str):
        def contains(column):
            return column.icontains(word, autoescape=True)

        return or_(
            *(contains(col) for col in self.fields),
            *(
                rel.any(contains(name)) if rel.property.uselist else rel.has(contains(name))
                for rel, name in self.facets
            ),
        )

    def matched_fields(self, item, words):
        values = {col.key: getattr(item, col.key) for col in self.fields}
        for rel, _ in self.facets:
            value = getattr(item, rel.key)
            values[rel.key] = (
                " ".join(x.name for x in value)
                if rel.property.uselist
                else getattr(value, "name", "")
            )
        return [
            key
            for key, text in values.items()
            if text and any(w.lower() in text.lower() for w in words)
        ]


SOURCES = {
    "post": Source(
        Post,
        (Post.title, Post.description, Post.content),
        ((Post.category, PostCategory.name), (Post.tags, PostTag.name)),
        Post.published_at,
    ),
    "dex": Source(
        Dex,
        (
            Dex.title,
            Dex.original_title,
            Dex.summary,
            Dex.comment,
            Dex.creator,
            Dex.platform,
            Dex.country,
        ),
        ((Dex.genres, DexGenre.name),),
        Dex.created_at,
    ),
    "media": Source(
        Media,
        (Media.title, Media.file_path, Media.original_name, Media.description, Media.alt_text),
        ((Media.tags, MediaTag.name),),
        Media.uploaded_at,
    ),
}


def candidates(kind, source, words):
    model = source.model
    stmt = select(
        literal(kind).label("kind"), model.id, model.title, source.timestamp.label("stamp")
    )
    stmt = stmt.where(Post.public() if model is Post else model.deleted_at.is_(None))
    # 各关键词独立使用 EXISTS，允许两个词命中不同标签，主记录无需去重。
    return stmt.where(*(source.matches(word) for word in words))


async def search_page(db, query: SearchQuery, *, include_media: bool):
    words = query.q.split()
    union = union_all(
        *(
            candidates(k, s, words)
            for k, s in SOURCES.items()
            if (not query.type or k == query.type) and (include_media or k != "media")
        )
    ).subquery()
    total = await db.scalar(select(func.count()).select_from(union))
    c = union.c
    keys = (
        await db.execute(
            select(c.kind, c.id)
            .order_by(c.stamp.desc(), c.title, c.kind, c.id)
            .offset(query.skip)
            .limit(query.limit)
        )
    ).all()
    entities = {}
    for kind, source in SOURCES.items():
        ids = [key.id for key in keys if key.kind == kind]
        if ids:
            model = source.model
            rows = await db.scalars(
                select(model).where(
                    model.id.in_(ids),
                    Post.public() if model is Post else model.deleted_at.is_(None),
                )
            )
            entities.update({(kind, row.id): row for row in rows})
    return [(key.kind, entities[key]) for key in keys if key in entities], total
