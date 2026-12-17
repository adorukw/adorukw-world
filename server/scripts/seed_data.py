import asyncio
import random
import uuid
import wave
from datetime import datetime, timedelta, timezone
from io import BytesIO
from typing import get_args

from faker import Faker
from PIL import Image
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import async_session, init_db
from app.modules import (
    Dex,
    DexGenre,
    Media,
    MediaTag,
    Post,
    PostCategory,
    PostTag,
)
from app.modules.dex.enums import Category, Status
from app.modules.media.storage import store
from app.modules.post.service import calculate_reading_time
from scripts.backup import TABLES

fake = Faker("zh_CN")

# ============================================================
# 固定种子：分类、标签、题材（数量少且语义明确，手动定义）
# ============================================================

CATEGORIES = [
    {"name": "技术笔记", "slug": "tech", "icon": "💻", "color": "#3C5AA6"},
    {"name": "生活随笔", "slug": "life", "icon": "🌸", "color": "#FF7300"},
    {"name": "开发日志", "slug": "projects", "icon": "🚀", "color": "#FF0000"},
    {"name": "读书笔记", "slug": "reading", "icon": "📚", "color": "#7B5BA6"},
    {"name": "游戏人生", "slug": "gaming", "icon": "🎮", "color": "#FFDE00"},
    {"name": "创意思考", "slug": "creative", "icon": "✨", "color": "#9CBB0F"},
]

TAGS = [
    # 语言/框架
    {"name": "Vue", "slug": "vue", "color": "#42b883"},
    {"name": "React", "slug": "react", "color": "#61dafb"},
    {"name": "TypeScript", "slug": "typescript", "color": "#3178c6"},
    {"name": "Node.js", "slug": "nodejs", "color": "#68a063"},
    {"name": "Python", "slug": "python", "color": "#3776AB"},
    {"name": "Rust", "slug": "rust", "color": "#DEA584"},
    {"name": "Go", "slug": "go", "color": "#00ADD8"},
    # 领域
    {"name": "前端", "slug": "frontend", "color": "#FF7300"},
    {"name": "后端", "slug": "backend", "color": "#3C5AA6"},
    {"name": "CSS", "slug": "css", "color": "#264de4"},
    {"name": "数据库", "slug": "database", "color": "#336791"},
    {"name": "DevOps", "slug": "devops", "color": "#FF6B6B"},
    # 杂项
    {"name": "像素艺术", "slug": "pixel-art", "color": "#FFDE00"},
    {"name": "游戏开发", "slug": "game-dev", "color": "#FF0000"},
    {"name": "机器学习", "slug": "ml", "color": "#FF6F00"},
    {"name": "区块链", "slug": "blockchain", "color": "#121D33"},
    {"name": "生活", "slug": "life", "color": "#9CBB0F"},
    {"name": "摄影", "slug": "photography", "color": "#E91E63"},
]

DEX_GENRES = [
    {"name": "冒险", "slug": "adventure", "color": "#FF6B6B"},
    {"name": "奇幻", "slug": "fantasy", "color": "#4ECDC4"},
    {"name": "犯罪", "slug": "crime", "color": "#45B7D1"},
    {"name": "剧情", "slug": "drama", "color": "#96CEB4"},
    {"name": "RPG", "slug": "rpg", "color": "#FFEAA7"},
    {"name": "动作RPG", "slug": "action-rpg", "color": "#F7DC6F"},
    {"name": "开放世界", "slug": "open-world", "color": "#BB8FCE"},
    {"name": "爱情", "slug": "romance", "color": "#85C1E9"},
    {"name": "科幻", "slug": "sci-fi", "color": "#F1948A"},
    {"name": "悬疑", "slug": "mystery", "color": "#7FB3D5"},
    {"name": "动作冒险", "slug": "action-adventure", "color": "#82E0AA"},
    {"name": "史诗", "slug": "epic", "color": "#F8C471"},
    {"name": "黑暗奇幻", "slug": "dark-fantasy", "color": "#85929E"},
    {"name": "回合制", "slug": "turn-based", "color": "#A3E4D7"},
    {"name": "前卫摇滚", "slug": "progressive-rock", "color": "#D7BDE2"},
    {"name": "另类摇滚", "slug": "alternative-rock", "color": "#DDA0DD"},
    {"name": "动画", "slug": "anime", "color": "#FF69B4"},
    {"name": "搞笑", "slug": "comedy", "color": "#FFD700"},
    {"name": "恐怖", "slug": "horror", "color": "#4A4A4A"},
    {"name": "战争", "slug": "war", "color": "#8B4513"},
    {"name": "历史", "slug": "history", "color": "#CD853F"},
    {"name": "纪录片", "slug": "documentary", "color": "#2E8B57"},
]

