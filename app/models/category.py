from pydantic import BaseModel, Field


class SubcategoryCreate(BaseModel):
    name: str


class SubcategoryResponse(BaseModel):
    id: str
    name: str


class CategoryCreate(BaseModel):
    name: str


class CategoryUpdate(BaseModel):
    name: str


class CategoryResponse(BaseModel):
    id: str
    name: str
    subcategories: list[SubcategoryResponse] = []
    created_at: str | None = None
