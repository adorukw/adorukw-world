"""注册 ORM 映射，供 Alembic、API 和离线工具共用。"""

from app.modules.dex.model import Dex, dex_to_dex_genres
from app.modules.dex_genre.model import DexGenre
from app.modules.library.model import DexLog, PostRevision, SiteSettings, post_to_dex
from app.modules.media.model import Media, media_to_media_tags
from app.modules.media_tag.model import MediaTag
from app.modules.post.model import Post, post_to_post_tags
from app.modules.post_category.model import PostCategory
from app.modules.post_tag.model import PostTag

__all__ = [
    "PostRevision",
    "DexLog",
    "SiteSettings",
    "post_to_dex",
    "Post",
    "PostTag",
    "PostCategory",
    "post_to_post_tags",
    "Dex",
    "DexGenre",
    "dex_to_dex_genres",
    "Media",
    "media_to_media_tags",
    "MediaTag",
]
