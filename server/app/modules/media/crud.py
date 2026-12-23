from sqlalchemy import select

from app.shared.repository import page
from app.modules import Media, MediaTag

from .schema import MediaQuery

SORTS = {"title": Media.title, "fileSize": Media.file_size, "uploadedAt": Media.uploaded_at}


async def get_media(db, query: MediaQuery):
    stmt = select(Media).where(
        Media.deleted_at.is_not(None) if query.trash else Media.deleted_at.is_(None)
    )
    if query.q:
        stmt = stmt.where(
            Media.title.icontains(query.q, autoescape=True)
            | Media.slug.icontains(query.q, autoescape=True)
            | Media.original_name.icontains(query.q, autoescape=True)
        )
    if query.media_type:
        stmt = stmt.where(Media.media_type == query.media_type)
    if query.tag_slug:
        stmt = stmt.join(Media.tags).where(MediaTag.slug == query.tag_slug)
    return await page(db, stmt, query, SORTS[query.sort], Media.id)
