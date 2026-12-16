from app.common.taxonomy import CountedTerm, TermCreate, TermUpdate


class CategoryFields:
    description: str | None = None
    icon: str | None = None


class PostCategoryCreate(CategoryFields, TermCreate):
    pass


class PostCategoryUpdate(CategoryFields, TermUpdate):
    pass


class PostCategoryResponse(CategoryFields, CountedTerm):
    pass
