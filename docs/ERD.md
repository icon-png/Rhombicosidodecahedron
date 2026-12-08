# ER-диаграмма базы данных

Версия: 0.1 (Этап 1)
СУБД: PostgreSQL 16
Нормализация: 3НФ, с двумя задокументированными контролируемыми денормализациями.

## 1. Mermaid

```mermaid
erDiagram
    USERS {
        bigint id PK
        citext email UK
        text password_hash
        varchar full_name
        varchar phone
        user_role role
        boolean is_active
        timestamptz created_at
        timestamptz updated_at
    }
    USER_ADDRESSES {
        bigint id PK
        bigint user_id FK
        varchar recipient
        varchar phone
        varchar country
        varchar city
        varchar street
        varchar building
        varchar apartment
        varchar postal_code
        boolean is_default
        timestamptz created_at
    }
    UNIVERSES {
        bigint id PK
        varchar name UK
        varchar slug UK
        universe_kind kind
        text description
        text logo_url
        boolean is_active
        timestamptz created_at
    }
    CATEGORIES {
        bigint id PK
        varchar name UK
        varchar slug UK
        text description
        int sort_order
    }
    PRODUCTS {
        bigint id PK
        bigint universe_id FK
        bigint category_id FK
        varchar slug UK
        varchar title
        text description
        varchar sculptor
        product_status status
        boolean is_customizable
        timestamptz created_at
        timestamptz updated_at
    }
    PRODUCT_IMAGES {
        bigint id PK
        bigint product_id FK
        text storage_key
        varchar alt_text
        int sort_order
        boolean is_primary
        timestamptz created_at
    }
    TAGS {
        bigint id PK
        varchar name UK
        varchar slug UK
    }
    PRODUCT_TAGS {
        bigint product_id PK, FK
        bigint tag_id PK, FK
    }
    MATERIALS {
        bigint id PK
        varchar name UK
        text description
        boolean is_active
    }
    SIZES {
        bigint id PK
        varchar name UK
        varchar scale
        int height_mm
        int sort_order
    }
    PRODUCT_VARIANTS {
        bigint id PK
        bigint product_id FK
        bigint size_id FK
        bigint material_id FK
        varchar sku UK
        boolean is_primed
        numeric price "CHECK (price >= 0)"
        int stock_qty "CHECK (stock_qty >= 0)"
        int weight_g
        boolean is_active
        timestamptz created_at
        timestamptz updated_at
    }
    PRODUCT_RATINGS {
        bigint product_id PK, FK
        numeric rating_avg "0..5"
        int review_count ">= 0"
        timestamptz updated_at
    }
    CARTS {
        bigint id PK
        bigint user_id UK, FK
        timestamptz created_at
        timestamptz updated_at
    }
    CART_ITEMS {
        bigint id PK
        bigint cart_id FK
        bigint variant_id FK
        int quantity "CHECK (quantity > 0)"
        timestamptz added_at
    }
    FAVORITES {
        bigint user_id PK, FK
        bigint product_id PK, FK
        timestamptz created_at
    }
    ORDERS {
        bigint id PK
        bigint user_id FK
        bigint custom_order_id UK, FK
        order_status status
        numeric total_amount "CHECK (total_amount >= 0)"
        delivery_method delivery_method
        varchar recipient_name
        varchar recipient_phone
        text shipping_address
        text comment
        timestamptz created_at
        timestamptz updated_at
    }
    ORDER_ITEMS {
        bigint id PK
        bigint order_id FK
        bigint variant_id FK "NULL only for custom orders"
        boolean is_custom
        varchar product_title "snapshot"
        varchar variant_label "snapshot"
        numeric unit_price "snapshot, CHECK >= 0"
        int quantity "CHECK (quantity > 0)"
        numeric line_total "CHECK (line_total >= 0)"
    }
    ORDER_STATUS_HISTORY {
        bigint id PK
        bigint order_id FK
        order_status old_status "NULL on create"
        order_status new_status
        bigint changed_by FK
        text comment
        timestamptz changed_at
    }
    PAYMENTS {
        bigint id PK
        bigint order_id FK
        numeric amount "CHECK (amount >= 0)"
        payment_method method
        payment_status status
        jsonb provider_payload
        timestamptz paid_at
        timestamptz created_at
    }
    REVIEWS {
        bigint id PK
        bigint product_id FK
        bigint user_id FK
        bigint order_item_id UK, FK
        smallint rating "CHECK (rating BETWEEN 1 AND 5)"
        varchar title
        text body
        boolean is_published
        timestamptz created_at
        timestamptz updated_at
    }
    CUSTOM_ORDERS {
        bigint id PK
        bigint user_id FK
        bigint manager_id FK
        varchar title
        text description
        custom_order_status status
        numeric quoted_price "CHECK (quoted_price IS NULL OR quoted_price >= 0)"
        date desired_deadline
        timestamptz created_at
        timestamptz updated_at
    }
    CUSTOM_ORDER_FILES {
        bigint id PK
        bigint custom_order_id FK
        file_kind kind
        varchar original_name
        varchar storage_key UK
        varchar mime_type
        bigint size_bytes "CHECK (size_bytes > 0)"
        varchar sha256
        timestamptz created_at
    }

    USERS ||--o{ USER_ADDRESSES : "has"
    USERS ||--o| CARTS : "owns"
    USERS ||--o{ FAVORITES : "adds"
    USERS ||--o{ ORDERS : "places"
    USERS ||--o{ REVIEWS : "writes"
    USERS ||--o{ CUSTOM_ORDERS : "requests"
    USERS |o--o{ CUSTOM_ORDERS : "manages"
    USERS |o--o{ ORDER_STATUS_HISTORY : "changes"

    UNIVERSES ||--o{ PRODUCTS : "contains"
    CATEGORIES ||--o{ PRODUCTS : "classifies"
    PRODUCTS ||--o{ PRODUCT_IMAGES : "has"
    PRODUCTS ||--o{ PRODUCT_VARIANTS : "offers"
    PRODUCTS ||--o{ PRODUCT_TAGS : "tagged"
    TAGS ||--o{ PRODUCT_TAGS : "labels"
    PRODUCTS ||--o| PRODUCT_RATINGS : "has"
    PRODUCTS ||--o{ REVIEWS : "receives"
    PRODUCTS ||--o{ FAVORITES : "favorited_by"

    SIZES ||--o{ PRODUCT_VARIANTS : "sizes"
    MATERIALS ||--o{ PRODUCT_VARIANTS : "made_of"

    CARTS ||--o{ CART_ITEMS : "contains"
    PRODUCT_VARIANTS ||--o{ CART_ITEMS : "added_to"

    PRODUCT_VARIANTS |o--o{ ORDER_ITEMS : "sold_as"
    ORDERS ||--|{ ORDER_ITEMS : "includes"
    ORDERS ||--o{ ORDER_STATUS_HISTORY : "logs"
    ORDERS ||--o{ PAYMENTS : "paid_by"
    CUSTOM_ORDERS ||--o{ CUSTOM_ORDER_FILES : "has"
    CUSTOM_ORDERS |o--o| ORDERS : "converts_to"
    ORDER_ITEMS ||--o| REVIEWS : "verified_by"
```

