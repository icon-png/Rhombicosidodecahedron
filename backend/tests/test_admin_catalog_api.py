from uuid import uuid4

import pytest_asyncio
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password
from app.db.enums import UniverseKind, UserRole
from app.db.models.catalog import Category, Material, Size, Universe
from app.db.models.user import User

PASSWORD = "Admin12345!"


@pytest_asyncio.fixture
async def admin_setup(db_session: AsyncSession) -> dict:
    suffix = uuid4().hex[:8]
    universe = Universe(
        name=f"Admin Universe {suffix}",
        slug=f"admin-universe-{suffix}",
        kind=UniverseKind.GAME,
    )
    category = Category(
        name=f"Admin Category {suffix}",
        slug=f"admin-category-{suffix}",
    )
    material = Material(name=f"Admin Resin {suffix}")
    size = Size(name=f"Admin 1/8 {suffix}", scale="1:8", height_mm=220)
    admin = User(
        email=f"admin-catalog-{suffix}@example.com",
        password_hash=hash_password(PASSWORD),
        full_name="Admin Tester",
        role=UserRole.ADMIN,
    )
    db_session.add_all([universe, category, material, size, admin])
    await db_session.commit()
    return {
        "universe": universe,
        "category": category,
        "material": material,
        "size": size,
        "admin_email": admin.email,
    }


async def _login(client: AsyncClient, email: str) -> str:
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": PASSWORD},
    )
    assert response.status_code == 200, response.text
    return response.json()["access_token"]


async def test_customer_cannot_access_admin_catalog(client: AsyncClient) -> None:
    email = f"not-admin-{uuid4().hex[:8]}@example.com"
    response = await client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": PASSWORD,
            "full_name": "Not Admin",
        },
    )
    assert response.status_code == 201, response.text
    token = await _login(client, email)
    response = await client.get(
        "/api/v1/admin/catalog/products",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 403


async def test_admin_catalog_crud(client: AsyncClient, admin_setup: dict) -> None:
    suffix = uuid4().hex[:8]
    token = await _login(client, admin_setup["admin_email"])
    headers = {"Authorization": f"Bearer {token}"}

    response = await client.post(
        "/api/v1/admin/catalog/products",
        headers=headers,
        json={
            "universe_id": admin_setup["universe"].id,
            "category_id": admin_setup["category"].id,
            "slug": f"admin-product-{suffix}",
            "title": f"Admin Product {suffix}",
            "description": "Created from admin test",
            "sculptor": "Test",
            "status": "draft",
            "is_customizable": True,
        },
    )
    assert response.status_code == 201, response.text
    product = response.json()
    product_id = product["id"]
    assert product["status"] == "draft"
    assert product["variants"] == []

    response = await client.post(
        f"/api/v1/admin/catalog/products/{product_id}/variants",
        headers=headers,
        json={
            "size_id": admin_setup["size"].id,
            "material_id": admin_setup["material"].id,
            "sku": f"ADMIN-SKU-{suffix}",
            "is_primed": True,
            "price": "1234.00",
            "stock_qty": 3,
            "weight_g": 500,
        },
    )
    assert response.status_code == 201, response.text
    product = response.json()
    assert len(product["variants"]) == 1
    variant_id = product["variants"][0]["id"]

    response = await client.patch(
        f"/api/v1/admin/catalog/products/{product_id}",
        headers=headers,
        json={"title": f"Renamed {suffix}", "status": "active"},
    )
    assert response.status_code == 200, response.text
    assert response.json()["title"] == f"Renamed {suffix}"
    assert response.json()["status"] == "active"

    response = await client.patch(
        f"/api/v1/admin/catalog/variants/{variant_id}",
        headers=headers,
        json={"price": "1500.00", "stock_qty": 7},
    )
    assert response.status_code == 200, response.text
    variant = response.json()["variants"][0]
    assert variant["price"] == "1500.00"
    assert variant["stock_qty"] == 7

    response = await client.delete(
        f"/api/v1/admin/catalog/variants/{variant_id}",
        headers=headers,
    )
    assert response.status_code == 204, response.text

    response = await client.get(
        f"/api/v1/admin/catalog/products/{product_id}",
        headers=headers,
    )
    assert response.status_code == 200, response.text
    assert response.json()["variants"][0]["is_active"] is False

    response = await client.delete(
        f"/api/v1/admin/catalog/products/{product_id}",
        headers=headers,
    )
    assert response.status_code == 204, response.text

    response = await client.get(
        f"/api/v1/admin/catalog/products/{product_id}",
        headers=headers,
    )
    assert response.status_code == 200, response.text
    assert response.json()["status"] == "archived"
