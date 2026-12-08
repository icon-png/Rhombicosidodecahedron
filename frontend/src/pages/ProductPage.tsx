import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { Link, useParams } from "react-router-dom";

import { addCartItem } from "../api/endpoints/cart";
import { fetchProduct } from "../api/endpoints/catalog";
import {
  addFavorite,
  fetchFavorites,
  removeFavorite,
} from "../api/endpoints/favorites";
import { useAuth } from "../features/auth/useAuth";
import { formatPrice } from "../lib/format";

export function ProductPage() {
  const { slug } = useParams();
  const { user, accessToken } = useAuth();
  const queryClient = useQueryClient();
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const productQuery = useQuery({
    queryKey: ["product", slug],
    queryFn: ({ signal }) => fetchProduct(slug ?? "", signal),
    enabled: Boolean(slug),
  });

  const favoritesQuery = useQuery({
    queryKey: ["favorites"],
    queryFn: ({ signal }) => {
      if (!accessToken) {
        throw new Error("Нет access-токена");
      }
      return fetchFavorites(accessToken, signal);
    },
    enabled: Boolean(user && accessToken),
  });

  const product = productQuery.data;
  const isFavorite = Boolean(
    product && favoritesQuery.data?.some((item) => item.id === product.id),
  );

  const addToCart = useMutation({
    mutationFn: (variantId: number) => {
      if (!accessToken) {
        throw new Error("Нужно войти");
      }
      return addCartItem(accessToken, variantId, 1);
    },
    onSuccess: () => {
      setMessage("Добавлено в корзину.");
      setError(null);
      void queryClient.invalidateQueries({ queryKey: ["cart"] });
    },
    onError: () => {
      setMessage(null);
      setError("Не удалось добавить в корзину.");
    },
  });

  const favoriteMutation = useMutation({
    mutationFn: async () => {
      if (!accessToken || !product) {
        throw new Error("Нужно войти");
      }
      if (isFavorite) {
        await removeFavorite(accessToken, product.id);
      } else {
        await addFavorite(accessToken, product.id);
      }
    },
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["favorites"] });
    },
  });

  if (productQuery.isLoading) {
    return <p className="text-muted">Загрузка фигурки…</p>;
  }

  if (productQuery.isError || !product) {
    return (
      <div className="space-y-4">
        <h1 className="text-3xl font-semibold text-ink">Фигурка не найдена</h1>
        <Link to="/catalog" className="button-secondary">
          Вернуться в каталог
        </Link>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      <header>
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <p className="text-sm text-muted">
              {product.universe.name}, {product.category.name}
            </p>
            <h1 className="mt-2 text-4xl font-semibold text-ink">{product.title}</h1>
            {product.sculptor && (
              <p className="mt-2 text-sm text-muted">Скульптор: {product.sculptor}</p>
            )}
          </div>
          {user && (
            <button
              type="button"
              className="button-secondary"
              onClick={() => favoriteMutation.mutate()}
              disabled={favoriteMutation.isPending}
            >
              {isFavorite ? "Убрать из избранного" : "В избранное"}
            </button>
          )}
        </div>
        {product.description && (
          <p className="mt-6 max-w-3xl text-muted">{product.description}</p>
        )}
      </header>

      <section className="border border-line bg-panel p-6">
        <h2 className="text-2xl font-semibold text-ink">Варианты</h2>
        <div className="mt-4 divide-y divide-line border-y border-line">
          {product.variants.map((variant) => {
            const label = `${variant.size_name}, ${variant.material_name}${
              variant.is_primed ? ", грунт" : ""
            }`;
            return (
              <div
                key={variant.id}
                className="flex flex-wrap items-center justify-between gap-4 py-4"
              >
                <div>
                  <div className="text-ink">{label}</div>
                  <div className="text-sm text-muted">
                    {variant.stock_qty > 0
                      ? `В наличии: ${variant.stock_qty}`
                      : "Нет в наличии"}
                  </div>
                </div>
                <div className="flex items-center gap-4">
                  <span className="font-display text-xl font-semibold text-ink">
                    {formatPrice(variant.price)}
                  </span>
                  {user ? (
                    <button
                      type="button"
                      className="button-primary"
                      disabled={variant.stock_qty === 0 || addToCart.isPending}
                      onClick={() => addToCart.mutate(variant.id)}
                    >
                      {variant.stock_qty === 0 ? "Нет в наличии" : "В корзину"}
                    </button>
                  ) : (
                    <Link to="/login" className="button-secondary">
                      Войти
                    </Link>
                  )}
                </div>
              </div>
            );
          })}
        </div>
        {message && <p className="mt-4 text-sm text-green-800">{message}</p>}
        {error && <p className="mt-4 text-sm text-red-700">{error}</p>}
      </section>

      {product.tags.length > 0 && (
        <p className="text-sm text-muted">Теги: {product.tags.join(", ")}</p>
      )}
    </div>
  );
}
