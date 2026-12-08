from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.catalog import (
    FilterOptions,
    PaginatedProducts,
    ProductDetail,
)
from app.services.catalog_service import (
    SortOption,
    build_paginated,
    get_filter_options,
    get_product_detail,
    list_products,
)

router = APIRouter(prefix="/catalog", tags=["catalog"])


@router.get("/filters", response_model=FilterOptions)
async def filters(db: AsyncSession = Depends(get_db)) -> FilterOptions:
    return await get_filter_options(db)


@router.get("/products", response_model=PaginatedProducts)
async def products(
    db: AsyncSession = Depends(get_db),
    q: Annotated[str | None, Query(max_length=120)] = None,
    universe: str | None = None,
    category: str | None = None,
    material: str | None = None,
    size: str | None = None,
    is_primed: bool | None = None,
    min_price: Decimal | None = None,
    max_price: Decimal | None = None,
    in_stock: bool = False,
    sort: SortOption = "new",
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=48)] = 12,
) -> PaginatedProducts:
    items, total = await list_products(
        db,
        q=q,
        universe=universe,
        category=category,
        material=material,
        size=size,
        is_primed=is_primed,
        min_price=min_price,
        max_price=max_price,
        in_stock=in_stock,
        sort=sort,
        page=page,
        page_size=page_size,
    )
    return build_paginated(items, total, page, page_size)


@router.get("/products/{slug}", response_model=ProductDetail)
async def product_detail(slug: str, db: AsyncSession = Depends(get_db)) -> ProductDetail:
    product = await get_product_detail(db, slug)
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )
    return product
