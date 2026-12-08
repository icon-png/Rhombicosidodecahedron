from decimal import Decimal

from pydantic import BaseModel, Field


class CartItemAdd(BaseModel):
    variant_id: int
    quantity: int = Field(ge=1, le=99)


class CartItemUpdate(BaseModel):
    quantity: int = Field(ge=1, le=99)


class CartItemRead(BaseModel):
    id: int
    variant_id: int
    product_id: int
    product_slug: str
    product_title: str
    variant_label: str
    image: str | None
    unit_price: Decimal
    quantity: int
    line_total: Decimal
    stock_qty: int


class CartRead(BaseModel):
    id: int | None
    items: list[CartItemRead]
    total_amount: Decimal
    total_items: int
