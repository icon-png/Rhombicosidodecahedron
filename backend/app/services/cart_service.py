from __future__ import annotations

from decimal import Decimal

from fastapi import HTTPException, status
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.cart import Cart, CartItem
from app.db.models.catalog import Material, Product, ProductImage, ProductVariant, Size
from app.schemas.cart import CartItemRead, CartRead


def _image_subquery():
    return (
        select(ProductImage.storage_key)
        .where(ProductImage.product_id == Product.id)
        .order_by(ProductImage.is_primary.desc(), ProductImage.sort_order.asc())
        .limit(1)
        .correlate(Product)
        .scalar_subquery()
    )


async def _get_or_create_cart(db: AsyncSession, user_id: int) -> Cart:
    cart = await db.scalar(select(Cart).where(Cart.user_id == user_id))
    if cart is None:
        cart = Cart(user_id=user_id)
        db.add(cart)
        await db.flush()
    return cart


async def get_cart(db: AsyncSession, user_id: int) -> CartRead:
    cart = await db.scalar(select(Cart).where(Cart.user_id == user_id))
    if cart is None:
        return CartRead(
            id=None,
            items=[],
            total_amount=Decimal("0.00"),
            total_items=0,
        )

    stmt = (
        select(
            CartItem,
            ProductVariant,
            Product,
            Size,
            Material,
            _image_subquery().label("image"),
        )
        .join(ProductVariant, ProductVariant.id == CartItem.variant_id)
        .join(Product, Product.id == ProductVariant.product_id)
        .join(Size, Size.id == ProductVariant.size_id)
        .join(Material, Material.id == ProductVariant.material_id)
        .where(CartItem.cart_id == cart.id)
        .order_by(CartItem.added_at.asc(), CartItem.id.asc())
    )
    rows = (await db.execute(stmt)).all()

    items: list[CartItemRead] = []
    total_amount = Decimal("0.00")
    total_items = 0
    for item, variant, product, variant_size, variant_material, image in rows:
        line_total = variant.price * item.quantity
        label = f"{variant_size.name}, {variant_material.name}"
        if variant.is_primed:
            label = f"{label}, грунт"
        items.append(
            CartItemRead(
                id=item.id,
                variant_id=variant.id,
                product_id=product.id,
                product_slug=product.slug,
                product_title=product.title,
                variant_label=label,
                image=image,
                unit_price=variant.price,
                quantity=item.quantity,
                line_total=line_total,
                stock_qty=variant.stock_qty,
            )
        )
        total_amount += line_total
        total_items += item.quantity

    return CartRead(
        id=cart.id,
        items=items,
        total_amount=total_amount,
        total_items=total_items,
    )


async def add_item(db: AsyncSession, user_id: int, variant_id: int, quantity: int) -> CartRead:
    variant = await db.get(ProductVariant, variant_id)
    if variant is None or not variant.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Variant not found",
        )
    if quantity > variant.stock_qty:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Not enough stock",
        )

    cart = await _get_or_create_cart(db, user_id)
    item = await db.scalar(
        select(CartItem).where(
            CartItem.cart_id == cart.id,
            CartItem.variant_id == variant_id,
        )
    )
    if item is None:
        db.add(CartItem(cart_id=cart.id, variant_id=variant_id, quantity=quantity))
    else:
        new_quantity = item.quantity + quantity
        if new_quantity > variant.stock_qty:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Not enough stock",
            )
        item.quantity = new_quantity

    await db.commit()
    return await get_cart(db, user_id)


async def update_item(db: AsyncSession, user_id: int, item_id: int, quantity: int) -> CartRead:
    item = await db.scalar(
        select(CartItem)
        .join(Cart, Cart.id == CartItem.cart_id)
        .where(CartItem.id == item_id, Cart.user_id == user_id)
    )
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cart item not found",
        )

    variant = await db.get(ProductVariant, item.variant_id)
    if variant is None or quantity > variant.stock_qty:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Not enough stock",
        )

    item.quantity = quantity
    await db.commit()
    return await get_cart(db, user_id)


async def remove_item(db: AsyncSession, user_id: int, item_id: int) -> CartRead:
    item = await db.scalar(
        select(CartItem)
        .join(Cart, Cart.id == CartItem.cart_id)
        .where(CartItem.id == item_id, Cart.user_id == user_id)
    )
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cart item not found",
        )

    await db.delete(item)
    await db.commit()
    return await get_cart(db, user_id)


async def clear_cart(db: AsyncSession, user_id: int) -> CartRead:
    cart = await db.scalar(select(Cart).where(Cart.user_id == user_id))
    if cart is not None:
        await db.execute(delete(CartItem).where(CartItem.cart_id == cart.id))
        await db.commit()
    return await get_cart(db, user_id)
