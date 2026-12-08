import type {
  FilterOptions,
  PaginatedProducts,
  ProductDetail,
} from "../../types/catalog";
import { apiFetch } from "../client";

export type SortOption = "new" | "price_asc" | "price_desc" | "rating";

export interface CatalogQuery {
  q?: string;
  universe?: string;
  category?: string;
  material?: string;
  size?: string;
  is_primed?: boolean;
  min_price?: string;
  max_price?: string;
  in_stock?: boolean;
  sort?: SortOption;
  page?: number;
  page_size?: number;
}

function toQuery(params: CatalogQuery): string {
  const search = new URLSearchParams();
  for (const [key, value] of Object.entries(params)) {
    if (value === undefined || value === null || value === "") {
      continue;
    }
    search.set(key, String(value));
  }
  return search.toString();
}

export function fetchProducts(
  params: CatalogQuery,
  signal?: AbortSignal,
): Promise<PaginatedProducts> {
  const query = toQuery(params);
  return apiFetch<PaginatedProducts>(
    `/catalog/products${query ? `?${query}` : ""}`,
    { signal },
  );
}

export function fetchFilters(signal?: AbortSignal): Promise<FilterOptions> {
  return apiFetch<FilterOptions>("/catalog/filters", { signal });
}

export function fetchProduct(
  slug: string,
  signal?: AbortSignal,
): Promise<ProductDetail> {
  return apiFetch<ProductDetail>(`/catalog/products/${slug}`, { signal });
}
