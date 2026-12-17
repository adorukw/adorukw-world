from app.modules.dex.schema import DexCard
from app.modules.media.schema import MediaResponse
from app.modules.post.schema import PostArchiveResponse

from .crud import SOURCES, search_page
from .schema import SearchQuery, SearchResultItem


def present(kind, item, words):
    cover = getattr(item, "cover_image", None)
    if kind == "post":
        description = item.description or item.content[:200]
        dto = PostArchiveResponse
    elif kind == "dex":
        description = item.summary or item.comment
        dto = DexCard
    else:
        description = item.description or item.alt_text
        cover = item.file_path if item.media_type == "image" else None
        dto = MediaResponse
    return SearchResultItem(
        id=item.id,
        type=kind,
        title=item.title,
        slug=item.slug,
        description=description,
        cover_image=cover,
        created_at=getattr(item, SOURCES[kind].timestamp.key),
        matched_fields=SOURCES[kind].matched_fields(item, words),
        entity_data=dto.model_validate(item).model_dump(mode="json", by_alias=True),
    )


async def search(db, query: SearchQuery, *, include_media: bool):
    rows, total = await search_page(db, query, include_media=include_media)
    return dict(
        items=[present(kind, item, query.q.split()) for kind, item in rows],
        total=total,
        skip=query.skip,
        limit=query.limit,
    )
