---
name: db-change
description: Use when changing the database schema, Alembic migrations, SQLAlchemy models, views, triggers, indexes, seeds, or EXPLAIN ANALYZE plans in this project.
---

# Изменения БД

Применяй этот скилл при любом изменении схемы PostgreSQL в проекте
«Ромбоикосододекаэдр».

## Чек-лист

1. Проверь `docs/ERD.md`, `docs/schema.dbml`, `docs/db/dictionary.md`.
2. Обнови SQLAlchemy-модели в `backend/app/db/models/`.
3. Создай Alembic-миграцию; не редактируй уже применённые миграции.
4. Проверь:
   - `FOREIGN KEY` и `ON DELETE` (`RESTRICT` для заказов, `CASCADE` для корзины);
   - `CHECK` (цена >= 0, остаток >= 0, рейтинг 1..5);
   - `UNIQUE` (email, slug, sku, вариант, отзыв);
   - индексы под фильтры.
5. Если нужен VIEW или триггер — добавь его в миграцию на PL/pgSQL.
6. Обнови сиды `backend/scripts/seed.py`.
7. Для новых фильтров добавь запрос в `backend/scripts/explain_queries.sql`
   и замер в `docs/db/performance.md`.
8. Прогони `alembic upgrade head` на чистой БД и `pytest`.

## Правила

- Схема — в 3НФ; контролируемые денормализации документируй.
- Деньги — `NUMERIC`, не float.
- Время — `TIMESTAMPTZ`.
- Никаких `SELECT *` в продакшн-коде без причины.
- Миграции должны быть обратимыми, если это возможно.

## Выход

- Миграция.
- Обновлённые модели.
- Обновлённые ERD/DBML/словарь.
- Тесты и результаты `EXPLAIN ANALYZE`.
