from fastapi import HTTPException, status
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.enums import ProductStatus
from app.db.models.cart import Favorite
from app.db.models.catalog import Product
from app.schemas.catalog import ProductListItem
from app.services.catalog_service import list_products


async def list_favorites(db: AsyncSession, user_id: int) -> list[ProductListItem]:
    product_ids = list(
        await db.scalars(
            select(Favorite.product_id)
            .where(Favorite.user_id == user_id)
            .order_by(Favorite.created_at.desc())
        )
    )
    if not product_ids:
        return []
    items, _ = await list_products(
        db,
        page=1,
        page_size=100,
        product_ids=product_ids,
    )
    return items


async def add_favorite(db: AsyncSession, user_id: int, product_id: int) -> None:
    product = await db.get(Product, product_id)
    if product is None or product.status != ProductStatus.ACTIVE:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )

    existing = await db.get(Favorite, {"user_id": user_id, "product_id": product_id})
    if existing is None:
        db.add(Favorite(user_id=user_id, product_id=product_id))
        await db.commit()


async def remove_favorite(db: AsyncSession, user_id: int, product_id: int) -> None:
    await db.execute(
        delete(Favorite).where(
            Favorite.user_id == user_id,
            Favorite.product_id == product_id,
        )
    )
    await db.commit()