DEX_CATEGORIES = get_args(Category)
DEX_STATUSES = get_args(Status)
MEDIA_FORMATS = {".pdf": "application/pdf", ".wav": "audio/wav", ".png": "image/png"}

MEDIA_TAGS = [
    {"name": "风景", "slug": "landscape", "color": "#4CAF50"},
    {"name": "人物", "slug": "portrait", "color": "#FF9800"},
    {"name": "截图", "slug": "screenshot", "color": "#2196F3"},
    {"name": "图标", "slug": "icon", "color": "#9C27B0"},
    {"name": "背景", "slug": "background", "color": "#607D8B"},
    {"name": "素材", "slug": "asset", "color": "#795548"},
    {"name": "设计稿", "slug": "design", "color": "#E91E63"},
    {"name": "音乐", "slug": "music", "color": "#FF5722"},
    {"name": "音效", "slug": "sfx", "color": "#00BCD4"},
    {"name": "配音", "slug": "voice", "color": "#8BC34A"},
    {"name": "视频素材", "slug": "video-asset", "color": "#3F51B5"},
    {"name": "动画", "slug": "animation", "color": "#FFC107"},
]


# ============================================================
# 辅助函数
# ============================================================


def random_date(start_year: int = 2023, end_year: int = 2026) -> str:
    """生成 YYYY-MM-DD 格式随机日期"""
    start = datetime(start_year, 1, 1, tzinfo=timezone.utc)
    end = datetime(end_year, 6, 1, tzinfo=timezone.utc)
    delta = end - start
    random_days = random.randint(0, delta.days)
    return (start + timedelta(days=random_days)).strftime("%Y-%m-%d")


def generate_slug() -> str:
    """生成独立的示例地址。"""
    words = fake.words(nb=random.randint(2, 5), unique=True)
    return "-".join(words).lower() + "-" + uuid.uuid4().hex[:10]


def generate_markdown_content(min_sections: int = 3, max_sections: int = 6) -> str:
    """生成随机 Markdown 文章内容"""
    sections = []
    for _ in range(random.randint(min_sections, max_sections)):
        heading = f"{'#' * random.randint(2, 3)} {fake.sentence(nb_words=4)}"
        paragraphs = []
        for _ in range(random.randint(2, 5)):
            paragraphs.append(fake.paragraph(nb_sentences=random.randint(3, 8)))

        # 随机插入代码块、列表或引用
        extra = ""
        roll = random.random()
        if roll < 0.3:
            lang = random.choice(
                [
                    "python",
                    "typescript",
                    "javascript",
                    "rust",
                    "go",
                    "bash",
                    "css",
                    "html",
                ]
            )
            code = "\n".join(
                " ".join(fake.words(nb=random.randint(3, 8))) for _ in range(random.randint(3, 6))
            )
            extra = f"\n\n```{lang}\n{code}\n```\n"
        elif roll < 0.5:
            items = "\n".join(f"- {fake.sentence(nb_words=4)}" for _ in range(random.randint(3, 6)))
            extra = f"\n\n{items}\n"
        elif roll < 0.6:
            extra = f"\n\n> {fake.paragraph(nb_sentences=2)}\n"

        sections.append(f"{heading}\n\n{chr(10).join(paragraphs)}{extra}")

    result = "\n\n---\n\n".join(sections)

    # 可选：加一张随机图片
    if random.random() < 0.4:
        result += f"\n\n![{fake.word()}](https://picsum.photos/seed/{fake.word()}/800/400)\n"

    return result


def seed_terms(db, model, rows):
    terms = [model(**row) for row in rows]
    db.add_all(terms)
    return terms


