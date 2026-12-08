"""Seed demo data.

Run from the backend directory after ``alembic upgrade head``:

    python -m scripts.seed
"""

from __future__ import annotations

import asyncio
import os
from decimal import Decimal
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password
from app.db.enums import ProductStatus, UniverseKind, UserRole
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
from app.db.models.user import User
from app.db.session import SessionLocal

DEMO_USERS = [
    {
        "email": "admin@example.com",
        "password": os.getenv("SEED_ADMIN_PASSWORD", "Admin12345!"),
        "full_name": "Администратор",
        "role": UserRole.ADMIN,
    },
    {
        "email": "manager@example.com",
        "password": os.getenv("SEED_MANAGER_PASSWORD", "Manager12345!"),
        "full_name": "Менеджер",
        "role": UserRole.MANAGER,
    },
    {
        "email": "customer@example.com",
        "password": os.getenv("SEED_CUSTOMER_PASSWORD", "Customer12345!"),
        "full_name": "Тестовый покупатель",
        "role": UserRole.CUSTOMER,
    },
]

UNIVERSES = [
    ("Warcraft", "warcraft", UniverseKind.GAME, "Вселенная Warcraft"),
    ("Наруто", "naruto", UniverseKind.ANIME, "Мир Наруто"),
    ("Звёздные войны", "star-wars", UniverseKind.MOVIE, "Далёкая-далёкая галактика"),
    ("Оригинальные", "original", UniverseKind.OTHER, "Авторские модели"),
]

CATEGORIES = [
    ("Статуэтка", "statuette", "Классическая фигурка"),
    ("Бюст", "bust", "Бюст на подставке"),
    ("Диорама", "diorama", "Сценка с окружением"),
    ("Аксессуар", "accessory", "Небольшой предмет"),
]

MATERIALS = ["Смола", "PLA", "PETG"]
SIZES = [
    ("1/12", "1:12", 150),
    ("1/8", "1:8", 220),
    ("1/6", "1:6", 300),
    ("1/4", "1:4", 450),
]

PRODUCTS = [
    {
        "slug": "arthas-lich-king",
        "title": "Артас — Король-лич",
        "universe": "warcraft",
        "category": "statuette",
        "sculptor": "Frost Studio",
        "description": "Коллекционная статуэтка Артаса на Ледяном троне.",
        "tags": ["fantasy", "game", "limited"],
        "variants": [
            ("1/8", "Смола", True, "12900.00", 5, 650),
            ("1/6", "Смола", True, "16900.00", 3, 950),
        ],
    },
    {
        "slug": "naruto-uzumaki",
        "title": "Наруто Узумаки",
        "universe": "naruto",
        "category": "statuette",
        "sculptor": "Hidden Leaf Works",
        "description": "Динамичная статуэтка Наруто в технике Расенган.",
        "tags": ["anime", "action"],
        "variants": [
            ("1/8", "Смола", False, "9900.00", 7, 500),
            ("1/6", "PLA", False, "11900.00", 4, 800),
        ],
    },
    {
        "slug": "darth-vader",
        "title": "Дарт Вейдер",
        "universe": "star-wars",
        "category": "bust",
        "sculptor": "Imperial Atelier",
        "description": "Бюст Дарта Вейдера с подсветкой.",
        "tags": ["movie", "sci-fi", "limited"],
        "variants": [
            ("1/6", "Смола", True, "14900.00", 6, 900),
            ("1/4", "Смола", True, "19900.00", 2, 1400),
        ],
    },
    {
        "slug": "cyber-samurai",
        "title": "Кибер-самурай",
        "universe": "original",
        "category": "diorama",
        "sculptor": "Neon Forge",
        "description": "Авторская диорама в стиле киберпанк.",
        "tags": ["cyberpunk", "original", "limited"],
        "variants": [
            ("1/8", "Смола", True, "13900.00", 3, 750),
            ("1/6", "Смола", False, "11900.00", 4, 900),
        ],
    },
]


async def get_or_create(
    db: AsyncSession,
    model: type[Any],
    defaults: dict[str, Any] | None = None,
    **lookup: Any,
) -> Any:
    result = await db.execute(select(model).filter_by(**lookup))
    instance = result.scalar_one_or_none()
    if instance is not None:
        return instance
    instance = model(**lookup, **(defaults or {}))
    db.add(instance)
    await db.flush()
    return instance


async def seed_users(db: AsyncSession) -> None:
    for spec in DEMO_USERS:
        existing = await db.execute(select(User).where(User.email == spec["email"]))
        if existing.scalar_one_or_none() is not None:
            continue
        db.add(
            User(
                email=spec["email"],
                password_hash=hash_password(spec["password"]),
                full_name=spec["full_name"],
                role=spec["role"],
            )
        )
    await db.flush()


async def seed_catalog(db: AsyncSession) -> None:
    existing_products = await db.execute(select(Product.id).limit(1))
    if existing_products.scalar_one_or_none() is not None:
        print("Catalog already seeded, skipping products")
        return

    universes: dict[str, Universe] = {}
    for name, slug, kind, description in UNIVERSES:
        universes[slug] = await get_or_create(
            db,
            Universe,
            defaults={"name": name, "kind": kind, "description": description},
            slug=slug,
        )

    categories: dict[str, Category] = {}
    for name, slug, description in CATEGORIES:
        categories[slug] = await get_or_create(
            db,
            Category,
            defaults={"name": name, "description": description},
            slug=slug,
        )

    materials: dict[str, Material] = {}
    for name in MATERIALS:
        materials[name] = await get_or_create(
            db,
            Material,
            name=name,
        )

    sizes: dict[str, Size] = {}
    for name, scale, height_mm in SIZES:
        sizes[name] = await get_or_create(
            db,
            Size,
            defaults={"scale": scale, "height_mm": height_mm},
            name=name,
        )

    tags: dict[str, Tag] = {}
    for tag_slug in {tag for product in PRODUCTS for tag in product["tags"]}:
        tags[tag_slug] = await get_or_create(
            db,
            Tag,
            defaults={"name": tag_slug.replace("-", " ").title()},
            slug=tag_slug,
        )

    for spec in PRODUCTS:
        product = await get_or_create(
            db,
            Product,
            defaults={
                "title": spec["title"],
                "description": spec["description"],
                "sculptor": spec["sculptor"],
                "status": ProductStatus.ACTIVE,
                "is_customizable": True,
                "universe_id": universes[spec["universe"]].id,
                "category_id": categories[spec["category"]].id,
            },
            slug=spec["slug"],
        )

        for tag_slug in spec["tags"]:
            await get_or_create(
                db,
                ProductTag,
                product_id=product.id,
                tag_id=tags[tag_slug].id,
            )

        for size_name, material_name, is_primed, price, stock, weight in spec["variants"]:
            size_slug = size_name.replace("/", "-")
            sku = f"{spec['slug']}-{size_slug}-{material_name.lower()}-{int(is_primed)}"
            await get_or_create(
                db,
                ProductVariant,
                defaults={
                    "price": Decimal(price),
                    "stock_qty": stock,
                    "weight_g": weight,
                    "is_primed": is_primed,
                    "is_active": True,
                },
                sku=sku,
                product_id=product.id,
                size_id=sizes[size_name].id,
                material_id=materials[material_name].id,
            )


async def main() -> None:
    async with SessionLocal() as session:
        await seed_users(session)
        await seed_catalog(session)
        await session.commit()
    print("Seed completed: admin@example.com / manager@example.com / customer@example.com")


if __name__ == "__main__":
    asyncio.run(main())
