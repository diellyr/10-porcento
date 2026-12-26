import { describe, expect, it } from "vitest";
import { formatPercent, formatShare, pctChange } from "@/lib/format";
describe("percentuais", () => {
  it("formata com vírgula e sinal", () => {
    expect(formatPercent(42.17)).toBe("42,2%");
    expect([0.4217, 0.0005, 0.0004, 0].map(formatShare)).toEqual(["42,2%", "0,1%", "<0,1%", "0,0%"]);
    expect(formatPercent(5.25, { signed: true })).toBe("+5,3%");
    expect(formatPercent(-3.04, { signed: true })).toBe("-3,0%");
  });
  it("variação % só com base válida", () => {
    expect(pctChange(100, 110)).toBeCloseTo(10);
    expect(pctChange(200, 100)).toBeCloseTo(-50);
    expect(pctChange(0, 10)).toBeNull();
    expect(pctChange(null, 10)).toBeNull();
  });
});
