import type {
  AdminProductCreate,
  AdminProductDetail,
  AdminProductsResponse,
  AdminProductUpdate,
  AdminVariantCreate,
  AdminVariantUpdate,
} from "../../types/admin";
import { apiFetch } from "../client";

export function fetchAdminProducts(
  token: string,
  signal?: AbortSignal,
): Promise<AdminProductsResponse> {
  return apiFetch<AdminProductsResponse>("/admin/catalog/products", {
    token,
    signal,
  });
}

export function fetchAdminProduct(
  token: string,
  productId: number,
  signal?: AbortSignal,
): Promise<AdminProductDetail> {
  return apiFetch<AdminProductDetail>(`/admin/catalog/products/${productId}`, {
    token,
    signal,
  });
}

export function createAdminProduct(
  token: string,
  payload: AdminProductCreate,
): Promise<AdminProductDetail> {
  return apiFetch<AdminProductDetail>("/admin/catalog/products", {
    token,
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function updateAdminProduct(
  token: string,
  productId: number,
  payload: AdminProductUpdate,
): Promise<AdminProductDetail> {
  return apiFetch<AdminProductDetail>(`/admin/catalog/products/${productId}`, {
    token,
    method: "PATCH",
    body: JSON.stringify(payload),
  });
}

export function archiveAdminProduct(
  token: string,
  productId: number,
): Promise<void> {
  return apiFetch<void>(`/admin/catalog/products/${productId}`, {
    token,
    method: "DELETE",
  });
}

export function createAdminVariant(
  token: string,
  productId: number,
  payload: AdminVariantCreate,
): Promise<AdminProductDetail> {
  return apiFetch<AdminProductDetail>(
    `/admin/catalog/products/${productId}/variants`,
    {
      token,
      method: "POST",
      body: JSON.stringify(payload),
    },
  );
}

export function updateAdminVariant(
  token: string,
  variantId: number,
  payload: AdminVariantUpdate,
): Promise<AdminProductDetail> {
  return apiFetch<AdminProductDetail>(`/admin/catalog/variants/${variantId}`, {
    token,
    method: "PATCH",
    body: JSON.stringify(payload),
  });
}

export function archiveAdminVariant(
  token: string,
  variantId: number,
): Promise<void> {
  return apiFetch<void>(`/admin/catalog/variants/${variantId}`, {
    token,
    method: "DELETE",
  });
}
