import type { ProductListItem } from "../../types/catalog";
import { apiFetch } from "../client";

export function fetchFavorites(
  token: string,
  signal?: AbortSignal,
): Promise<ProductListItem[]> {
  return apiFetch<ProductListItem[]>("/favorites", { token, signal });
}

export function addFavorite(token: string, productId: number): Promise<void> {
  return apiFetch<void>(`/favorites/${productId}`, {
    token,
    method: "POST",
  });
}

export function removeFavorite(token: string, productId: number): Promise<void> {
  return apiFetch<void>(`/favorites/${productId}`, {
    token,
    method: "DELETE",
  });
}
