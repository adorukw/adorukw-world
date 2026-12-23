import re
from datetime import datetime
from typing import Literal

from pydantic import Field, field_validator

from app.shared.contracts import Output, Pagination

Kind = Literal["post", "dex", "media"]


class SearchQuery(Pagination):
    q: str = Field(
        min_length=1, max_length=200, description="多个词用空格或逗号分隔，每个词都须命中"
    )
    type: Kind | None = None

    @field_validator("q")
    @classmethod
    def normalize(cls, text):
        words = list(dict.fromkeys(w for w in re.split(r"[\s,，]+", text) if w))
        if not 1 <= len(words) <= 12:
            raise ValueError("请输入 1 至 12 个关键词")
        return " ".join(words)


class SearchResultItem(Output):
    id: str
    type: Kind
    title: str
    slug: str
    description: str | None
    cover_image: str | None
    created_at: datetime | None
    matched_fields: list[str]
    entity_data: dict
