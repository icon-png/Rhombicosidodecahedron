import { describe, expect, it } from "vitest";

import { PRICE_PLACEHOLDER, formatPrice } from "./format";

/**
 * В ожиданиях намеренно зашиты `\u00A0` (неразрывный пробел) и `\u2212`
 * (типографский минус): именно так их печатает `Intl.NumberFormat("ru-RU")`,
 * и именно такие строки уходят в разметку.
 */
describe("formatPrice", () => {
  it("печатает целую цену без копеек", () => {
    expect(formatPrice(12900)).toBe("12\u00A0900\u00A0₽");
  });

  it("печатает нулевую цену", () => {
    expect(formatPrice(0)).toBe("0\u00A0₽");
  });

  it("добавляет копейки, только если они есть", () => {
    expect(formatPrice(12900.5)).toBe("12\u00A0900,50\u00A0₽");
  });

  it("разделяет группы разрядов", () => {
    expect(formatPrice(1234567)).toBe("1\u00A0234\u00A0567\u00A0₽");
  });

  it("округляет до копеек", () => {
    expect(formatPrice(999.999)).toBe("1\u00A0000\u00A0₽");
  });

  it("принимает цену строкой, как её отдаёт API", () => {
    expect(formatPrice("16900.00")).toBe("16\u00A0900\u00A0₽");
    expect(formatPrice(" 9 900,50 ")).toBe("9\u00A0900,50\u00A0₽");
  });

  it("ставит типографский минус у отрицательного значения", () => {
    expect(formatPrice(-1200)).toBe("\u22121\u00A0200\u00A0₽");
  });

  it("не печатает минус у значения, которое округляется в ноль", () => {
    expect(formatPrice(-0.001)).toBe("0\u00A0₽");
  });

  it.each([null, undefined, "", "   ", "не число", Number.NaN, Number.POSITIVE_INFINITY])(
    "отдаёт плейсхолдер для %s",
    (value) => {
      expect(formatPrice(value)).toBe(PRICE_PLACEHOLDER);
    },
  );
});
