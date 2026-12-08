import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState, type FormEvent } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";

import {
  archiveAdminVariant,
  createAdminProduct,
  createAdminVariant,
  fetchAdminProduct,
  updateAdminProduct,
  updateAdminVariant,
} from "../api/endpoints/admin";
import { fetchFilters } from "../api/endpoints/catalog";
import { useAuth } from "../features/auth/useAuth";
import type { ProductStatus } from "../types/admin";
import type { Variant } from "../types/catalog";

interface VariantRowProps {
  variant: Variant;
  token: string;
  productId: number;
  onUpdated: (product: unknown) => void;
}

function VariantRow({ variant, token, productId, onUpdated }: VariantRowProps) {
  const queryClient = useQueryClient();
  const [price, setPrice] = useState(variant.price);
  const [stock, setStock] = useState(String(variant.stock_qty));

  const updateMutation = useMutation({
    mutationFn: () =>
      updateAdminVariant(token, variant.id, {
        price,
        stock_qty: Number(stock),
      }),
    onSuccess: (product) => onUpdated(product),
  });

  const archiveMutation = useMutation({
    mutationFn: () => archiveAdminVariant(token, variant.id),
    onSuccess: () => {
      void queryClient.invalidateQueries({
        queryKey: ["admin-product", productId],
      });
      void queryClient.invalidateQueries({ queryKey: ["admin-products"] });
    },
  });

  return (
    <div className="grid gap-3 border-b border-line py-4 last:border-b-0 sm:grid-cols-[1.4fr_0.6fr_0.6fr_auto] sm:items-end">
      <div>
        <div className="text-ink">
          {variant.size_name}, {variant.material_name}
          {variant.is_primed ? ", грунт" : ""}
        </div>
        <div className="text-xs text-muted">
          {variant.sku} · {variant.is_active ? "активен" : "архив"}
        </div>
      </div>
      <div>
        <label className="label" htmlFor={`price-${variant.id}`}>
          Цена
        </label>
        <input
          id={`price-${variant.id}`}
          className="input"
          value={price}
          onChange={(event) => setPrice(event.target.value)}
        />
      </div>
      <div>
        <label className="label" htmlFor={`stock-${variant.id}`}>
          Остаток
        </label>
        <input
          id={`stock-${variant.id}`}
          className="input"
          type="number"
          min={0}
          value={stock}
          onChange={(event) => setStock(event.target.value)}
        />
      </div>
      <div className="flex gap-3">
        <button
          type="button"
          className="button-secondary"
          disabled={updateMutation.isPending || !variant.is_active}
          onClick={() => updateMutation.mutate()}
        >
          Сохранить
        </button>
        {variant.is_active && (
          <button
            type="button"
            className="text-sm text-red-700 hover:text-red-900"
            disabled={archiveMutation.isPending}
            onClick={() => archiveMutation.mutate()}
          >
            Убрать
          </button>
        )}
      </div>
    </div>
  );
}

