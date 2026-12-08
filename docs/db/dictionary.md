# Словарь таблиц БД

Версия: 0.1 (Этап 1, черновик)
СУБД: PostgreSQL 16

Полная колоночная версия будет уточнена на Этапе 2 вместе с SQLAlchemy-моделями и Alembic.
Здесь зафиксированы назначение таблиц, ключи и правила целостности.

## Сводная таблица

| Таблица | Назначение | PK | Основные FK | Ключевые ограничения |
|---|---|---|---|---|
| `users` | Пользователи и роли | `id` | — | `email` UNIQUE; `role ∈ user_role` |
| `user_addresses` | Адреса покупателей | `id` | `user_id → users` | `ON DELETE CASCADE` |
| `universes` | Вселенные: игры, аниме, кино | `id` | — | `name`, `slug` UNIQUE |
| `categories` | Типы изделий | `id` | — | `name`, `slug` UNIQUE |
| `products` | Карточки товаров | `id` | `universe_id`, `category_id` | `slug` UNIQUE; `status ∈ product_status` |
| `product_images` | Изображения товара | `id` | `product_id → products` | `ON DELETE CASCADE` |
| `tags` | Теги для поиска | `id` | — | `name`, `slug` UNIQUE |
| `product_tags` | M:N товар–тег | (`product_id`, `tag_id`) | оба → родители | составной PK, `CASCADE` |
| `materials` | Справочник материалов | `id` | — | `name` UNIQUE |
| `sizes` | Справочник размеров | `id` | — | `name` UNIQUE |
| `product_variants` | Исполнения фигурки | `id` | `product_id`, `size_id`, `material_id` | `sku` UNIQUE; `price >= 0`; `stock_qty >= 0`; `UNIQUE(product_id,size_id,material_id,is_primed)` |
| `product_ratings` | Рейтинг-кэш товара | `product_id` | `product_id → products` | `rating_avg ∈ [0,5]`; `review_count >= 0`; обновляется триггером |
| `carts` | Активная корзина | `id` | `user_id → users` | `user_id` UNIQUE; `CASCADE` |
| `cart_items` | Позиции корзины | `id` | `cart_id`, `variant_id` | `quantity > 0`; `UNIQUE(cart_id,variant_id)`; `CASCADE` |
| `favorites` | Избранные товары | (`user_id`, `product_id`) | оба → родители | составной PK; `CASCADE` |
| `orders` | Заказы | `id` | `user_id`, `custom_order_id` | `status ∈ order_status`; `total_amount >= 0`; `custom_order_id` UNIQUE; `user_id` RESTRICT |
| `order_items` | Позиции заказа | `id` | `order_id`, `variant_id` | `quantity > 0`; `unit_price >= 0`; снимки названия/цены; `variant_id` RESTRICT |
| `order_status_history` | Аудит статусов | `id` | `order_id`, `changed_by` | пишет триггер; `order_id CASCADE`, `changed_by SET NULL` |
| `payments` | Платежи (mock) | `id` | `order_id → orders` | `amount >= 0`; `status ∈ payment_status`; `CASCADE` |
| `reviews` | Отзывы | `id` | `product_id`, `user_id`, `order_item_id` | `rating 1..5`; `order_item_id` UNIQUE; `UNIQUE(product_id,user_id)` |
| `custom_orders` | Кастомные заявки | `id` | `user_id`, `manager_id` | `status ∈ custom_order_status`; `quoted_price >= 0` |
| `custom_order_files` | Файлы заявок | `id` | `custom_order_id` | `size_bytes > 0`; `storage_key` UNIQUE; `CASCADE` |

## Детали по таблицам

### `users`

- `id BIGSERIAL` — PK.
- `email CITEXT` — UNIQUE, NOT NULL, хранится в нижнем регистре.
- `password_hash TEXT` — Argon2id.
- `full_name VARCHAR(120)` — NOT NULL.
- `phone VARCHAR(32)` — nullable.
- `role user_role` — `customer | manager | admin`, default `customer`.
- `is_active BOOLEAN` — soft-блокировка.
- `created_at`, `updated_at TIMESTAMPTZ`.

### `user_addresses`

- `id`, `user_id`.
- `recipient`, `phone`, `country`, `city`, `street`, `building`, `apartment`, `postal_code`.
- `is_default BOOLEAN`.
- При удалении пользователя адреса удаляются каскадно.

### `universes`

- `name`, `slug` — UNIQUE.
- `kind universe_kind` — `game`, `anime`, `movie`, `other`.
- `description`, `logo_url`, `is_active`.

### `categories`

- `name`, `slug` — UNIQUE.
- `description`, `sort_order`.

### `products`

- `universe_id`, `category_id` — NOT NULL, RESTRICT.
- `slug` — UNIQUE.
- `title`, `description`, `sculptor`.
- `status product_status` — `draft`, `active`, `archived`.
- `is_customizable` — можно ли заказать кастомную версию.
- Цены и остатков нет: только в `product_variants`.
- Индексы: `(universe_id, status)`, `(category_id, status)`, GIN `pg_trgm` по `title` и `description`.

### `product_images`

- `product_id`, `storage_key`, `alt_text`, `sort_order`, `is_primary`.
- Удаляются каскадно вместе с товаром.

### `tags` и `product_tags`

