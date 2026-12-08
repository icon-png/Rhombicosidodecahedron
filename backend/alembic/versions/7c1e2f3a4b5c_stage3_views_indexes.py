"""stage 3 views and indexes

Revision ID: 7c1e2f3a4b5c
Revises: 45fec4af768f
Create Date: 2026-12-08

"""

from collections.abc import Sequence

from alembic import op

revision: str = "7c1e2f3a4b5c"
down_revision: str | None = "45fec4af768f"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    op.execute(
        """
        CREATE OR REPLACE VIEW v_storefront_products AS
        SELECT
            p.id,
            p.slug,
            p.title,
            p.description,
            p.sculptor,
            p.is_customizable,
            p.created_at,
            u.id AS universe_id,
            u.name AS universe_name,
            u.slug AS universe_slug,
            u.kind AS universe_kind,
            c.id AS category_id,
            c.name AS category_name,
            c.slug AS category_slug,
            MIN(v.price) FILTER (WHERE v.is_active) AS min_price,
            COALESCE(SUM(v.stock_qty) FILTER (WHERE v.is_active), 0) AS total_stock,
            COALESCE(pr.rating_avg, 0) AS rating_avg,
            COALESCE(pr.review_count, 0) AS review_count,
            (
                SELECT pi.storage_key
                FROM product_images pi
                WHERE pi.product_id = p.id
                ORDER BY pi.is_primary DESC, pi.sort_order ASC
                LIMIT 1
            ) AS primary_image
        FROM products p
        JOIN universes u ON u.id = p.universe_id
        JOIN categories c ON c.id = p.category_id
        LEFT JOIN product_variants v ON v.product_id = p.id
        LEFT JOIN product_ratings pr ON pr.product_id = p.id
        WHERE p.status = 'active'
        GROUP BY p.id, u.id, c.id, pr.rating_avg, pr.review_count;
        """
    )
    op.execute(
        """
        CREATE OR REPLACE VIEW v_sales_analytics AS
        SELECT
            date_trunc('day', o.created_at) AS day,
            u.id AS universe_id,
            u.name AS universe_name,
            c.id AS category_id,
            c.name AS category_name,
            COUNT(DISTINCT o.id) AS orders_count,
            COALESCE(SUM(oi.quantity), 0) AS units_sold,
            COALESCE(SUM(oi.line_total), 0) AS revenue
        FROM orders o
        JOIN order_items oi ON oi.order_id = o.id
        JOIN product_variants v ON v.id = oi.variant_id
        JOIN products p ON p.id = v.product_id
        JOIN universes u ON u.id = p.universe_id
        JOIN categories c ON c.id = p.category_id
        WHERE o.status <> 'cancelled'
        GROUP BY date_trunc('day', o.created_at), u.id, c.id;
        """
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS ix_products_title_trgm "
        "ON products USING gin (title gin_trgm_ops)"
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS ix_products_description_trgm "
        "ON products USING gin (description gin_trgm_ops)"
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS ix_product_variants_stock_active "
        "ON product_variants (stock_qty) WHERE is_active"
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS ix_products_status_created "
        "ON products (status, created_at DESC)"
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS ix_products_status_created")
    op.execute("DROP INDEX IF EXISTS ix_product_variants_stock_active")
    op.execute("DROP INDEX IF EXISTS ix_products_description_trgm")
    op.execute("DROP INDEX IF EXISTS ix_products_title_trgm")
    op.execute("DROP VIEW IF EXISTS v_sales_analytics")
    op.execute("DROP VIEW IF EXISTS v_storefront_products")
