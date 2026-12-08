import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";

import { adminPing } from "../api/endpoints/auth";
import { useAuth } from "../features/auth/useAuth";

export function AdminPage() {
  const { user, accessToken } = useAuth();

  const { data, error, isLoading } = useQuery({
    queryKey: ["admin-ping"],
    queryFn: () => {
      if (!accessToken) {
        throw new Error("Нет access-токена");
      }
      return adminPing(accessToken);
    },
    enabled: Boolean(accessToken) && user?.role === "admin",
  });

  return (
    <div className="space-y-8">
      <header>
        <h1 className="text-4xl font-semibold text-ink">Админка</h1>
        <p className="mt-3 text-muted">Доступно администраторам.</p>
      </header>

      <section className="border border-line bg-panel p-6">
        {isLoading && <p className="text-muted">Проверяем доступ…</p>}
        {error && <p className="text-red-700">Не удалось проверить доступ.</p>}
        {data && <p className="text-sm text-green-800">Доступ подтверждён.</p>}
      </section>

      <section className="border border-line bg-panel p-6">
        <h2 className="text-2xl font-semibold text-ink">Управление</h2>
        <Link to="/admin/products" className="button-secondary mt-4">
          Товары и варианты
        </Link>
      </section>
    </div>
  );
}
