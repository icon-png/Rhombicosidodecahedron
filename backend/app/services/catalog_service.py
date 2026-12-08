from __future__ import annotations

from decimal import Decimal
from typing import Literal

from sqlalchemy import Select, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.enums import ProductStatus
from app.db.models.catalog import (
    Category,
    Material,
    Product,
    ProductImage,
    ProductRating,
    ProductTag,
    ProductVariant,
    Size,
    Tag,
    Universe,
)
from app.schemas.catalog import (
    CategoryRead,
    FilterOptions,
    MaterialRead,
    PaginatedProducts,
    ProductDetail,
    ProductListItem,
    SizeRead,
    UniverseRead,
    VariantRead,
)

SortOption = Literal["new", "price_asc", "price_desc", "rating"]


def _min_price_subquery():
    return (
        select(func.min(ProductVariant.price))
        .where(
            ProductVariant.product_id == Product.id,
            ProductVariant.is_active.is_(True),
        )
        .correlate(Product)
        .scalar_subquery()
    )


def _total_stock_subquery():
    return (
        select(func.coalesce(func.sum(ProductVariant.stock_qty), 0))
        .where(
            ProductVariant.product_id == Product.id,
            ProductVariant.is_active.is_(True),
        )
        .correlate(Product)
        .scalar_subquery()
    )


def _rating_subquery():
    return (
        select(ProductRating.rating_avg)
        .where(ProductRating.product_id == Product.id)
        .correlate(Product)
        .scalar_subquery()
    )


def _review_count_subquery():
    return (
        select(ProductRating.review_count)
        .where(ProductRating.product_id == Product.id)
        .correlate(Product)
        .scalar_subquery()
    )


def _primary_image_subquery():
    return (
        select(ProductImage.storage_key)
        .where(ProductImage.product_id == Product.id)
        .order_by(ProductImage.is_primary.desc(), ProductImage.sort_order.asc())
        .limit(1)
        .correlate(Product)
        .scalar_subquery()
    )


def _variant_exists(
    material: str | None,
    size: str | None,
    is_primed: bool | None,
):
    stmt = select(ProductVariant.id).where(
        ProductVariant.product_id == Product.id,
        ProductVariant.is_active.is_(True),
    )
    if material is not None:
        stmt = stmt.join(Material, Material.id == ProductVariant.material_id).where(
            Material.name == material
        )
    if size is not None:
        stmt = stmt.join(Size, Size.id == ProductVariant.size_id).where(Size.name == size)
    if is_primed is not None:
        stmt = stmt.where(ProductVariant.is_primed.is_(is_primed))
    return stmt.exists()


def _base_query() -> Select:
    return (
        select(
            Product,
            Universe,
            Category,
            _min_price_subquery().label("min_price"),
            _total_stock_subquery().label("total_stock"),
            func.coalesce(_rating_subquery(), 0).label("rating_avg"),
            func.coalesce(_review_count_subquery(), 0).label("review_count"),
            _primary_image_subquery().label("primary_image"),
        )
        .join(Universe, Universe.id == Product.universe_id)
        .join(Category, Category.id == Product.category_id)
    )


def _to_list_item(row) -> ProductListItem:
    product, universe, category, min_price, total_stock, rating_avg, review_count, image = row
    return ProductListItem(
        id=product.id,
        slug=product.slug,
        title=product.title,
        universe=UniverseRead.model_validate(universe),
        category=CategoryRead.model_validate(category),
        min_price=min_price,
        total_stock=int(total_stock or 0),
        rating_avg=Decimal(str(rating_avg or 0)),
        review_count=int(review_count or 0),
        is_customizable=product.is_customizable,
        primary_image=image,
    )


