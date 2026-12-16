from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, new_id

if TYPE_CHECKING:
    from app.modules.dex.model import Dex


class DexGenre(Base):
    __tablename__ = "dex_genres"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_id)
    name: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    slug: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    color: Mapped[str | None] = mapped_column(String, nullable=True)

    dexs: Mapped[list[Dex]] = relationship(
        "Dex", secondary="dex_to_dex_genres", back_populates="genres"
    )
