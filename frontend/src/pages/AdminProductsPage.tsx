import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Link } from "react-router-dom";

import {
  archiveAdminProduct,
  fetchAdminProducts,
} from "../api/endpoints/admin";
import { useAuth } from "../features/auth/useAuth";
import { formatPrice } from "../lib/format";
import type { ProductStatus } from "../types/admin";

const statusLabels: Record<ProductStatus, string> = {
  draft: "Черновик",
  active: "Активен",
  archived: "Архив",
};

export function AdminProductsPage() {
  const { accessToken } = useAuth();
  const queryClient = useQueryClient();

  const productsQuery = useQuery({
    queryKey: ["admin-products"],
    queryFn: ({ signal }) => {
      if (!accessToken) {
        throw new Error("Нет access-токена");
      }
      return fetchAdminProducts(accessToken, signal);
    },
    enabled: Boolean(accessToken),
  });

  const archiveMutation = useMutation({
    mutationFn: (productId: number) => {
      if (!accessToken) {
        throw new Error("Нет access-токена");
      }
      return archiveAdminProduct(accessToken, productId);
    },
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["admin-products"] });
    },
  });

  if (productsQuery.isLoading) {
    return <p className="text-muted">Загрузка товаров…</p>;
  }

  if (productsQuery.isError || !productsQuery.data) {
    return <p className="text-red-700">Не удалось загрузить товары.</p>;
  }

  const { items, total } = productsQuery.data;

  return (
    <div className="space-y-8">
      <header className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-4xl font-semibold text-ink">Товары</h1>
          <p className="mt-3 text-muted">Карточки, варианты и остатки.</p>
        </div>
        <Link to="/admin/products/new" className="button-primary">
          Создать товар
        </Link>
      </header>

      {items.length === 0 && <p className="text-muted">Товаров пока нет.</p>}

      {items.length > 0 && (
        <div className="overflow-x-auto border border-line bg-panel">
          <table className="w-full min-w-[52rem] text-left text-sm">
            <thead className="border-b border-line text-muted">
              <tr>
                <th className="p-4 font-medium">Товар</th>
                <th className="p-4 font-medium">Вселенная</th>
                <th className="p-4 font-medium">Статус</th>
                <th className="p-4 font-medium">Варианты</th>
                <th className="p-4 font-medium">Остаток</th>
                <th className="p-4 font-medium">Цена от</th>
                <th className="p-4 font-medium">Действия</th>
              </tr>
            </thead>
            <tbody>
              {items.map((product) => (
                <tr key={product.id} className="border-b border-line last:border-b-0">
                  <td className="p-4">
                    <div className="font-medium text-ink">{product.title}</div>
                    <div className="mt-1 text-xs text-muted">{product.slug}</div>
                  </td>
                  <td className="p-4 text-muted">{product.universe.name}</td>
                  <td className="p-4 text-muted">{statusLabels[product.status]}</td>
                  <td className="p-4 text-muted">{product.variant_count}</td>
                  <td className="p-4 text-muted">{product.total_stock}</td>
                  <td className="p-4 text-ink">
                    {product.min_price ? formatPrice(product.min_price) : "—"}
                  </td>
                  <td className="p-4">
                    <div className="flex flex-wrap gap-3">
                      <Link
                        to={`/admin/products/${product.id}`}
                        className="text-accent hover:text-ink"
                      >
                        Изменить
                      </Link>
                      {product.status !== "archived" && (
                        <button
                          type="button"
                          className="text-red-700 hover:text-red-900"
                          disabled={archiveMutation.isPending}
                          onClick={() => archiveMutation.mutate(product.id)}
                        >
                          Архивировать
                        </button>
                      )}
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <p className="text-sm text-muted">Всего товаров: {total}</p>
      {archiveMutation.isError && (
        <p className="text-sm text-red-700">Не удалось архивировать товар.</p>
      )}
    </div>
  );
}
