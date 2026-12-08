/**
 * Форматирование цены для витрины.
 *
 * В БД цена хранится в `Numeric(12, 2)` (`backend/app/db/models/catalog.py`),
 * в JSON приходит числом, но в старых ответах и фикстурах встречается строкой.
 * Всё, что не приводится к конечному числу, отдаём плейсхолдером: карточка
 * товара не должна менять высоту из-за пустой цены.
 */

export type PriceValue = number | string | null | undefined;

/** Что показываем вместо цены, если значение пустое или битое. */
export const PRICE_PLACEHOLDER = "—";

const NON_BREAKING_SPACE = "\u00A0";
const RUBLE_SIGN = "₽";
const MINUS_SIGN = "\u2212";

const wholeAmount = new Intl.NumberFormat("ru-RU", {
  minimumFractionDigits: 0,
  maximumFractionDigits: 0,
});

const centsAmount = new Intl.NumberFormat("ru-RU", {
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
});

/** Строку вида «12 900,50» превращаем в число, всё остальное — в `null`. */
function toAmount(value: PriceValue): number | null {
  if (typeof value === "number") {
    return Number.isFinite(value) ? value : null;
  }

  if (typeof value === "string") {
    const normalized = value.replace(/[\s\u00A0]/g, "").replace(",", ".");
    if (normalized === "") {
      return null;
    }

    const parsed = Number(normalized);
    return Number.isFinite(parsed) ? parsed : null;
  }

  return null;
}

function roundToCents(amount: number): number {
  return Math.round(amount * 100) / 100;
}

/**
 * `12900` → `12 900 ₽`, `12900.5` → `12 900,50 ₽`, `null` → `—`.
 *
 * Копейки печатаются только когда они есть, иначе цена выглядит как «12 900,00 ₽»
 * и это лишний шум в карточке.
 */
export function formatPrice(value: PriceValue): string {
  const amount = toAmount(value);
  if (amount === null) {
    return PRICE_PLACEHOLDER;
  }

  const rounded = roundToCents(amount);
  const formatter = Number.isInteger(rounded) ? wholeAmount : centsAmount;
  const sign = rounded < 0 ? MINUS_SIGN : "";

  return `${sign}${formatter.format(Math.abs(rounded))}${NON_BREAKING_SPACE}${RUBLE_SIGN}`;
}
