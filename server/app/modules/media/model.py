from datetime import datetime
from typing import get_args

from sqlalchemy import JSON, Column, DateTime, ForeignKey, Index, Integer, String, Table, select
from sqlalchemy import Enum as SAEnum
from sqlalchemy.orm import Mapped, column_property, mapped_column, relationship

from app.core.database import Base, new_id, utcnow
from app.modules.media_tag.model import MediaTag

from .enums import MediaType

MediaTypeEnum = SAEnum(*get_args(MediaType), name="media_type_enum")


# ---------- 多对多关联表 ----------
media_to_media_tags = Table(
    "media_to_media_tags",
    Base.metadata,
    Column("media_id", String, ForeignKey("media.id", ondelete="CASCADE"), primary_key=True),
    Column(
        "media_tag_id",
        String,
        ForeignKey("media_tags.id", ondelete="CASCADE"),
        primary_key=True,
    ),
)


class Media(Base):
    __tablename__ = "media"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_id)
    slug: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    title: Mapped[str] = mapped_column(String, nullable=False)

    # 文件信息
    file_path: Mapped[str] = mapped_column(String, nullable=False)
    file_size: Mapped[int] = mapped_column(Integer, nullable=False)
    media_type: Mapped[str] = mapped_column(MediaTypeEnum, nullable=False)
    mime_type: Mapped[str] = mapped_column(String, nullable=False)
    extension: Mapped[str] = mapped_column(String, nullable=False)  # e.g. .jpg, .mp3, .pdf, .avi

    # 扩展元数据（按类型自由扩展）
    meta_data: Mapped[dict] = mapped_column(JSON, default=dict)

    # 时间
    original_name: Mapped[str | None]
    file_hash: Mapped[str | None] = mapped_column(String(64), index=True)
    description: Mapped[str | None]
    alt_text: Mapped[str | None]
    updated_at: Mapped[datetime | None] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime)
    uploaded_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)

    # 关联标签
    tags: Mapped[list["MediaTag"]] = relationship(
        "MediaTag",
        secondary=media_to_media_tags,
        back_populates="medias",
        lazy="selectin",
    )


Index("ix_media_uploaded_at", Media.uploaded_at)
Index(
    "ix_media_to_media_tags_media_tag_id",
    media_to_media_tags.c.media_tag_id,
    media_to_media_tags.c.media_id,
)


def cover_alt_text(cover_id):
    """只读封面替代文字，避免为每条摘要加载完整媒体和标签。"""
    return column_property(select(Media.alt_text).where(Media.id == cover_id).scalar_subquery())
