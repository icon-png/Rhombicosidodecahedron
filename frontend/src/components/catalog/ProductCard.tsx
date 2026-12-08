import { Link } from "react-router-dom";

import { formatPrice } from "../../lib/format";
import type { ProductListItem } from "../../types/catalog";

interface ProductCardProps {
  product: ProductListItem;
}

export function ProductCard({ product }: ProductCardProps) {
  const price = product.min_price ? formatPrice(product.min_price) : "Цена по запросу";

  return (
    <article className="flex min-h-48 flex-col border border-line bg-panel p-5">
      <div className="text-xs text-accent">{product.universe.name}</div>
      <Link
        to={`/product/${product.slug}`}
        className="mt-2 font-display text-xl font-semibold text-ink transition-colors hover:text-accent"
      >
        {product.title}
      </Link>
      <div className="mt-2 text-sm text-muted">{product.category.name}</div>
      <div className="mt-auto flex items-end justify-between gap-3 pt-6">
        <span className="font-display text-xl font-semibold text-ink">{price}</span>
        <span className="text-xs text-muted">
          {product.total_stock > 0 ? "В наличии" : "Нет в наличии"}
        </span>
      </div>
    </article>
  );
}
