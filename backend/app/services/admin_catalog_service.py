from __future__ import annotations

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.enums import ProductStatus
from app.db.models.catalog import (
    Category,
    Material,
    Product,
    ProductTag,
    ProductVariant,
    Size,
    Tag,
    Universe,
)
from app.schemas.admin_catalog import (
    AdminProductCreate,
    AdminProductDetail,
    AdminProductListItem,
    AdminProductsResponse,
    AdminProductUpdate,
    AdminVariantCreate,
    AdminVariantUpdate,
)
from app.schemas.catalog import CategoryRead, UniverseRead, VariantRead


def _min_price_subquery():
    return (
        select(func.min(ProductVariant.price))
        .where(ProductVariant.product_id == Product.id)
        .correlate(Product)
        .scalar_subquery()
    )


def _total_stock_subquery():
    return (
        select(func.coalesce(func.sum(ProductVariant.stock_qty), 0))
        .where(ProductVariant.product_id == Product.id)
        .correlate(Product)
        .scalar_subquery()
    )


def _variant_count_subquery():
    return (
        select(func.count(ProductVariant.id))
        .where(ProductVariant.product_id == Product.id)
        .correlate(Product)
        .scalar_subquery()
    )


def _base_query():
    return (
        select(
            Product,
            Universe,
            Category,
            _min_price_subquery().label("min_price"),
            _total_stock_subquery().label("total_stock"),
            _variant_count_subquery().label("variant_count"),
        )
        .join(Universe, Universe.id == Product.universe_id)
        .join(Category, Category.id == Product.category_id)
    )


def _to_list_item(row) -> AdminProductListItem:
    product, universe, category, min_price, total_stock, variant_count = row
    return AdminProductListItem(
        id=product.id,
        slug=product.slug,
        title=product.title,
        status=product.status,
        is_customizable=product.is_customizable,
        universe=UniverseRead.model_validate(universe),
        category=CategoryRead.model_validate(category),
        min_price=min_price,
        total_stock=int(total_stock or 0),
        variant_count=int(variant_count or 0),
        created_at=product.created_at,
    )


async def _get_universe(db: AsyncSession, universe_id: int) -> Universe:
    universe = await db.get(Universe, universe_id)
    if universe is None:
        raise HTTPException(status_code=404, detail="Universe not found")
    return universe


async def _get_category(db: AsyncSession, category_id: int) -> Category:
    category = await db.get(Category, category_id)
    if category is None:
        raise HTTPException(status_code=404, detail="Category not found")
    return category


async def _ensure_unique_slug(db: AsyncSession, slug: str, product_id: int | None = None) -> None:
    stmt = select(Product.id).where(Product.slug == slug)
    if product_id is not None:
        stmt = stmt.where(Product.id != product_id)
    if await db.scalar(stmt) is not None:
        raise HTTPException(status_code=409, detail="Product slug is already used")


async def _ensure_unique_sku(db: AsyncSession, sku: str, variant_id: int | None = None) -> None:
    stmt = select(ProductVariant.id).where(ProductVariant.sku == sku)
    if variant_id is not None:
        stmt = stmt.where(ProductVariant.id != variant_id)
    if await db.scalar(stmt) is not None:
        raise HTTPException(status_code=409, detail="Variant SKU is already used")


async def _ensure_unique_combination(
    db: AsyncSession,
    product_id: int,
    size_id: int,
    material_id: int,
    is_primed: bool,
    variant_id: int | None = None,
) -> None:
    stmt = select(ProductVariant.id).where(
        ProductVariant.product_id == product_id,
        ProductVariant.size_id == size_id,
        ProductVariant.material_id == material_id,
        ProductVariant.is_primed.is_(is_primed),
    )
    if variant_id is not None:
        stmt = stmt.where(ProductVariant.id != variant_id)
    if await db.scalar(stmt) is not None:
        raise HTTPException(status_code=409, detail="Variant combination is already used")


async def list_admin_products(db: AsyncSession) -> AdminProductsResponse:
    stmt = _base_query().order_by(Product.created_at.desc(), Product.id.desc())
    rows = (await db.execute(stmt)).all()
    total = int((await db.scalar(select(func.count()).select_from(Product))) or 0)
    return AdminProductsResponse(
        items=[_to_list_item(row) for row in rows],
        total=total,
    )


