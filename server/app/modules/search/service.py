from app.modules.dex.schema import DexCard
from app.modules.media.schema import MediaResponse
from app.modules.post.schema import PostArchiveResponse

from .crud import SOURCES, search_page
from .schema import SearchQuery, SearchResultItem


def excerpt(text, words):
    if not text:
        return ""
    lower = text.lower()
    positions = [lower.find(word.lower()) for word in words]
    center = min((index for index in positions if index >= 0), default=0)
    start = max(0, center - 90)
    return (
        ("…" if start else "")
        + text[start : start + 420]
        + ("…" if len(text) > start + 420 else "")
    )


def present(kind, item, words):
    cover = getattr(item, "cover_image", None)
    if kind == "post":
        description = excerpt("\n".join(filter(None, [item.description, item.content])), words)
        dto = PostArchiveResponse
    elif kind == "dex":
        description = excerpt("\n".join(filter(None, [item.summary, item.comment])), words)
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
