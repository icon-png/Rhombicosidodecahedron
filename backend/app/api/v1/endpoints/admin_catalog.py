from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_roles
from app.db.enums import UserRole
from app.db.session import get_db
from app.schemas.admin_catalog import (
    AdminProductCreate,
    AdminProductDetail,
    AdminProductsResponse,
    AdminProductUpdate,
    AdminVariantCreate,
    AdminVariantUpdate,
)
from app.services import admin_catalog_service

router = APIRouter(
    prefix="/admin/catalog",
    tags=["admin-catalog"],
    dependencies=[Depends(require_roles(UserRole.MANAGER, UserRole.ADMIN))],
)


@router.get("/products", response_model=AdminProductsResponse)
async def list_products(db: AsyncSession = Depends(get_db)) -> AdminProductsResponse:
    return await admin_catalog_service.list_admin_products(db)


@router.post(
    "/products",
    response_model=AdminProductDetail,
    status_code=status.HTTP_201_CREATED,
)
async def create_product(
    payload: AdminProductCreate,
    db: AsyncSession = Depends(get_db),
) -> AdminProductDetail:
    return await admin_catalog_service.create_product(db, payload)


@router.get("/products/{product_id}", response_model=AdminProductDetail)
async def get_product(
    product_id: int,
    db: AsyncSession = Depends(get_db),
) -> AdminProductDetail:
    return await admin_catalog_service.get_admin_product(db, product_id)


@router.patch("/products/{product_id}", response_model=AdminProductDetail)
async def update_product(
    product_id: int,
    payload: AdminProductUpdate,
    db: AsyncSession = Depends(get_db),
) -> AdminProductDetail:
    return await admin_catalog_service.update_product(db, product_id, payload)


@router.delete("/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def archive_product(
    product_id: int,
    db: AsyncSession = Depends(get_db),
) -> Response:
    await admin_catalog_service.archive_product(db, product_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/products/{product_id}/variants",
    response_model=AdminProductDetail,
    status_code=status.HTTP_201_CREATED,
)
async def create_variant(
    product_id: int,
    payload: AdminVariantCreate,
    db: AsyncSession = Depends(get_db),
) -> AdminProductDetail:
    return await admin_catalog_service.create_variant(db, product_id, payload)


@router.patch("/variants/{variant_id}", response_model=AdminProductDetail)
async def update_variant(
    variant_id: int,
    payload: AdminVariantUpdate,
    db: AsyncSession = Depends(get_db),
) -> AdminProductDetail:
    return await admin_catalog_service.update_variant(db, variant_id, payload)


@router.delete("/variants/{variant_id}", status_code=status.HTTP_204_NO_CONTENT)
async def archive_variant(
    variant_id: int,
    db: AsyncSession = Depends(get_db),
) -> Response:
    await admin_catalog_service.archive_variant(db, variant_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
