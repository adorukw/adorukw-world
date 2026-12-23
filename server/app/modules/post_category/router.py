from app.modules.taxonomy import term_router
from app.modules import Post, PostCategory

from .schema import PostCategoryCreate, PostCategoryResponse, PostCategoryUpdate

router = term_router(
    "/post-categories",
    PostCategory,
    create=PostCategoryCreate,
    update=PostCategoryUpdate,
    output=PostCategoryResponse,
    count_column=Post.category_id,
    protect_links=True,
)
