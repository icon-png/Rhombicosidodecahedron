import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Link } from "react-router-dom";

import { fetchFavorites, removeFavorite } from "../api/endpoints/favorites";
import { ProductCard } from "../components/catalog/ProductCard";
import { useAuth } from "../features/auth/useAuth";

export function FavoritesPage() {
  const { accessToken } = useAuth();
  const queryClient = useQueryClient();

  const favoritesQuery = useQuery({
    queryKey: ["favorites"],
    queryFn: ({ signal }) => {
      if (!accessToken) {
        throw new Error("Нет access-токена");
      }
      return fetchFavorites(accessToken, signal);
    },
    enabled: Boolean(accessToken),
  });

  const removeMutation = useMutation({
    mutationFn: (productId: number) => {
      if (!accessToken) {
        throw new Error("Нет access-токена");
      }
      return removeFavorite(accessToken, productId);
    },
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["favorites"] });
    },
  });

  if (favoritesQuery.isLoading) {
    return <p className="text-muted">Загрузка избранного…</p>;
  }

  if (favoritesQuery.isError || !favoritesQuery.data) {
    return <p className="text-red-700">Не удалось загрузить избранное.</p>;
  }

  if (favoritesQuery.data.length === 0) {
    return (
      <div className="mx-auto max-w-2xl border border-line bg-panel p-8">
        <h1 className="text-3xl font-semibold text-ink">Избранное</h1>
        <p className="mt-3 text-muted">В избранном пока пусто.</p>
        <Link to="/catalog" className="button-secondary mt-6">
          Перейти в каталог
        </Link>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      <header>
        <h1 className="text-4xl font-semibold text-ink">Избранное</h1>
      </header>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
        {favoritesQuery.data.map((product) => (
          <div key={product.id} className="space-y-2">
            <ProductCard product={product} />
            <button
              type="button"
              className="text-sm text-red-700 hover:text-red-900"
              disabled={removeMutation.isPending}
              onClick={() => removeMutation.mutate(product.id)}
            >
              Убрать из избранного
            </button>
          </div>
        ))}
      </div>

      {removeMutation.isError && (
        <p className="text-sm text-red-700">Не удалось убрать из избранного.</p>
      )}
    </div>
  );
}
