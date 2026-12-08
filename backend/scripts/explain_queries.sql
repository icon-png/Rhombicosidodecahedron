-- Запросы для EXPLAIN ANALYZE (Этап 5).
-- Запускать на данных из scripts/seed.py и stress-сидах.

-- 1. Каталог: вселенная + цена + наличие.
EXPLAIN (ANALYZE, BUFFERS, VERBOSE)
SELECT p.id, p.title, MIN(v.price) AS price_from, SUM(v.stock_qty) AS stock
FROM products p
JOIN product_variants v ON v.product_id = p.id AND v.is_active
WHERE p.status = 'active'
  AND p.universe_id = 1
GROUP BY p.id, p.title
ORDER BY price_from;

-- 2. Поиск по названию (pg_trgm).
EXPLAIN (ANALYZE, BUFFERS, VERBOSE)
SELECT id, title
FROM products
WHERE status = 'active'
  AND title ILIKE '%самурай%';

-- 3. Заказы пользователя.
EXPLAIN (ANALYZE, BUFFERS, VERBOSE)
SELECT id, status, total_amount, created_at
FROM orders
WHERE user_id = 1
ORDER BY created_at DESC
LIMIT 20;

-- 4. Аналитика продаж за период.
EXPLAIN (ANALYZE, BUFFERS, VERBOSE)
SELECT date_trunc('day', o.created_at) AS day, COUNT(*) AS orders_count,
       SUM(oi.quantity) AS units, SUM(oi.line_total) AS revenue
FROM orders o
JOIN order_items oi ON oi.order_id = o.id
WHERE o.status <> 'cancelled'
  AND o.created_at >= now() - interval '30 days'
GROUP BY day
ORDER BY day;

-- 5. Отзывы товара.
EXPLAIN (ANALYZE, BUFFERS, VERBOSE)
SELECT id, rating, title, created_at
FROM reviews
WHERE product_id = 1
  AND is_published
ORDER BY created_at DESC;