async def list_products(
    db: AsyncSession,
    *,
    q: str | None = None,
    universe: str | None = None,
    category: str | None = None,
    material: str | None = None,
    size: str | None = None,
    is_primed: bool | None = None,
    min_price: Decimal | None = None,
    max_price: Decimal | None = None,
    in_stock: bool = False,
    sort: SortOption = "new",
    page: int = 1,
    page_size: int = 12,
    product_ids: list[int] | None = None,
) -> tuple[list[ProductListItem], int]:
    min_price_sq = _min_price_subquery()
    total_stock_sq = _total_stock_subquery()
    conditions = [Product.status == ProductStatus.ACTIVE, min_price_sq.is_not(None)]

    if q:
        pattern = f"%{q.strip()}%"
        conditions.append(or_(Product.title.ilike(pattern), Product.description.ilike(pattern)))
    if universe:
        conditions.append(Universe.slug == universe)
    if category:
        conditions.append(Category.slug == category)
    if material or size or is_primed is not None:
        conditions.append(_variant_exists(material, size, is_primed))
    if min_price is not None:
        conditions.append(min_price_sq >= min_price)
    if max_price is not None:
        conditions.append(min_price_sq <= max_price)
    if in_stock:
        conditions.append(total_stock_sq > 0)
    if product_ids is not None:
        if not product_ids:
            return [], 0
        conditions.append(Product.id.in_(product_ids))

    order_by = {
        "new": Product.created_at.desc(),
        "price_asc": min_price_sq.asc(),
        "price_desc": min_price_sq.desc(),
        "rating": func.coalesce(_rating_subquery(), 0).desc(),
    }[sort]

    stmt = (
        _base_query()
        .where(*conditions)
        .order_by(order_by, Product.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    rows = (await db.execute(stmt)).all()

    total_stmt = (
        select(func.count())
        .select_from(Product)
        .join(Universe, Universe.id == Product.universe_id)
        .join(Category, Category.id == Product.category_id)
        .where(*conditions)
    )
    total = int((await db.scalar(total_stmt)) or 0)
    return [_to_list_item(row) for row in rows], total


async def get_product_detail(db: AsyncSession, slug: str) -> ProductDetail | None:
    stmt = _base_query().where(
        Product.slug == slug,
        Product.status == ProductStatus.ACTIVE,
        _min_price_subquery().is_not(None),
    )
    row = (await db.execute(stmt)).first()
    if row is None:
        return None

    product = row[0]
    base = _to_list_item(row)

    variant_stmt = (
        select(ProductVariant, Size, Material)
        .join(Size, Size.id == ProductVariant.size_id)
        .join(Material, Material.id == ProductVariant.material_id)
        .where(
            ProductVariant.product_id == product.id,
            ProductVariant.is_active.is_(True),
        )
        .order_by(Size.sort_order.asc(), Size.name.asc(), Material.name.asc())
    )
    variant_rows = (await db.execute(variant_stmt)).all()
    variants = [
        VariantRead(
            id=variant.id,
            sku=variant.sku,
            size_name=variant_size.name,
            material_name=variant_material.name,
            is_primed=variant.is_primed,
            price=variant.price,
            stock_qty=variant.stock_qty,
            weight_g=variant.weight_g,
            is_active=variant.is_active,
        )
        for variant, variant_size, variant_material in variant_rows
    ]

    tag_rows = await db.scalars(
        select(Tag.name)
        .join(ProductTag, ProductTag.tag_id == Tag.id)
        .where(ProductTag.product_id == product.id)
        .order_by(Tag.name.asc())
    )

    return ProductDetail(
        **base.model_dump(),
        description=product.description,
        sculptor=product.sculptor,
        variants=variants,
        tags=list(tag_rows),
    )


async def get_filter_options(db: AsyncSession) -> FilterOptions:
    universes = await db.scalars(
        select(Universe).where(Universe.is_active.is_(True)).order_by(Universe.name.asc())
    )
    categories = await db.scalars(
        select(Category).order_by(Category.sort_order.asc(), Category.name.asc())
    )
    materials = await db.scalars(
        select(Material).where(Material.is_active.is_(True)).order_by(Material.name.asc())
    )
    sizes = await db.scalars(select(Size).order_by(Size.sort_order.asc(), Size.name.asc()))
    return FilterOptions(
        universes=[UniverseRead.model_validate(item) for item in universes],
        categories=[CategoryRead.model_validate(item) for item in categories],
        materials=[MaterialRead.model_validate(item) for item in materials],
        sizes=[SizeRead.model_validate(item) for item in sizes],
    )


def build_paginated(
    items: list[ProductListItem], total: int, page: int, page_size: int
) -> PaginatedProducts:
    return PaginatedProducts(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
    )
