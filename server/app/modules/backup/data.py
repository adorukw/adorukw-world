"""备份协议 v1。表定义按外键依赖顺序排列，恢复与导出使用同一映射。"""

import re
from collections import defaultdict
from datetime import datetime

from sqlalchemy import DateTime, insert, select

from app.modules import (
    Dex,
    DexGenre,
    DexLog,
    Media,
    MediaTag,
    Post,
    PostCategory,
    PostRevision,
    PostTag,
    SiteSettings,
    dex_to_dex_genres,
    media_to_media_tags,
    post_to_dex,
    post_to_post_tags,
)
from app.modules.dex.details import validate_details
from app.modules.library.schema import Site

TABLES = {
    "postCategories": PostCategory,
    "postTags": PostTag,
    "dexGenres": DexGenre,
    "mediaTags": MediaTag,
    "medias": Media,
    "posts": Post,
    "dexs": Dex,
    "postRevisions": PostRevision,
    "dexLogs": DexLog,
    "siteSettings": SiteSettings,
}
LINKS = {
    "posts": ("_tagIds", post_to_post_tags, "post_id", "post_tag_id", "postTags"),
    "dexs": ("_genreIds", dex_to_dex_genres, "dex_id", "dex_genre_id", "dexGenres"),
    "medias": ("_tagIds", media_to_media_tags, "media_id", "media_tag_id", "mediaTags"),
}


CONTENT = {"posts", "dexs", "medias", "postRevisions", "dexLogs"}


async def collect_data(db):
    data = {}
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
    links = defaultdict(list)
    for post_id, dex_id in await db.execute(select(post_to_dex)):
        links[post_id].append(dex_id)
    for row in data["posts"]:
        row["_dexIds"] = sorted(links[row["id"]])
    return data


def upgrade_legacy(data):
    for key in ("postRevisions", "dexLogs", "siteSettings"):
        data.setdefault(key, [])
    # 早期表单允许别名里出现空格，转成当前路由可识别的短横线。
    for key in ("postCategories", "postTags", "dexGenres", "mediaTags", "posts", "dexs", "medias"):
        for row in data.get(key, []):
            if "slug" in row:
                row["slug"] = re.sub(r"\s+", "-", row["slug"].strip())
    for post in data.get("posts", []):
        if post.get("published"):
            post["published_at"] = post.get("created_at")
    for entry in data.get("dexs", []):
        if entry.get("status") in {"playing", "watching", "reading", "listening", "doing"}:
            entry["status"] = "in_progress"
        if entry.get("rating") in (0, -1):
            entry["rating"] = None
        if entry.get("year") == 0:
            entry["year"] = None
        # 旧表单用空字符串表示日期未知，直接写入会触发结束日期早于开始日期的约束。
        for field in ("start_date", "finish_date"):
            if entry.get(field) == "":
                entry[field] = None
        start, finish = entry.get("start_date"), entry.get("finish_date")
        if start and finish and start > finish:
            entry["start_date"], entry["finish_date"] = finish, start


def validate(data):
    for key in TABLES:
        if not isinstance(data.get(key), list):
            raise ValueError(f"缺少数据段 {key}")
    for entry in data["dexs"]:
        if "details" in entry:
            entry["details"] = validate_details(entry["category"], entry["details"])
    ids = {key: {row["id"] for row in data[key]} for key in TABLES}
    for post in data["posts"]:
        if post["category_id"] not in ids["postCategories"]:
            raise ValueError("文章引用了不存在的分类")
        if set(post.get("_dexIds", [])) - ids["dexs"]:
            raise ValueError("文章引用了不存在的图鉴")
    for key, field, target in (
        ("postRevisions", "post_id", "posts"),
        ("dexLogs", "dex_id", "dexs"),
        ("posts", "cover_media_id", "medias"),
        ("dexs", "cover_media_id", "medias"),
    ):
        if any(row.get(field) is not None and row[field] not in ids[target] for row in data[key]):
            raise ValueError(f"{key} 引用了不存在的 {target}")
    for row in data["siteSettings"]:
        if row["id"] != "site":
            raise ValueError("站点配置标识无效")
        Site.model_validate(row["config"])
    for key, (field, _, _, _, target) in LINKS.items():
        if any(set(row.get(field, [])) - ids[target] for row in data[key]):
            raise ValueError(f"{key} 引用了不存在的 {target}")


async def clear_data(db, *, content_only=False):
    # 先删除关联，再按外键依赖的逆序清理。身份库始终独立。
    await db.execute(post_to_dex.delete())
    for _, table, *_ in LINKS.values():
        await db.execute(table.delete())
    for key, model in reversed(TABLES.items()):
        if not content_only or key in CONTENT:
            await db.execute(model.__table__.delete())


async def restore(db, data, clear):
    if clear:
        await clear_data(db)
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

    links = [
        dict(post_id=row["id"], dex_id=target)
        for row in data["posts"]
        for target in row.get("_dexIds", [])
    ]
    if links:
        await db.execute(insert(post_to_dex), links)
