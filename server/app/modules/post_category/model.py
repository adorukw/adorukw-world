from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, new_id

if TYPE_CHECKING:
    from app.modules.post.model import Post


class PostCategory(Base):
    __tablename__ = "post_categories"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_id)
    name: Mapped[str] = mapped_column(String, nullable=False)
    slug: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    description: Mapped[str | None] = mapped_column(String, nullable=True)
    icon: Mapped[str | None] = mapped_column(String, nullable=True)
    color: Mapped[str | None] = mapped_column(String, nullable=True)

    sort_order: Mapped[int] = mapped_column(default=0, server_default="0")
    visible: Mapped[bool] = mapped_column(default=True, server_default="1")
    cover_image: Mapped[str | None]

    posts: Mapped[list[Post]] = relationship(back_populates="category", lazy="raise")
