"""HTTP 输入、分页与返回契约，独立于 SQLAlchemy 实体。"""

from datetime import datetime, timezone
from typing import Annotated, ClassVar, Generic, Literal, TypeVar

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    field_validator,
    model_validator,
)
from pydantic.alias_generators import to_camel

T = TypeVar("T")
Label = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=255)]
WebLink = Annotated[
    str,
    StringConstraints(strip_whitespace=True, max_length=2048, pattern=r"^https?://[^/\s]+[^\s]*$"),
]
Slug = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=255, pattern=r"^[^/?#\s]+$"),
]
Color = Annotated[str, StringConstraints(pattern=r"^#(?:[\da-fA-F]{3}|[\da-fA-F]{6})$")]
Identifiers = Annotated[list[Label], Field(max_length=200)]
MAX_LIMIT = 100
RELATED_LIMIT = 3


class Input(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, extra="forbid")

    @model_validator(mode="after")
    def reject_null_required_fields(self):
        # 更新时允许省略非空字段，但不允许显式清空数据库中的必填列。
        for key in self.model_fields_set & self.required_values:
            if getattr(self, key) is None:
                raise ValueError(f"{to_camel(key)} 不能为空")
        return self

    required_values: ClassVar[set[str]] = set()


class Output(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, from_attributes=True)

    @field_validator("*", mode="after")
    @classmethod
    def utc_timestamps(cls, value):
        # SQLite 读取时间时会丢失 UTC 标识，创建后和重新查询后应返回相同时间。
        if isinstance(value, datetime) and value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value


class Pagination(BaseModel):
    skip: int = Field(0, ge=0)
    limit: int = Field(20, ge=1, le=MAX_LIMIT)


class SortedPage(Pagination):
    q: str | None = Field(None, max_length=160)
    trash: bool = False
    order: Literal["asc", "desc"] = "desc"


class Page(BaseModel, Generic[T]):
    items: list[T]
    total: int
    skip: int
    limit: int


class Success(BaseModel, Generic[T]):
    data: T


class Issue(BaseModel):
    field: str
    message: str


class ErrorDetail(BaseModel):
    code: str
    message: str
    details: list[Issue] = Field(default_factory=list)


class Failure(BaseModel):
    error: ErrorDetail
