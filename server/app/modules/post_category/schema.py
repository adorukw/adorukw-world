from app.modules.taxonomy import CountedTerm, TermCreate, TermUpdate


class CategoryFields:
    cover_image: str | None = None
    description: str | None = None
    icon: str | None = None


class PostCategoryCreate(CategoryFields, TermCreate):
    visible: bool = True
    sort_order: int = 0


class PostCategoryUpdate(CategoryFields, TermUpdate):
    required_values = TermUpdate.required_values | {"visible", "sort_order"}
    visible: bool | None = None
    sort_order: int | None = None


class PostCategoryResponse(CategoryFields, CountedTerm):
    visible: bool
    sort_order: int
