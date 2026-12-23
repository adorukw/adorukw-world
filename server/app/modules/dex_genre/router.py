from app.modules.taxonomy import term_router
from app.modules import DexGenre

router = term_router("/dex-genres", DexGenre)
