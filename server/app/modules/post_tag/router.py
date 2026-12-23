from app.modules.taxonomy import CountedTerm, term_router
from app.modules import PostTag, post_to_post_tags

router = term_router(
    "/post-tags", PostTag, output=CountedTerm, count_column=post_to_post_tags.c.post_tag_id
)
