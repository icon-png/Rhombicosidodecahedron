import { formatPrice } from "../lib/format";

const placeholders = [
  {
    title: "Артас: Король-лич",
    universe: "Warcraft",
    detail: "1/8, смола, грунт",
    price: 12900,
  },
  {
    title: "Наруто Узумаки",
    universe: "Наруто",
    detail: "1/8, смола",
    price: 9900,
  },
  {
    title: "Дарт Вейдер",
    universe: "Звёздные войны",
    detail: "1/6, смола, грунт",
    price: 14900,
  },
  {
    title: "Кибер-самурай",
    universe: "Оригинальные",
    detail: "1/8, смола, грунт",
    price: 13900,
  },
];

export function CatalogPage() {
  return (
    <div>
      <header className="max-w-2xl">
        <h1 className="text-4xl font-semibold text-ink">Каталог</h1>
        <p className="mt-3 text-muted">Примеры карточек.</p>
      </header>

      <div className="mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {placeholders.map((item) => (
          <article
            key={item.title}
            className="flex min-h-48 flex-col border border-line bg-panel p-5"
          >
            <div className="text-xs text-accent">{item.universe}</div>
            <h2 className="mt-2 text-xl font-semibold text-ink">{item.title}</h2>
            <p className="mt-2 text-sm text-muted">{item.detail}</p>
            <div className="mt-auto pt-6 font-display text-xl font-semibold text-ink">
              {formatPrice(item.price)}
            </div>
          </article>
        ))}
      </div>
    </div>
  );
}
