"""跨内容关联、历史记录与网站级配置。"""

from datetime import datetime

from sqlalchemy import JSON, Column, ForeignKey, Index, String, Table, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, new_id, utcnow

post_to_dex = Table(
    "post_to_dex",
    Base.metadata,
    Column("post_id", String, ForeignKey("posts.id", ondelete="CASCADE"), primary_key=True),
    Column("dex_id", String, ForeignKey("dex.id", ondelete="CASCADE"), primary_key=True),
)
Index("ix_post_to_dex_reverse", post_to_dex.c.dex_id, post_to_dex.c.post_id)


class PostRevision(Base):
    __tablename__ = "post_revisions"
    id: Mapped[str] = mapped_column(primary_key=True, default=new_id)
    post_id: Mapped[str] = mapped_column(ForeignKey("posts.id", ondelete="CASCADE"), index=True)
    title: Mapped[str]
    content: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(default=utcnow)


class DexLog(Base):
    __tablename__ = "dex_logs"
    id: Mapped[str] = mapped_column(primary_key=True, default=new_id)
    dex_id: Mapped[str] = mapped_column(ForeignKey("dex.id", ondelete="CASCADE"), index=True)
    log_date: Mapped[str]
    progress: Mapped[int | None]
    content: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(default=utcnow)


class SiteSettings(Base):
    __tablename__ = "site_settings"
    id: Mapped[str] = mapped_column(primary_key=True, default="site")
    config: Mapped[dict] = mapped_column(JSON)