def seed_posts(db: AsyncSession, categories: list[PostCategory], tags: list[PostTag], count=100):
    post_titles = set()

    for _ in range(count):
        # 生成不重复标题
        while True:
            title = fake.sentence(nb_words=random.randint(4, 10)).rstrip(".")
            if title not in post_titles:
                post_titles.add(title)
                break

        slug = generate_slug()
        description = fake.paragraph(nb_sentences=2)
        content = generate_markdown_content()
        reading_time = calculate_reading_time(content)
        word_count = len(content.strip())

        created = random_date(2023, 2026)
        published = random.random() < 0.85
        featured = published and random.random() < 0.15
        views = random.randint(0, 5000)
        post = Post(
            slug=slug,
            title=title,
            description=description,
            content=content,
            cover_image=f"https://picsum.photos/seed/{slug}/800/400",
            created_at=datetime.strptime(created, "%Y-%m-%d").replace(tzinfo=timezone.utc),
            published=published,
            published_at=datetime.strptime(created, "%Y-%m-%d").replace(tzinfo=timezone.utc)
            if published
            else None,
            featured=featured,
            reading_time=reading_time,
            word_count=word_count,
            views=views,
            category=random.choice(categories),
            tags=random.sample(tags, k=random.randint(1, 5)),
        )
        db.add(post)


def seed_dex_entries(db: AsyncSession, genres: list[DexGenre], count=700):
    titles = set()

    fake_en = Faker("en_US")

    for _ in range(count):
        while True:
            name = fake.last_name() if random.random() < 0.5 else fake.word()
            title = name.title()
            if title not in titles:
                titles.add(title)
                break

        category = random.choice(DEX_CATEGORIES)
        slug = generate_slug()
        status = random.choice(DEX_STATUSES)
        rating = None if status in ("dropped", "planned") else random.randint(1, 10)
        year = random.randint(1990, 2026)

        start = random_date(max(2000, year), 2026)
        finish = random_date(max(2000, year), 2026) if status == "completed" else None

        if finish and finish < start:
            start, finish = finish, start

        entry = Dex(
            slug=slug,
            title=title,
            original_title=fake_en.catch_phrase() if random.random() < 0.6 else None,
            cover_image=f"https://picsum.photos/seed/{slug}/300/400",
            category=category,
            status=status,
            rating=rating,
            start_date=start,
            finish_date=finish,
            comment=fake.paragraph(nb_sentences=2) if random.random() < 0.7 else None,
            creator=fake.name() if random.random() < 0.8 else None,
            year=year,
            summary=fake.paragraph(nb_sentences=3) if random.random() < 0.5 else None,
            genres=random.sample(genres, k=random.randint(1, 3)),
        )
        db.add(entry)


def placeholder(ext: str):
    """用与在线上传相同的存储流程生成可读取的示例文件。"""
    data = BytesIO()
    if ext == ".wav":
        with wave.open(data, "wb") as output:
            output.setnchannels(1)
            output.setsampwidth(2)
            output.setframerate(44100)
            output.writeframes(bytes(44100 * 2))
    else:
        color = random.choice(["#EE1515", "#3B4CCA", "#FFDE00", "#4CAF50"])
        with Image.new("RGB", (200, 150), color) as image:
            image.save(data, format="PNG" if ext == ".png" else "PDF")
    data.seek(0)
    return store(data, "sample" + ext, MEDIA_FORMATS[ext])


def seed_media(db: AsyncSession, tags: list[MediaTag], count=30):
    for _ in range(count):
        ext = random.choice(tuple(MEDIA_FORMATS))
        info = placeholder(ext)
        title = f"{fake.word()}_{uuid.uuid4().hex[:8]}{ext}"
        media = Media(
            slug=generate_slug(),
            title=title,
            file_path=info.file_path,
            file_hash=info.file_hash,
            original_name=title,
            file_size=info.file_size,
            mime_type=info.mime_type,
            media_type=info.media_type,
            extension=ext,
            meta_data=info.metadata,
            tags=random.sample(tags, k=random.randint(0, 3)),
        )
        db.add(media)


async def seed():
    await init_db()
    async with async_session() as db:
        for model in TABLES.values():
            if await db.scalar(select(model.id).limit(1)):
                raise SystemExit("种子脚本仅适用于空库，请指定独立的 DATABASE_URL。")
        categories = seed_terms(db, PostCategory, CATEGORIES)
        tags = seed_terms(db, PostTag, TAGS)
        genres = seed_terms(db, DexGenre, DEX_GENRES)
        media_tags = seed_terms(db, MediaTag, MEDIA_TAGS)
        seed_posts(db, categories, tags)
        seed_dex_entries(db, genres)
        seed_media(db, media_tags)
        await db.commit()
        print("\n🎉 所有种子数据导入完成！")


if __name__ == "__main__":
    asyncio.run(seed())
