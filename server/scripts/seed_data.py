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
from app.modules.backup.data import TABLES
from app.modules.dex.enums import Category, Status
from app.modules.media.storage import store
from app.modules.post.service import calculate_reading_time
from scripts.seed_terms import add_defaults

fake = Faker("zh_CN")

DEX_CATEGORIES = get_args(Category)
DEX_STATUSES = get_args(Status)
MEDIA_FORMATS = {".pdf": "application/pdf", ".wav": "audio/wav", ".png": "image/png"}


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
        categories, tags, genres, media_tags = await add_defaults(db)
        seed_posts(db, categories, tags)
        seed_dex_entries(db, genres)
        seed_media(db, media_tags)
        await db.commit()
        print("\n🎉 所有种子数据导入完成！")


if __name__ == "__main__":
    asyncio.run(seed())
