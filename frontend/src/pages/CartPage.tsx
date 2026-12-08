import { Link } from "react-router-dom";

export function CartPage() {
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
