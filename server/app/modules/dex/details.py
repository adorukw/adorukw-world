from datetime import date
from typing import Annotated

from pydantic import Field, StrictInt, TypeAdapter

from app.shared.contracts import Label

Positive = Annotated[StrictInt, Field(gt=0, le=1_000_000)]
Show = {"seasons": Positive, "episodes": Positive, "studio": Label}
FIELDS = {
    "game": {
        "hours": Annotated[float, Field(strict=True, ge=0, le=1_000_000)],
        "clears": Annotated[StrictInt, Field(ge=0)],
        "achievements": Annotated[float, Field(strict=True, ge=0, le=100)],
    },
    "anime": Show,
    "tv": Show,
    "movie": {"director": Label, "minutes": Positive, "releaseDate": date},
    "book": {"publisher": Label, "isbn": Label, "pages": Positive},
    "music": {"album": Label, "tracks": Positive, "releaseDate": date},
    "other": {},
}
adapters = {
    key: {name: TypeAdapter(kind) for name, kind in spec.items()} for key, spec in FIELDS.items()
}


def validate_details(category, details):
    if not isinstance(details, dict) or category not in adapters:
        raise ValueError("图鉴补充资料或分类无效")
    fields = adapters[category]
    if details.keys() - fields.keys():
        raise ValueError("补充资料与图鉴分类不匹配")
    result = {}
    for key, value in details.items():
        if key == "releaseDate" and not isinstance(value, str):
            raise ValueError("发行日期格式错误")
        result[key] = fields[key].dump_python(fields[key].validate_python(value), mode="json")
    return result
