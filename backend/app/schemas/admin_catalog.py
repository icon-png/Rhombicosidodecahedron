from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field

from app.db.enums import ProductStatus
from app.schemas.catalog import CategoryRead, UniverseRead, VariantRead


class AdminProductCreate(BaseModel):
    universe_id: int
    category_id: int
    slug: str = Field(min_length=2, max_length=160)
    title: str = Field(min_length=2, max_length=200)
    description: str | None = None
    sculptor: str | None = Field(default=None, max_length=120)
    status: ProductStatus = ProductStatus.DRAFT
    is_customizable: bool = False


class AdminProductUpdate(BaseModel):
    universe_id: int | None = None
    category_id: int | None = None
    slug: str | None = Field(default=None, min_length=2, max_length=160)
    title: str | None = Field(default=None, min_length=2, max_length=200)
    description: str | None = None
    sculptor: str | None = Field(default=None, max_length=120)
    status: ProductStatus | None = None
    is_customizable: bool | None = None


class AdminVariantCreate(BaseModel):
    size_id: int
    material_id: int
    sku: str = Field(min_length=2, max_length=64)
    is_primed: bool = False
    price: Decimal = Field(ge=0)
    stock_qty: int = Field(ge=0)
    weight_g: int | None = Field(default=None, gt=0)


class AdminVariantUpdate(BaseModel):
    size_id: int | None = None
    material_id: int | None = None
    sku: str | None = Field(default=None, min_length=2, max_length=64)
    is_primed: bool | None = None
    price: Decimal | None = Field(default=None, ge=0)
    stock_qty: int | None = Field(default=None, ge=0)
    weight_g: int | None = Field(default=None, gt=0)
    is_active: bool | None = None


class AdminProductListItem(BaseModel):
    id: int
    slug: str
    title: str
    status: ProductStatus
    is_customizable: bool
    universe: UniverseRead
    category: CategoryRead
    min_price: Decimal | None
    total_stock: int
    variant_count: int
    created_at: datetime


class AdminProductsResponse(BaseModel):
    items: list[AdminProductListItem]
    total: int


class AdminProductDetail(BaseModel):
    id: int
    slug: str
    title: str
    description: str | None
    sculptor: str | None
    status: ProductStatus
    is_customizable: bool
    universe: UniverseRead
    category: CategoryRead
    variants: list[VariantRead]
    tags: list[str]


class AdminVariantResponse(BaseModel):
    product: AdminProductDetail
