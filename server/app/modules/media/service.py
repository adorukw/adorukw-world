from pathlib import Path

from app.common.repository import references, save
from app.modules import Media, MediaTag

from .schema import MediaCreate, MediaUpdate


async def write(db, data: MediaCreate | MediaUpdate, media: Media | None = None):
    values = data.model_dump(exclude_unset=media is not None)
    if "file_path" in values:
        values["extension"] = Path(values["file_path"]).suffix.lower()
    if "tag_ids" in values:
        values["tags"] = await references(db, MediaTag, values.pop("tag_ids"))
    return await save(db, media or Media(), values)
