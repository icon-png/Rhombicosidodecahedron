export interface CartItem {
  id: number;
  variant_id: number;
  product_id: number;
  product_slug: string;
  product_title: string;
  variant_label: string;
  image: string | null;
  unit_price: string;
  quantity: number;
  line_total: string;
  stock_qty: number;
}

export interface Cart {
  id: number | null;
  items: CartItem[];
  total_amount: string;
  total_items: number;
}
