from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.db.models.user import User
from app.db.session import get_db
from app.schemas.cart import CartItemAdd, CartItemUpdate, CartRead
from app.services import cart_service

router = APIRouter(prefix="/cart", tags=["cart"])


@router.get("", response_model=CartRead)
async def get_cart(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> CartRead:
    return await cart_service.get_cart(db, user.id)


@router.post("/items", response_model=CartRead)
async def add_item(
    payload: CartItemAdd,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> CartRead:
    return await cart_service.add_item(db, user.id, payload.variant_id, payload.quantity)


@router.patch("/items/{item_id}", response_model=CartRead)
async def update_item(
    item_id: int,
    payload: CartItemUpdate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> CartRead:
    return await cart_service.update_item(db, user.id, item_id, payload.quantity)


@router.delete("/items/{item_id}", response_model=CartRead)
async def remove_item(
    item_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> CartRead:
    return await cart_service.remove_item(db, user.id, item_id)


@router.delete("", response_model=CartRead)
async def clear_cart(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> CartRead:
    return await cart_service.clear_cart(db, user.id)