export function AdminProductFormPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { accessToken } = useAuth();
  const queryClient = useQueryClient();
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const isNew = !id || id === "new";
  const productId = isNew ? null : Number(id);

  const filtersQuery = useQuery({
    queryKey: ["catalog-filters"],
    queryFn: ({ signal }) => fetchFilters(signal),
  });

  const productQuery = useQuery({
    queryKey: ["admin-product", productId],
    queryFn: ({ signal }) => {
      if (!accessToken || productId === null) {
        throw new Error("Нет access-токена");
      }
      return fetchAdminProduct(accessToken, productId, signal);
    },
    enabled: Boolean(accessToken && productId !== null),
  });

  const saveMutation = useMutation({
    mutationFn: (payload: FormData) => {
      if (!accessToken) {
        throw new Error("Нет access-токена");
      }
      const body = {
        universe_id: Number(payload.get("universe_id")),
        category_id: Number(payload.get("category_id")),
        slug: String(payload.get("slug") ?? ""),
        title: String(payload.get("title") ?? ""),
        description: String(payload.get("description") ?? "") || null,
        sculptor: String(payload.get("sculptor") ?? "") || null,
        status: String(payload.get("status") ?? "draft") as ProductStatus,
        is_customizable: payload.get("is_customizable") === "on",
      };
      if (productId === null) {
        return createAdminProduct(accessToken, body);
      }
      return updateAdminProduct(accessToken, productId, body);
    },
    onSuccess: (product) => {
      setError(null);
      setMessage("Сохранено.");
      void queryClient.invalidateQueries({ queryKey: ["admin-products"] });
      void queryClient.invalidateQueries({ queryKey: ["admin-product", product.id] });
      if (isNew) {
        navigate(`/admin/products/${product.id}`, { replace: true });
      }
    },
    onError: () => {
      setMessage(null);
      setError("Не удалось сохранить товар. Проверьте slug и обязательные поля.");
    },
  });

  const addVariantMutation = useMutation({
    mutationFn: (payload: FormData) => {
      if (!accessToken || productId === null) {
        throw new Error("Нет access-токена");
      }
      return createAdminVariant(accessToken, productId, {
        size_id: Number(payload.get("size_id")),
        material_id: Number(payload.get("material_id")),
        sku: String(payload.get("sku") ?? ""),
        is_primed: payload.get("is_primed") === "on",
        price: String(payload.get("price") ?? "0"),
        stock_qty: Number(payload.get("stock_qty") ?? 0),
        weight_g: payload.get("weight_g")
          ? Number(payload.get("weight_g"))
          : null,
      });
    },
    onSuccess: (product) => {
      setMessage("Вариант добавлен.");
      setError(null);
      queryClient.setQueryData(["admin-product", productId], product);
      void queryClient.invalidateQueries({ queryKey: ["admin-products"] });
    },
    onError: () => {
      setMessage(null);
      setError("Не удалось добавить вариант. Проверьте SKU и комбинацию.");
    },
  });

  if (!accessToken) {
    return <p className="text-red-700">Нет доступа.</p>;
  }

  if (!isNew && productQuery.isLoading) {
    return <p className="text-muted">Загрузка товара…</p>;
  }

  if (!isNew && (productQuery.isError || !productQuery.data)) {
    return <p className="text-red-700">Не удалось загрузить товар.</p>;
  }

  const product = productQuery.data;

  function submitProduct(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    saveMutation.mutate(new FormData(event.currentTarget));
  }

  function submitVariant(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    addVariantMutation.mutate(new FormData(event.currentTarget));
    event.currentTarget.reset();
  }

  return (
    <div className="space-y-8">
      <header className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-4xl font-semibold text-ink">
            {isNew ? "Новый товар" : "Редактирование товара"}
          </h1>
          <p className="mt-3 text-muted">
            {isNew
              ? "Сначала сохраните карточку, затем добавьте варианты."
              : `ID ${product?.id} · ${product?.slug}`}
          </p>
        </div>
        <Link to="/admin/products" className="button-secondary">
          К списку товаров
        </Link>
      </header>

      <form
        key={product?.id ?? "new"}
        className="space-y-5 border border-line bg-panel p-6"
        onSubmit={submitProduct}
      >
        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <label className="label" htmlFor="title">
              Название
            </label>
            <input
              id="title"
              name="title"
              className="input"
              defaultValue={product?.title ?? ""}
              required
            />
          </div>
          <div>
            <label className="label" htmlFor="slug">
              Slug
            </label>
            <input
              id="slug"
              name="slug"
              className="input"
              defaultValue={product?.slug ?? ""}
              required
            />
          </div>
          <div>
            <label className="label" htmlFor="universe_id">
              Вселенная
            </label>
            <select
              id="universe_id"
              name="universe_id"
              className="input"
              defaultValue={product?.universe.id ?? ""}
              required
            >
              <option value="" disabled>
                Выберите
              </option>
              {filtersQuery.data?.universes.map((universe) => (
                <option key={universe.id} value={universe.id}>
                  {universe.name}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="label" htmlFor="category_id">
              Категория
            </label>
            <select
              id="category_id"
              name="category_id"
              className="input"
              defaultValue={product?.category.id ?? ""}
              required
            >
              <option value="" disabled>
                Выберите
              </option>
              {filtersQuery.data?.categories.map((category) => (
                <option key={category.id} value={category.id}>
                  {category.name}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="label" htmlFor="sculptor">
              Скульптор
            </label>
            <input
              id="sculptor"
              name="sculptor"
              className="input"
              defaultValue={product?.sculptor ?? ""}
            />
          </div>
          <div>
            <label className="label" htmlFor="status">
              Статус
            </label>
            <select
              id="status"
              name="status"
              className="input"
              defaultValue={product?.status ?? "draft"}
            >
              <option value="draft">Черновик</option>
              <option value="active">Активен</option>
              <option value="archived">Архив</option>
            </select>
          </div>
        </div>

        <div>
          <label className="label" htmlFor="description">
            Описание
          </label>
          <textarea
            id="description"
            name="description"
            className="input min-h-24 py-2"
            defaultValue={product?.description ?? ""}
          />
        </div>

        <label className="flex items-center gap-3 text-sm text-ink">
          <input
            type="checkbox"
            name="is_customizable"
            defaultChecked={product?.is_customizable ?? false}
          />
          Можно заказать кастомную версию
        </label>

        <button type="submit" className="button-primary" disabled={saveMutation.isPending}>
          {saveMutation.isPending ? "Сохраняем…" : "Сохранить товар"}
        </button>
      </form>

      {!isNew && product && (
        <section className="border border-line bg-panel p-6">
          <h2 className="text-2xl font-semibold text-ink">Варианты</h2>
          {product.variants.length === 0 && (
            <p className="mt-3 text-muted">Вариантов пока нет.</p>
          )}
          <div className="mt-4">
            {product.variants.map((variant) => (
              <VariantRow
                key={variant.id}
                variant={variant}
                token={accessToken}
                productId={product.id}
                onUpdated={(updated) => {
                  queryClient.setQueryData(["admin-product", product.id], updated);
                  void queryClient.invalidateQueries({ queryKey: ["admin-products"] });
                }}
              />
            ))}
          </div>

          <form className="mt-6 grid gap-4 sm:grid-cols-3" onSubmit={submitVariant}>
            <div>
              <label className="label" htmlFor="size_id">
                Размер
              </label>
              <select id="size_id" name="size_id" className="input" required>
                <option value="">Выберите</option>
                {filtersQuery.data?.sizes.map((size) => (
                  <option key={size.id} value={size.id}>
                    {size.name}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="label" htmlFor="material_id">
                Материал
              </label>
              <select id="material_id" name="material_id" className="input" required>
                <option value="">Выберите</option>
                {filtersQuery.data?.materials.map((material) => (
                  <option key={material.id} value={material.id}>
                    {material.name}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="label" htmlFor="sku">
                SKU
              </label>
              <input id="sku" name="sku" className="input" required />
            </div>
            <div>
              <label className="label" htmlFor="price">
                Цена
              </label>
              <input id="price" name="price" className="input" defaultValue="0" required />
            </div>
            <div>
              <label className="label" htmlFor="stock_qty">
                Остаток
              </label>
              <input
                id="stock_qty"
                name="stock_qty"
                className="input"
                type="number"
                min={0}
                defaultValue={0}
                required
              />
            </div>
            <div>
              <label className="label" htmlFor="weight_g">
                Вес, г
              </label>
              <input id="weight_g" name="weight_g" className="input" type="number" min={1} />
            </div>
            <label className="flex items-center gap-3 text-sm text-ink">
              <input type="checkbox" name="is_primed" />
              Грунт
            </label>
            <button
              type="submit"
              className="button-primary"
              disabled={addVariantMutation.isPending}
            >
              Добавить вариант
            </button>
          </form>
        </section>
      )}

      {message && <p className="text-sm text-green-800">{message}</p>}
      {error && <p className="text-sm text-red-700">{error}</p>}
    </div>
  );
}
