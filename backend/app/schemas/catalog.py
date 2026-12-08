from decimal import Decimal

from pydantic import BaseModel, ConfigDict

from app.db.enums import UniverseKind


class UniverseRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    slug: str
    kind: UniverseKind


class CategoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    slug: str


class MaterialRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class SizeRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    scale: str | None
    height_mm: int | None


class VariantRead(BaseModel):
    id: int
    sku: str
    size_name: str
    material_name: str
    is_primed: bool
    price: Decimal
    stock_qty: int
    weight_g: int | None
    is_active: bool


class ProductListItem(BaseModel):
    id: int
    slug: str
    title: str
    universe: UniverseRead
    category: CategoryRead
    min_price: Decimal | None
    total_stock: int
    rating_avg: Decimal
    review_count: int
    is_customizable: bool
    primary_image: str | None


class ProductDetail(ProductListItem):
    description: str | None
    sculptor: str | None
    variants: list[VariantRead]
    tags: list[str]


class PaginatedProducts(BaseModel):
    items: list[ProductListItem]
    total: int
    page: int
    page_size: int


class FilterOptions(BaseModel):
    universes: list[UniverseRead]
    categories: list[CategoryRead]
    materials: list[MaterialRead]
    sizes: list[SizeRead]
