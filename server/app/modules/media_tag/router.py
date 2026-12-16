from app.common.taxonomy import term_router
from app.modules import MediaTag

router = term_router("/media-tags", MediaTag)
