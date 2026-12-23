"""uv run python -m scripts.seed_terms 仅补齐常用分类、标签和题材。"""

import asyncio

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.taxonomy import TermCreate
from app.core.database import async_session, init_db
from app.modules import DexGenre, MediaTag, PostCategory, PostTag
from app.modules.post_category.schema import PostCategoryCreate


def term(name: str, slug: str, color: str) -> TermCreate:
    return TermCreate(name=name, slug=slug, color=color)


# 分类色也用于文章卡片的边框。排序值留出间隔，方便在管理页插入新分类。
CATEGORIES = [
    PostCategoryCreate(
        name=name, slug=slug, color=color, description=description, sort_order=order * 10
    )
    for order, (name, slug, color, description) in enumerate(
        [
            ("技术笔记", "tech", "#397BCE", "编程学习、技术原理和问题排查"),
            ("开发日志", "projects", "#319473", "项目进展、功能设计和版本记录"),
            ("工具折腾", "tools", "#528CA5", "开发环境、实用工具和个人服务器"),
            ("游戏手记", "gaming", "#DE5242", "游戏体验、攻略和通关记录"),
            ("影音随记", "reviews", "#9463BD", "动画、影视和音乐感想"),
            ("读书笔记", "reading", "#BD8431", "阅读摘录、书评和思考"),
            ("生活随笔", "life", "#DE7394", "日常见闻和个人随想"),
            ("旅行见闻", "travel", "#7B9C39", "旅途见闻、路线和照片"),
        ],
        start=1,
    )
]

POST_TAGS = [
    term("前端", "frontend", "#397BCE"),
    term("后端", "backend", "#5263AD"),
    term("Vue", "vue", "#319473"),
    term("TypeScript", "typescript", "#3178C6"),
    term("CSS", "css", "#9452BD"),
    term("Python", "python", "#3973A5"),
    term("FastAPI", "fastapi", "#219484"),
    term("SQLite", "sqlite", "#4284AD"),
    term("Git", "git", "#DE5242"),
    term("Linux", "linux", "#637384"),
    term("Docker", "docker", "#318CCE"),
    term("Nginx", "nginx", "#398C52"),
    term("Tailscale", "tailscale", "#6B739C"),
    term("建站", "blogging", "#318C94"),
    term("踩坑记录", "troubleshooting", "#DE7339"),
    term("像素艺术", "pixel-art", "#BD5294"),
    term("GBA", "gba", "#7352B5"),
    term("宝可梦", "pokemon", "#CE9421"),
    term("摄影", "photography", "#528C6B"),
    term("年度回顾", "year-in-review", "#BD6352"),
]

DEX_GENRES = [
    term("冒险", "adventure", "#DE7339"),
    term("奇幻", "fantasy", "#9463BD"),
    term("科幻", "sci-fi", "#397BCE"),
    term("悬疑", "mystery", "#635A94"),
    term("推理", "detective", "#526B94"),
    term("恐怖", "horror", "#944252"),
    term("剧情", "drama", "#528C6B"),
    term("喜剧", "comedy", "#CE9421"),
    term("爱情", "romance", "#DE7394"),
    term("日常", "slice-of-life", "#6B9C52"),
    term("治愈", "healing", "#319C94"),
    term("校园", "school", "#528CC6"),
    term("热血", "shonen", "#DE5242"),
    term("历史", "history", "#A57342"),
    term("纪实", "nonfiction", "#637384"),
    term("动作", "action", "#C65239"),
    term("角色扮演", "rpg", "#7352B5"),
    term("回合制", "turn-based", "#527BB5"),
    term("策略", "strategy", "#428484"),
    term("解谜", "puzzle", "#BD8431"),
    term("模拟经营", "simulation", "#528C42"),
    term("原声音乐", "soundtrack", "#9463BD"),
    term("摇滚", "rock", "#AD526B"),
    term("电子音乐", "electronic", "#398CAD"),
]

MEDIA_TAGS = [
    term("文章封面", "post-cover", "#397BCE"),
    term("图鉴封面", "dex-cover", "#DE5242"),
    term("正文插图", "illustration", "#DE7339"),
    term("截图", "screenshot", "#528C6B"),
    term("照片", "photo", "#319C94"),
    term("头像", "avatar", "#DE7394"),
    term("图标", "icon", "#9463BD"),
    term("背景", "background", "#528CA5"),
    term("像素素材", "pixel-art", "#BD8431"),
    term("背景音乐", "music", "#7352B5"),
    term("音效", "sfx", "#318C94"),
    term("电子书", "ebook", "#A57342"),
]


async def add_missing(db: AsyncSession, model, defaults):
    existing = (await db.execute(select(model.name, model.slug))).all()
    names = {name.strip().casefold() for name, _ in existing}
    slugs = {slug.strip().casefold() for _, slug in existing}
    added = []
    for item in defaults:
        name, slug = item.name.casefold(), item.slug.casefold()
        if name in names or slug in slugs:
            continue
        added.append(model(**item.model_dump()))
        names.add(name)
        slugs.add(slug)
    db.add_all(added)
    return added


async def add_defaults(db: AsyncSession):
    return (
        await add_missing(db, PostCategory, CATEGORIES),
        await add_missing(db, PostTag, POST_TAGS),
        await add_missing(db, DexGenre, DEX_GENRES),
        await add_missing(db, MediaTag, MEDIA_TAGS),
    )


async def seed():
    await init_db()
    async with async_session.begin() as db:
        categories, tags, genres, media_tags = await add_defaults(db)
    print(
        f"新增文章分类 {len(categories)}，文章标签 {len(tags)}，图鉴题材 {len(genres)}，媒体标签 {len(media_tags)}。"
    )


if __name__ == "__main__":
    asyncio.run(seed())
