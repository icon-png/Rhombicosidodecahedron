import type { Cart } from "../../types/cart";
import { apiFetch } from "../client";

export function fetchCart(token: string, signal?: AbortSignal): Promise<Cart> {
  return apiFetch<Cart>("/cart", { token, signal });
}

export function addCartItem(
  token: string,
  variantId: number,
  quantity: number,
): Promise<Cart> {
  return apiFetch<Cart>("/cart/items", {
    token,
    method: "POST",
    body: JSON.stringify({ variant_id: variantId, quantity }),
  });
}

export function updateCartItem(
  token: string,
  itemId: number,
  quantity: number,
): Promise<Cart> {
  return apiFetch<Cart>(`/cart/items/${itemId}`, {
    token,
    method: "PATCH",
    body: JSON.stringify({ quantity }),
  });
}

export function removeCartItem(token: string, itemId: number): Promise<Cart> {
  return apiFetch<Cart>(`/cart/items/${itemId}`, {
    token,
    method: "DELETE",
  });
}

export function clearCart(token: string): Promise<Cart> {
  return apiFetch<Cart>("/cart", { token, method: "DELETE" });
}
