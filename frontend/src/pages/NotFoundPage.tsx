import { Link } from "react-router-dom";

export function NotFoundPage() {
  return (
    <div className="mx-auto max-w-lg border border-line bg-panel p-10 text-center">
      <h1 className="text-3xl font-semibold text-ink">Страница не найдена</h1>
      <p className="mt-3 text-muted">Такого маршрута в приложении нет.</p>
      <Link to="/" className="button-primary mt-6">
        На главную
      </Link>
    </div>
  );
}
