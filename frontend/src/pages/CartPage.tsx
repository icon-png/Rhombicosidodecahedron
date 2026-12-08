import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Link } from "react-router-dom";

import { fetchCart, removeCartItem, updateCartItem } from "../api/endpoints/cart";
import { useAuth } from "../features/auth/useAuth";
import { formatPrice } from "../lib/format";

export function CartPage() {
  const { accessToken } = useAuth();
  const queryClient = useQueryClient();

  const cartQuery = useQuery({
    queryKey: ["cart"],
    queryFn: ({ signal }) => {
      if (!accessToken) {
        throw new Error("Нет access-токена");
      }
      return fetchCart(accessToken, signal);
    },
    enabled: Boolean(accessToken),
  });

  const updateMutation = useMutation({
    mutationFn: ({ itemId, quantity }: { itemId: number; quantity: number }) => {
      if (!accessToken) {
        throw new Error("Нет access-токена");
      }
      return updateCartItem(accessToken, itemId, quantity);
    },
    onSuccess: (cart) => {
      queryClient.setQueryData(["cart"], cart);
    },
  });

  const removeMutation = useMutation({
    mutationFn: (itemId: number) => {
      if (!accessToken) {
        throw new Error("Нет access-токена");
      }
      return removeCartItem(accessToken, itemId);
    },
    onSuccess: (cart) => {
      queryClient.setQueryData(["cart"], cart);
    },
  });

  if (cartQuery.isLoading) {
    return <p className="text-muted">Загрузка корзины…</p>;
  }

  if (cartQuery.isError || !cartQuery.data) {
    return <p className="text-red-700">Не удалось загрузить корзину.</p>;
  }

  const cart = cartQuery.data;
  const hasError = updateMutation.isError || removeMutation.isError;

  if (cart.items.length === 0) {
    return (
      <div className="mx-auto max-w-2xl border border-line bg-panel p-8">
        <h1 className="text-3xl font-semibold text-ink">Корзина</h1>
        <p className="mt-3 text-muted">Корзина пуста.</p>
        <Link to="/catalog" className="button-secondary mt-6">
          Перейти в каталог
        </Link>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      <header>
        <h1 className="text-4xl font-semibold text-ink">Корзина</h1>
        <p className="mt-3 text-muted">
          {cart.total_items} поз. на {formatPrice(cart.total_amount)}
        </p>
      </header>

      <div className="border border-line bg-panel">
        {cart.items.map((item) => (
          <div
            key={item.id}
            className="flex flex-wrap items-center justify-between gap-4 border-b border-line p-5 last:border-b-0"
          >
            <div className="min-w-48">
              <Link
                to={`/product/${item.product_slug}`}
                className="font-display text-lg font-semibold text-ink hover:text-accent"
              >
                {item.product_title}
              </Link>
              <div className="mt-1 text-sm text-muted">{item.variant_label}</div>
              <div className="mt-1 text-sm text-muted">
                {formatPrice(item.unit_price)} за штуку
              </div>
            </div>

            <div className="flex items-center gap-3">
              <button
                type="button"
                className="inline-flex h-8 w-8 items-center justify-center border border-line text-ink transition-colors hover:border-ink disabled:opacity-50"
                aria-label="Уменьшить количество"
                disabled={item.quantity <= 1 || updateMutation.isPending}
                onClick={() =>
                  updateMutation.mutate({
                    itemId: item.id,
                    quantity: item.quantity - 1,
                  })
                }
              >
                −
              </button>
              <span className="w-8 text-center text-ink">{item.quantity}</span>
              <button
                type="button"
                className="inline-flex h-8 w-8 items-center justify-center border border-line text-ink transition-colors hover:border-ink disabled:opacity-50"
                aria-label="Увеличить количество"
                disabled={
                  item.quantity >= item.stock_qty || updateMutation.isPending
                }
                onClick={() =>
                  updateMutation.mutate({
                    itemId: item.id,
                    quantity: item.quantity + 1,
                  })
                }
              >
                +
              </button>
            </div>

            <div className="text-right">
              <div className="font-display text-lg font-semibold text-ink">
                {formatPrice(item.line_total)}
              </div>
              <button
                type="button"
                className="mt-1 text-sm text-red-700 hover:text-red-900"
                disabled={removeMutation.isPending}
                onClick={() => removeMutation.mutate(item.id)}
              >
                Убрать
              </button>
            </div>
          </div>
        ))}
      </div>

      <div className="flex items-center justify-between border-t border-line pt-4">
        <span className="text-muted">Итого</span>
        <span className="font-display text-2xl font-semibold text-ink">
          {formatPrice(cart.total_amount)}
        </span>
      </div>

      {hasError && (
        <p className="text-sm text-red-700">Не удалось обновить корзину.</p>
      )}
    </div>
  );
}
