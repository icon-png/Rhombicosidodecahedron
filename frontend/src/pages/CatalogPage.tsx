import { useQuery } from "@tanstack/react-query";
import { useDeferredValue, useEffect, useState } from "react";

import { fetchFilters, fetchProducts, type SortOption } from "../api/endpoints/catalog";
import { ProductCard } from "../components/catalog/ProductCard";

export function CatalogPage() {
  const [query, setQuery] = useState("");
  const deferredQuery = useDeferredValue(query);
  const [universe, setUniverse] = useState("");
  const [category, setCategory] = useState("");
  const [sort, setSort] = useState<SortOption>("new");
  const [page, setPage] = useState(1);

  useEffect(() => {
    setPage(1);
  }, [deferredQuery, universe, category, sort]);

  const filtersQuery = useQuery({
    queryKey: ["catalog-filters"],
    queryFn: ({ signal }) => fetchFilters(signal),
  });

  const productsQuery = useQuery({
    queryKey: ["catalog", { deferredQuery, universe, category, sort, page }],
    queryFn: ({ signal }) =>
      fetchProducts(
        {
          q: deferredQuery || undefined,
          universe: universe || undefined,
          category: category || undefined,
          sort,
          page,
          page_size: 12,
        },
        signal,
      ),
  });

  const products = productsQuery.data?.items ?? [];
  const totalPages = productsQuery.data
    ? Math.max(1, Math.ceil(productsQuery.data.total / productsQuery.data.page_size))
    : 1;

  return (
    <div>
      <header className="max-w-2xl">
        <h1 className="text-4xl font-semibold text-ink">Каталог</h1>
        <p className="mt-3 text-muted">Фигурки по вселенным, категориям и наличию.</p>
      </header>

      <div className="mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <div>
          <label className="label" htmlFor="catalog-search">
            Поиск
          </label>
          <input
            id="catalog-search"
            className="input"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="Название фигурки"
          />
        </div>
        <div>
          <label className="label" htmlFor="catalog-universe">
            Вселенная
          </label>
          <select
            id="catalog-universe"
            className="input"
            value={universe}
            onChange={(event) => setUniverse(event.target.value)}
          >
            <option value="">Все</option>
            {filtersQuery.data?.universes.map((item) => (
              <option key={item.id} value={item.slug}>
                {item.name}
              </option>
            ))}
          </select>
        </div>
        <div>
          <label className="label" htmlFor="catalog-category">
            Категория
          </label>
          <select
            id="catalog-category"
            className="input"
            value={category}
            onChange={(event) => setCategory(event.target.value)}
          >
            <option value="">Все</option>
            {filtersQuery.data?.categories.map((item) => (
              <option key={item.id} value={item.slug}>
                {item.name}
              </option>
            ))}
          </select>
        </div>
        <div>
          <label className="label" htmlFor="catalog-sort">
            Сортировка
          </label>
          <select
            id="catalog-sort"
            className="input"
            value={sort}
            onChange={(event) => setSort(event.target.value as SortOption)}
          >
            <option value="new">Сначала новые</option>
            <option value="price_asc">Сначала дешёвые</option>
            <option value="price_desc">Сначала дорогие</option>
            <option value="rating">По рейтингу</option>
          </select>
        </div>
      </div>

      {productsQuery.isLoading && <p className="mt-8 text-muted">Загрузка каталога…</p>}
      {productsQuery.isError && (
        <p className="mt-8 text-red-700">Не удалось загрузить каталог.</p>
      )}

      {!productsQuery.isLoading && !productsQuery.isError && products.length === 0 && (
        <p className="mt-8 text-muted">Ничего не найдено.</p>
      )}

      {products.length > 0 && (
        <div className="mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
          {products.map((product) => (
            <ProductCard key={product.id} product={product} />
          ))}
        </div>
      )}

      {productsQuery.data && productsQuery.data.total > productsQuery.data.page_size && (
        <div className="mt-8 flex items-center justify-between gap-4">
          <button
            type="button"
            className="button-secondary disabled:opacity-50"
            disabled={page <= 1}
            onClick={() => setPage((current) => Math.max(1, current - 1))}
          >
            Назад
          </button>
          <span className="text-sm text-muted">
            Страница {page} из {totalPages}
          </span>
          <button
            type="button"
            className="button-secondary disabled:opacity-50"
            disabled={page >= totalPages}
            onClick={() => setPage((current) => Math.min(totalPages, current + 1))}
          >
            Вперёд
          </button>
        </div>
      )}
    </div>
  );
}