- `tags`: `name`, `slug` UNIQUE.
- `product_tags`: составной PK `(product_id, tag_id)`, оба FK с `CASCADE`.
- Индекс по `tag_id` для фильтра «товары по тегу».

### `materials`

- `name` UNIQUE, `description`, `is_active`.
- На Этапе 2 можно добавить `density_g_cm3` и `price_per_cm3` для калькулятора,
  но в MVP цена кастомной печати выставляется менеджером.

### `sizes`

- `name` UNIQUE, `scale`, `height_mm`, `sort_order`.

### `product_variants`

- `product_id`, `size_id`, `material_id` — NOT NULL.
- `sku` — UNIQUE.
- `is_primed BOOLEAN`.
- `price NUMERIC(12,2)` — CHECK `>= 0`.
- `stock_qty INT` — CHECK `>= 0`.
- `weight_g INT`.
- `is_active BOOLEAN`.
- `UNIQUE(product_id, size_id, material_id, is_primed)`.
- Индексы: `(product_id, is_active)`, `price`, partial по `stock_qty`.

### `product_ratings`

- `product_id` — PK и FK на `products`, `CASCADE`.
- `rating_avg NUMERIC(3,2)` — CHECK `BETWEEN 0 AND 5`.
- `review_count INT` — CHECK `>= 0`.
- Источник истины — `reviews`; таблица обновляется триггером `trg_reviews_rating`.

### `carts` и `cart_items`

- `carts.user_id` — UNIQUE, одна корзина на пользователя, `CASCADE`.
- `cart_items`: `cart_id`, `variant_id`, `quantity > 0`, `UNIQUE(cart_id, variant_id)`.
- При удалении корзины или варианта позиции удаляются каскадно.

### `favorites`

- Составной PK `(user_id, product_id)`.
- Оба FK с `CASCADE`.
- Индекс по `product_id`.

### `orders`

- `user_id` — RESTRICT, заказы сохраняются при удалении пользователя.
- `custom_order_id` — UNIQUE, nullable; заполняется для кастомного заказа.
- `status order_status` — `created`, `paid`, `printing`, `shipped`, `completed`, `cancelled`.
- `total_amount NUMERIC(12,2)` — CHECK `>= 0`.
- `delivery_method delivery_method` — `pickup`, `courier`.
- `recipient_name`, `recipient_phone`, `shipping_address` — снимок на момент заказа.
- `comment`, `created_at`, `updated_at`.
- Индексы: `(user_id, created_at DESC)`, `(status, created_at DESC)`.

### `order_items`

- `order_id` — CASCADE.
- `variant_id` — nullable, RESTRICT; NULL только для кастомной позиции.
- `is_custom BOOLEAN`.
- `product_title`, `variant_label` — снимки.
- `unit_price NUMERIC(12,2)` — снимок, CHECK `>= 0`.
- `quantity INT` — CHECK `> 0`.
- `line_total NUMERIC(12,2)` — CHECK `>= 0`.
- CHECK согласованности: `(is_custom = false AND variant_id IS NOT NULL) OR
  (is_custom = true AND variant_id IS NULL)`.
- Индексы: `order_id`, `variant_id`.

### `order_status_history`

- `order_id` — CASCADE.
- `old_status`, `new_status` — типы `order_status`; `old_status` NULL при создании.
- `changed_by` — nullable, SET NULL.
- `comment`, `changed_at`.
- Заполняется триггером `trg_orders_audit`.
- Индекс `(order_id, changed_at)`.

### `payments`

- `order_id` — CASCADE.
- `amount NUMERIC(12,2)` — CHECK `>= 0`.
- `method payment_method` — `mock_card`, `cash`.
- `status payment_status` — `pending`, `succeeded`, `failed`, `refunded`.
- `provider_payload JSONB` — для будущей интеграции.
- `paid_at`, `created_at`.
- Индекс `order_id`.

### `reviews`

- `product_id` — RESTRICT.
- `user_id` — RESTRICT.
- `order_item_id` — UNIQUE, RESTRICT; подтверждает покупку.
- `rating SMALLINT` — CHECK `BETWEEN 1 AND 5`.
- `title`, `body`.
- `is_published BOOLEAN` — по умолчанию true; менеджер может скрыть.
- `UNIQUE(product_id, user_id)` — один отзыв на товар от пользователя.
- Индекс `(product_id, is_published)`.

### `custom_orders`

- `user_id` — RESTRICT.
- `manager_id` — nullable, SET NULL.
- `title`, `description`.
- `status custom_order_status` — `new`, `quoted`, `approved`, `in_production`,
  `completed`, `rejected`, `cancelled`.
- `quoted_price NUMERIC(12,2)` — CHECK `>= 0`, заполняет менеджер.
- `desired_deadline DATE`.
- Индексы: `(user_id, created_at)`, `status`, `manager_id`.

### `custom_order_files`

- `custom_order_id` — CASCADE.
- `kind file_kind` — `stl`, `obj`, `image`, `other`.
- `original_name`, `storage_key` (UNIQUE), `mime_type`, `size_bytes` (CHECK `> 0`),
  `sha256`, `created_at`.
- Индекс `custom_order_id`.

## Правила удаления

- Заказы, отзывы, кастомные заявки и товары в заказах защищены `RESTRICT`.
- Корзина, адреса, избранное, изображения, теги, файлы заявок и история статусов —
  `CASCADE` от родителя.
- Ссылки на пользователя в аудите и менеджера заявки — `SET NULL`.