## 2. Перечисления

| Enum | Значения |
|---|---|
| `user_role` | `customer`, `manager`, `admin` |
| `universe_kind` | `game`, `anime`, `movie`, `other` |
| `product_status` | `draft`, `active`, `archived` |
| `order_status` | `created`, `paid`, `printing`, `shipped`, `completed`, `cancelled` |
| `custom_order_status` | `new`, `quoted`, `approved`, `in_production`, `completed`, `rejected`, `cancelled` |
| `delivery_method` | `pickup`, `courier` |
| `payment_method` | `mock_card`, `cash` |
| `payment_status` | `pending`, `succeeded`, `failed`, `refunded` |
| `file_kind` | `stl`, `obj`, `image`, `other` |

## 3. Почему схема в 3НФ

- Цена, остаток, размер, материал и грунтовка вынесены в `product_variants`.
- Вселенная, категория, материал, размер и тег — отдельные справочники,
  без транзитивных зависимостей.
- `product_ratings` — контролируемый кэш: источник истины `reviews`,
  пересчёт выполняет триггер. Денормализация нужна для быстрой витрины.
- `order_items.product_title`, `variant_label`, `unit_price` — намеренные снимки
  факта продажи. Это не нарушение 3НФ: цена и название фиксируются на момент заказа.
