import { Link } from "react-router-dom";

export function HomePage() {
  return (
    <div className="space-y-12">
      <section className="border-b border-line pb-12">
        <h1 className="max-w-3xl text-5xl font-semibold leading-tight tracking-tight text-ink sm:text-6xl">
          Ромбоикосододекаэдр
        </h1>
        <p className="mt-6 max-w-2xl text-lg leading-8 text-muted">
          Коллекционные и кастомные 3D-фигурки по играм, аниме и кино.
        </p>
        <div className="mt-8 flex flex-wrap gap-3">
          <Link to="/catalog" className="button-primary">
            Открыть каталог
          </Link>
          <Link to="/register" className="button-secondary">
            Создать аккаунт
          </Link>
        </div>
      </section>

      <section className="grid gap-8 md:grid-cols-3">
        <article className="border-t border-line pt-5">
          <h2 className="text-lg font-semibold text-ink">Каталог</h2>
          <p className="mt-3 text-sm leading-6 text-muted">
            Вселенные, категории, материалы, размеры, цена и наличие.
          </p>
        </article>
        <article className="border-t border-line pt-5">
          <h2 className="text-lg font-semibold text-ink">Заказ</h2>
          <p className="mt-3 text-sm leading-6 text-muted">
            Оформление заказа, оплата и история статусов.
          </p>
        </article>
        <article className="border-t border-line pt-5">
          <h2 className="text-lg font-semibold text-ink">Кастом</h2>
          <p className="mt-3 text-sm leading-6 text-muted">
            Заявка по 3D-модели, оценка менеджера и производство.
          </p>
        </article>
      </section>
    </div>
  );
}
