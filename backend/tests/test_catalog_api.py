from decimal import Decimal
from uuid import uuid4

import pytest_asyncio
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.enums import ProductStatus, UniverseKind
from app.db.models.catalog import (
    Category,
    Material,
    Product,
    ProductVariant,
    Size,
    Universe,
)

PASSWORD = "Customer12345!"


@pytest_asyncio.fixture
async def catalog_data(db_session: AsyncSession) -> dict:
    suffix = uuid4().hex[:8]
    universe = Universe(
        name=f"Test Universe {suffix}",
        slug=f"test-universe-{suffix}",
        kind=UniverseKind.GAME,
    )
    category = Category(
        name=f"Test Category {suffix}",
        slug=f"test-category-{suffix}",
    )
    material = Material(name=f"Resin {suffix}")
    size = Size(name=f"1/8 {suffix}", scale="1:8", height_mm=220)
    db_session.add_all([universe, category, material, size])
    await db_session.flush()

    product = Product(
        universe_id=universe.id,
        category_id=category.id,
        slug=f"test-figure-{suffix}",
        title=f"Test Figure {suffix}",
        description="A test collectible figure",
        sculptor="Test Sculptor",
        status=ProductStatus.ACTIVE,
        is_customizable=True,
    )
    db_session.add(product)
    await db_session.flush()

    variant = ProductVariant(
        product_id=product.id,
        size_id=size.id,
        material_id=material.id,
        sku=f"SKU-{suffix}-1",
        is_primed=True,
        price=Decimal("1000.00"),
        stock_qty=5,
    )
    empty_variant = ProductVariant(
        product_id=product.id,
        size_id=size.id,
        material_id=material.id,
        sku=f"SKU-{suffix}-2",
        is_primed=False,
        price=Decimal("1500.00"),
        stock_qty=0,
    )
    db_session.add_all([variant, empty_variant])
    await db_session.commit()

    return {
        "universe": universe,
        "category": category,
        "material": material,
        "size": size,
        "product": product,
        "variant": variant,
        "empty_variant": empty_variant,
    }


async def _login(client: AsyncClient, email: str) -> str:
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": PASSWORD},
    )
    assert response.status_code == 200, response.text
    return response.json()["access_token"]


async def _register_and_login(client: AsyncClient) -> str:
    email = f"catalog-{uuid4().hex[:8]}@example.com"
    response = await client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": PASSWORD,
            "full_name": "Catalog Tester",
        },
    )
    assert response.status_code == 201, response.text
    return await _login(client, email)


async def test_catalog_list_and_filters(client: AsyncClient, catalog_data: dict) -> None:
    product = catalog_data["product"]
    universe = catalog_data["universe"]

    response = await client.get("/api/v1/catalog/products", params={"q": product.title})
    assert response.status_code == 200, response.text
    payload = response.json()
    assert payload["total"] == 1
    item = payload["items"][0]
    assert item["slug"] == product.slug
    assert Decimal(item["min_price"]) == Decimal("1000.00")
    assert item["total_stock"] == 5
    assert item["universe"]["slug"] == universe.slug

    response = await client.get(
        "/api/v1/catalog/products",
        params={"universe": universe.slug, "in_stock": "true"},
    )
    assert response.status_code == 200, response.text
    assert response.json()["total"] == 1

    response = await client.get(
        "/api/v1/catalog/products",
        params={"min_price": "2000"},
    )
    assert response.status_code == 200, response.text
    assert response.json()["total"] == 0


async def test_catalog_detail(client: AsyncClient, catalog_data: dict) -> None:
    product = catalog_data["product"]
    response = await client.get(f"/api/v1/catalog/products/{product.slug}")
    assert response.status_code == 200, response.text
    payload = response.json()
    assert payload["slug"] == product.slug
    assert payload["sculptor"] == "Test Sculptor"
    assert len(payload["variants"]) == 2
    assert payload["tags"] == []


async def test_catalog_filters_endpoint(client: AsyncClient, catalog_data: dict) -> None:
    response = await client.get("/api/v1/catalog/filters")
    assert response.status_code == 200, response.text
    payload = response.json()
    assert any(
        universe["slug"] == catalog_data["universe"].slug for universe in payload["universes"]
    )
    assert any(
        category["slug"] == catalog_data["category"].slug for category in payload["categories"]
    )


async def test_cart_lifecycle(client: AsyncClient, catalog_data: dict) -> None:
    token = await _register_and_login(client)
    headers = {"Authorization": f"Bearer {token}"}
    variant = catalog_data["variant"]

    response = await client.post(
        "/api/v1/cart/items",
        headers=headers,
        json={"variant_id": variant.id, "quantity": 2},
    )
    assert response.status_code == 200, response.text
    cart = response.json()
    assert cart["total_items"] == 2
    assert Decimal(cart["total_amount"]) == Decimal("2000.00")
    item_id = cart["items"][0]["id"]

    response = await client.patch(
        f"/api/v1/cart/items/{item_id}",
        headers=headers,
        json={"quantity": 1},
    )
    assert response.status_code == 200, response.text
    assert Decimal(response.json()["total_amount"]) == Decimal("1000.00")

    response = await client.delete(f"/api/v1/cart/items/{item_id}", headers=headers)
    assert response.status_code == 200, response.text
    assert response.json()["items"] == []

    response = await client.post(
        "/api/v1/cart/items",
        headers=headers,
        json={"variant_id": variant.id, "quantity": 99},
    )
    assert response.status_code == 409


async def test_favorites_lifecycle(client: AsyncClient, catalog_data: dict) -> None:
    token = await _register_and_login(client)
    headers = {"Authorization": f"Bearer {token}"}
    product = catalog_data["product"]

    response = await client.post(f"/api/v1/favorites/{product.id}", headers=headers)
    assert response.status_code == 204, response.text

    response = await client.get("/api/v1/favorites", headers=headers)
    assert response.status_code == 200, response.text
    assert [item["slug"] for item in response.json()] == [product.slug]

    response = await client.delete(f"/api/v1/favorites/{product.id}", headers=headers)
    assert response.status_code == 204, response.text

    response = await client.get("/api/v1/favorites", headers=headers)
    assert response.status_code == 200, response.text
    assert response.json() == []