async def get_admin_product(db: AsyncSession, product_id: int) -> AdminProductDetail:
    stmt = _base_query().where(Product.id == product_id)
    row = (await db.execute(stmt)).first()
    if row is None:
        raise HTTPException(status_code=404, detail="Product not found")
    product, universe, category, *_ = row

    variant_rows = (
        await db.execute(
            select(ProductVariant, Size, Material)
            .join(Size, Size.id == ProductVariant.size_id)
            .join(Material, Material.id == ProductVariant.material_id)
            .where(ProductVariant.product_id == product.id)
            .order_by(Size.sort_order.asc(), Size.name.asc(), Material.name.asc())
        )
    ).all()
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

    return AdminProductDetail(
        id=product.id,
        slug=product.slug,
        title=product.title,
        description=product.description,
        sculptor=product.sculptor,
        status=product.status,
        is_customizable=product.is_customizable,
        universe=UniverseRead.model_validate(universe),
        category=CategoryRead.model_validate(category),
        variants=variants,
        tags=list(tag_rows),
    )


async def create_product(db: AsyncSession, payload: AdminProductCreate) -> AdminProductDetail:
    await _get_universe(db, payload.universe_id)
    await _get_category(db, payload.category_id)
    await _ensure_unique_slug(db, payload.slug)

    product = Product(
        universe_id=payload.universe_id,
        category_id=payload.category_id,
        slug=payload.slug,
        title=payload.title,
        description=payload.description,
        sculptor=payload.sculptor,
        status=payload.status,
        is_customizable=payload.is_customizable,
    )
    db.add(product)
    await db.commit()
    await db.refresh(product)
    return await get_admin_product(db, product.id)


async def update_product(
    db: AsyncSession, product_id: int, payload: AdminProductUpdate
) -> AdminProductDetail:
    product = await db.get(Product, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")

    data = payload.model_dump(exclude_unset=True)
    if "slug" in data and data["slug"] != product.slug:
        await _ensure_unique_slug(db, data["slug"], product_id)
    if "universe_id" in data:
        await _get_universe(db, data["universe_id"])
    if "category_id" in data:
        await _get_category(db, data["category_id"])

    for field, value in data.items():
        setattr(product, field, value)
    await db.commit()
    await db.refresh(product)
    return await get_admin_product(db, product.id)


async def archive_product(db: AsyncSession, product_id: int) -> None:
    product = await db.get(Product, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    product.status = ProductStatus.ARCHIVED
    await db.commit()


async def create_variant(
    db: AsyncSession, product_id: int, payload: AdminVariantCreate
) -> AdminProductDetail:
    product = await db.get(Product, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    if await db.get(Size, payload.size_id) is None:
        raise HTTPException(status_code=404, detail="Size not found")
    if await db.get(Material, payload.material_id) is None:
        raise HTTPException(status_code=404, detail="Material not found")
    await _ensure_unique_sku(db, payload.sku)
    await _ensure_unique_combination(
        db,
        product_id,
        payload.size_id,
        payload.material_id,
        payload.is_primed,
    )

    db.add(
        ProductVariant(
            product_id=product_id,
            size_id=payload.size_id,
            material_id=payload.material_id,
            sku=payload.sku,
            is_primed=payload.is_primed,
            price=payload.price,
            stock_qty=payload.stock_qty,
            weight_g=payload.weight_g,
        )
    )
    await db.commit()
    return await get_admin_product(db, product_id)


async def update_variant(
    db: AsyncSession, variant_id: int, payload: AdminVariantUpdate
) -> AdminProductDetail:
    variant = await db.get(ProductVariant, variant_id)
    if variant is None:
        raise HTTPException(status_code=404, detail="Variant not found")

    data = payload.model_dump(exclude_unset=True)
    if "sku" in data and data["sku"] != variant.sku:
        await _ensure_unique_sku(db, data["sku"], variant_id)
    size_id = data.get("size_id", variant.size_id)
    material_id = data.get("material_id", variant.material_id)
    is_primed = data.get("is_primed", variant.is_primed)
    if "size_id" in data and await db.get(Size, size_id) is None:
        raise HTTPException(status_code=404, detail="Size not found")
    if "material_id" in data and await db.get(Material, material_id) is None:
        raise HTTPException(status_code=404, detail="Material not found")
    if any(key in data for key in ("size_id", "material_id", "is_primed")):
        await _ensure_unique_combination(
            db,
            variant.product_id,
            size_id,
            material_id,
            is_primed,
            variant_id,
        )

    for field, value in data.items():
        setattr(variant, field, value)
    await db.commit()
    return await get_admin_product(db, variant.product_id)


async def archive_variant(db: AsyncSession, variant_id: int) -> None:
    variant = await db.get(ProductVariant, variant_id)
    if variant is None:
        raise HTTPException(status_code=404, detail="Variant not found")
    variant.is_active = False
    await db.commit()
