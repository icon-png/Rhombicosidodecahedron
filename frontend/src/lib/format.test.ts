import { describe, expect, it } from "vitest";

import { formatPrice } from "./format";

describe("formatPrice", () => {
  it("formats a number as RUB", () => {
    expect(formatPrice(12900).replace(/\s/g, " ")).toBe("12 900 ₽");
  });

  it("accepts numeric strings", () => {
    expect(formatPrice("9900").replace(/\s/g, " ")).toBe("9 900 ₽");
  });
});
