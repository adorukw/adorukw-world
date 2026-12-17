from datetime import datetime

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Table,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, new_id, utcnow
from app.modules.media.model import cover_alt_text
from app.modules.post_category.model import PostCategory
from app.modules.post_tag.model import PostTag

post_to_post_tags = Table(
    "post_to_post_tags",
    Base.metadata,
    Column("post_id", String, ForeignKey("posts.id", ondelete="CASCADE"), primary_key=True),
    Column(
        "post_tag_id",
        String,
        ForeignKey("post_tags.id", ondelete="CASCADE"),
        primary_key=True,
    ),
)


class Post(Base):
    __tablename__ = "posts"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_id)
    slug: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    title: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    cover_image: Mapped[str | None] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)
    published_at: Mapped[datetime | None] = mapped_column(DateTime)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime)
    pinned: Mapped[bool] = mapped_column(default=False, server_default="0")
    visibility: Mapped[str] = mapped_column(default="public", server_default="public")
    source_url: Mapped[str | None]
    cover_media_id: Mapped[str | None] = mapped_column(
        ForeignKey("media.id", ondelete="RESTRICT"), index=True
    )
    cover_alt = cover_alt_text(cover_media_id)
    published: Mapped[bool] = mapped_column(Boolean, default=False)
    reading_time: Mapped[int] = mapped_column(Integer, default=0)
    word_count: Mapped[int] = mapped_column(Integer, default=0)
    views: Mapped[int] = mapped_column(Integer, default=0)
    featured: Mapped[bool] = mapped_column(Boolean, default=False)

    category_id: Mapped[str] = mapped_column(
        String, ForeignKey("post_categories.id", ondelete="RESTRICT")
    )

    @classmethod
    def public(cls):
        return cls.published & (cls.visibility == "public") & cls.deleted_at.is_(None)

    category: Mapped["PostCategory"] = relationship(back_populates="posts", lazy="selectin")

    tags: Mapped[list["PostTag"]] = relationship(
        secondary=post_to_post_tags, back_populates="posts", lazy="selectin"
    )


Index("ix_posts_published", Post.published, Post.deleted_at, Post.published_at)
Index(
    "ix_post_to_post_tags_post_tag_id", post_to_post_tags.c.post_tag_id, post_to_post_tags.c.post_id
)
Index("ix_posts_category_id", Post.category_id)