- `orders` хранит снимок адреса и получателя, чтобы старые заказы не зависели
  от изменения справочника адресов.

## 4. Ограничения целостности

### `ON DELETE`

- `RESTRICT`:
  `orders.user_id`, `order_items.variant_id`, `products.universe_id`,
  `products.category_id`, `product_variants.size_id`, `product_variants.material_id`,
  `custom_orders.user_id`, `reviews.user_id`, `reviews.product_id`,
  `orders.custom_order_id`.
- `CASCADE`:
  `user_addresses.user_id`, `carts.user_id`, `cart_items.cart_id`,
  `cart_items.variant_id`, `favorites.user_id`, `favorites.product_id`,
  `product_images.product_id`, `product_tags.product_id`, `product_tags.tag_id`,
  `product_variants.product_id`, `product_ratings.product_id`,
  `order_items.order_id`, `order_status_history.order_id`, `payments.order_id`,
  `custom_order_files.custom_order_id`.
- `SET NULL`:
  `order_status_history.changed_by`, `custom_orders.manager_id`.

### Ключевые `CHECK`

- `product_variants.price >= 0`, `product_variants.stock_qty >= 0`;
- `reviews.rating BETWEEN 1 AND 5`;
- `cart_items.quantity > 0`, `order_items.quantity > 0`;
- `orders.total_amount >= 0`, `payments.amount >= 0`;
- `order_items`: `(is_custom = false AND variant_id IS NOT NULL) OR
  (is_custom = true AND variant_id IS NULL)`;
- `custom_order_files.size_bytes > 0`.

### Ключевые `UNIQUE`

- `users.email`, `products.slug`, `product_variants.sku`;
- `(product_id, size_id, material_id, is_primed)` в `product_variants`;
- `(cart_id, variant_id)` в `cart_items`;
- `reviews.order_item_id`;
- `(product_id, user_id)` в `reviews`;
- `orders.custom_order_id`;
- `carts.user_id`.

## 5. Представления

1. `v_storefront_products` — витрина: товар, вселенная, категория, минимальная цена,
   суммарный остаток, рейтинг, основное изображение и теги.
2. `v_sales_analytics` — аналитика продаж: день, вселенная, категория, число заказов,
   проданных единиц и выручка. Отменённые заказы не учитываются.
3. `v_custom_orders_analytics` — аналитика кастомных заявок: статусы, котировки,
   конверсия в заказ.

## 6. Триггеры

1. `trg_orders_audit` — после `INSERT/UPDATE OF status` в `orders` пишет запись в
   `order_status_history`.
2. `trg_reviews_rating` — после `INSERT/UPDATE/DELETE` в `reviews` пересчитывает
   `product_ratings` по опубликованным отзывам.
3. `trg_set_updated_at` — обновляет `updated_at` на изменяемых таблицах.
4. `trg_orders_status_transition` — проверяет допустимость перехода статуса на уровне БД.

## 7. Транзакция оформления заказа

1. Открыть транзакцию.
2. Заблокировать варианты через `SELECT ... FOR UPDATE` в порядке `ORDER BY id`.
3. Проверить `is_active` и `stock_qty >= quantity`.
4. Рассчитать суммы только по ценам из БД.
5. Вставить `orders`, `order_items`, `payments(pending)`.
6. Уменьшить `product_variants.stock_qty`.
7. Очистить корзину.
8. Зафиксировать транзакцию; при ошибке — откат и `409 Conflict`.

## 8. Индексы

- `products(universe_id, status)`, `products(category_id, status)`;
- GIN `pg_trgm` по `products.title` и `products.description`;
- `product_variants(product_id, is_active)`, `product_variants(price)`,
  partial index по `stock_qty` для активных вариантов;
- `orders(user_id, created_at DESC)`, `orders(status, created_at DESC)`;
- `order_items(order_id)`, `order_items(variant_id)`;
- `reviews(product_id, is_published)`;
- `custom_orders(user_id, created_at)`, `custom_orders(status)`;
- `order_status_history(order_id, changed_at)`;
- `custom_order_files(custom_order_id)`;
- `product_tags(tag_id)`, `favorites(product_id)`.

Замеры и выводы — в `docs/db/performance.md` и `backend/scripts/explain_queries.sql`.
