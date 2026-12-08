import type {
  Category,
  ProductListItem,
  Universe,
  Variant,
} from "./catalog";

export type ProductStatus = "draft" | "active" | "archived";

export interface AdminProductListItem extends ProductListItem {
  status: ProductStatus;
  variant_count: number;
  created_at: string;
}

export interface AdminProductsResponse {
  items: AdminProductListItem[];
  total: number;
}

export interface AdminProductDetail {
  id: number;
  slug: string;
  title: string;
  description: string | null;
  sculptor: string | null;
  status: ProductStatus;
  is_customizable: boolean;
  universe: Universe;
  category: Category;
  variants: Variant[];
  tags: string[];
}

export interface AdminProductCreate {
  universe_id: number;
  category_id: number;
  slug: string;
  title: string;
  description?: string | null;
  sculptor?: string | null;
  status?: ProductStatus;
  is_customizable?: boolean;
}

export interface AdminProductUpdate {
  universe_id?: number;
  category_id?: number;
  slug?: string;
  title?: string;
  description?: string | null;
  sculptor?: string | null;
  status?: ProductStatus;
  is_customizable?: boolean;
}

export interface AdminVariantCreate {
  size_id: number;
  material_id: number;
  sku: string;
  is_primed: boolean;
  price: string;
  stock_qty: number;
  weight_g?: number | null;
}

export interface AdminVariantUpdate {
  size_id?: number;
  material_id?: number;
  sku?: string;
  is_primed?: boolean;
  price?: string;
  stock_qty?: number;
  weight_g?: number | null;
  is_active?: boolean;
}
