export type UniverseKind = "game" | "anime" | "movie" | "other";

export interface Universe {
  id: number;
  name: string;
  slug: string;
  kind: UniverseKind;
}

export interface Category {
  id: number;
  name: string;
  slug: string;
}

export interface Material {
  id: number;
  name: string;
}

export interface Size {
  id: number;
  name: string;
  scale: string | null;
  height_mm: number | null;
}

export interface Variant {
  id: number;
  sku: string;
  size_name: string;
  material_name: string;
  is_primed: boolean;
  price: string;
  stock_qty: number;
  weight_g: number | null;
  is_active: boolean;
}

export interface ProductListItem {
  id: number;
  slug: string;
  title: string;
  universe: Universe;
  category: Category;
  min_price: string | null;
  total_stock: number;
  rating_avg: string;
  review_count: number;
  is_customizable: boolean;
  primary_image: string | null;
}

export interface ProductDetail extends ProductListItem {
  description: string | null;
  sculptor: string | null;
  variants: Variant[];
  tags: string[];
}

export interface PaginatedProducts {
  items: ProductListItem[];
  total: number;
  page: number;
  page_size: number;
}

export interface FilterOptions {
  universes: Universe[];
  categories: Category[];
  materials: Material[];
  sizes: Size[];
}
