"""备份协议 v1。表定义按外键依赖顺序排列，恢复与导出使用同一映射。"""

from collections import defaultdict
from datetime import datetime

from sqlalchemy import DateTime, insert, select

from app.core.database import async_session
from app.modules import (
    Dex,
    DexGenre,
    Media,
    MediaTag,
    Post,
    PostCategory,
    PostTag,
    dex_to_dex_genres,
    media_to_media_tags,
    post_to_post_tags,
)

TABLES = {
    "postCategories": PostCategory,
    "postTags": PostTag,
    "dexGenres": DexGenre,
    "mediaTags": MediaTag,
    "posts": Post,
    "dexs": Dex,
    "medias": Media,
}
LINKS = {
    "posts": ("_tagIds", post_to_post_tags, "post_id", "post_tag_id", "postTags"),
    "dexs": ("_genreIds", dex_to_dex_genres, "dex_id", "dex_genre_id", "dexGenres"),
    "medias": ("_tagIds", media_to_media_tags, "media_id", "media_tag_id", "mediaTags"),
}


async def collect_data():
    data = {}
    async with async_session() as db:
        # 使 SQLite 各次 SELECT 看到同一快照。
        if db.bind.dialect.name == "sqlite":
            await (await db.connection()).exec_driver_sql("BEGIN")
        for key, model in TABLES.items():
            rows = await db.execute(select(model.__table__).order_by(model.id))
            data[key] = [dict(row) for row in rows.mappings()]
            if key in LINKS:
                field, table, owner, linked, _ = LINKS[key]
                mapping = defaultdict(list)
                for source, target in await db.execute(select(table.c[owner], table.c[linked])):
                    mapping[source].append(target)
                for row in data[key]:
                    row[field] = mapping[row["id"]]
    return data


def validate(data):
    for key in TABLES:
        if not isinstance(data.get(key), list):
            raise ValueError(f"缺少数据段 {key}")
    ids = {key: {row["id"] for row in data[key]} for key in TABLES}
    for post in data["posts"]:
        if post["category_id"] not in ids["postCategories"]:
            raise ValueError("文章引用了不存在的分类")
    for key, (field, _, _, _, target) in LINKS.items():
        if any(set(row.get(field, [])) - ids[target] for row in data[key]):
            raise ValueError(f"{key} 引用了不存在的 {target}")


async def restore(db, data, clear):
    if clear:
        for _, table, *_ in LINKS.values():
            await db.execute(table.delete())
        for model in reversed(TABLES.values()):
            await db.execute(model.__table__.delete())
    for key, model in TABLES.items():
        rows = data[key]
        if not rows:
            continue
        table = model.__table__
        values = []
        for row in rows:
            item = {k: v for k, v in row.items() if k in table.c}
            for column in table.c:
                if isinstance(column.type, DateTime) and item.get(column.name):
                    item[column.name] = datetime.fromisoformat(item[column.name])
            if model is Dex:
                item.setdefault("created_at", None)
            values.append(item)
        # 旧版本的记录可能缺少可选列，按字段集合分批插入。
        batches = defaultdict(list)
        for item in values:
            batches[tuple(sorted(item))].append(item)
        for batch in batches.values():
            await db.execute(insert(table), batch)
        if key in LINKS:
            field, relation, owner, linked, _ = LINKS[key]
            pairs = [
                {owner: row["id"], linked: target} for row in rows for target in row.get(field, [])
            ]
            if pairs:
                await db.execute(insert(relation), pairs)
