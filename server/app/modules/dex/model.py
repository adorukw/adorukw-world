from datetime import datetime
from typing import get_args

from sqlalchemy import Column, DateTime, Float, ForeignKey, Index, Integer, String, Table, Text
from sqlalchemy import Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, new_id, utcnow
from app.modules.dex_genre.model import DexGenre

from .enums import Category, Status

DexCategoryEnum = SAEnum(*get_args(Category), name="dex_category_enum")
DexStatusEnum = SAEnum(*get_args(Status), name="dex_status_enum")

dex_to_dex_genres = Table(
    "dex_to_dex_genres",
    Base.metadata,
    Column("dex_id", String, ForeignKey("dex.id"), primary_key=True),
    Column("dex_genre_id", String, ForeignKey("dex_genres.id"), primary_key=True),
)


class Dex(Base):
    __tablename__ = "dex"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_id)
    slug: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    title: Mapped[str] = mapped_column(String, nullable=False)
    original_title: Mapped[str | None] = mapped_column(String, nullable=True)
    cover_image: Mapped[str] = mapped_column(String, nullable=False)
    category: Mapped[str] = mapped_column(DexCategoryEnum, nullable=False)
    status: Mapped[str] = mapped_column(DexStatusEnum, nullable=False)
    rating: Mapped[float] = mapped_column(Float, default=0.0)
    created_at: Mapped[datetime | None] = mapped_column(DateTime, default=utcnow)
    start_date: Mapped[str | None] = mapped_column(String, nullable=True)
    finish_date: Mapped[str | None] = mapped_column(String, nullable=True)
    comment: Mapped[str | None] = mapped_column(Text, nullable=True)
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    creator: Mapped[str | None] = mapped_column(String, nullable=True)
    year: Mapped[int | None] = mapped_column(Integer, nullable=True)

    genres: Mapped[list[DexGenre]] = relationship(
        "DexGenre", secondary=dex_to_dex_genres, back_populates="dexs", lazy="selectin"
    )


Index("ix_dex_title", Dex.title)
Index(
    "ix_dex_to_dex_genres_dex_genre_id",
    dex_to_dex_genres.c.dex_genre_id,
    dex_to_dex_genres.c.dex_id,
)
