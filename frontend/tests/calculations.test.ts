import { describe, expect, it } from "vitest";
import {
  computeAvgFlowRate,
  computeBrewRatio,
  computeCupCost,
  computeElapsedMs,
  computePricePerKg,
  elapsedMsToSeconds,
  formatBrewRatio,
  formatCurrency,
  formatTimerSeconds,
  getCoffeePricingSummary,
} from "../src/lib/calculations";

describe("brew calculations", () => {
  it("computes valid brew ratio and guards against zero or missing dose", () => {
    expect(computeBrewRatio(18, 36)).toBe(2);
    expect(formatBrewRatio(2)).toBe("1:2");
    expect(formatBrewRatio(2.25)).toBe("1:2.3");
    expect(computeBrewRatio(0, 36)).toBeNull();
    expect(computeBrewRatio(-5, 36)).toBeNull();
    expect(computeBrewRatio(18, 0)).toBeNull();
    expect(computeBrewRatio(null, 36)).toBeNull();
    expect(formatBrewRatio(null)).toBe("—");
  });

  it("computes zero-safe flow rate, cup cost, price/kg, and per-coffee pricing summary", () => {
    expect(computeAvgFlowRate(36, 27)).toBe(1.33);
    expect(computeAvgFlowRate(36, 0)).toBeNull();
    expect(computeCupCost(18, 14, 250)).toBe(1.01);
    expect(computeCupCost(18, 14, 0)).toBeNull();
    expect(computeCupCost(0, 14, 250)).toBeNull();
    expect(computeCupCost(Number.NaN, 14, 250)).toBeNull();
    expect(computeCupCost(18, Number.POSITIVE_INFINITY, 250)).toBeNull();
    expect(computePricePerKg(15.5, 250)).toBe(62);
    expect(computePricePerKg(15.5, 0)).toBeNull();
    expect(formatCurrency(null, "EUR", "fr")).toBe("—");
    expect(formatCurrency(15.5, "EUR", "en")).toContain("15.50");
    expect(formatTimerSeconds(Number.NaN)).toBe("00.0");
    expect(elapsedMsToSeconds(Number.NaN)).toBe(0);

    const summary = getCoffeePricingSummary([
      {
        price: 14,
        currency: "EUR",
        initial_weight_g: 250,
        remaining_weight_g: 0,
        status: "finished",
        created_at: "2026-10-01T10:00:00Z",
      },
      {
        price: 16.5,
        currency: "EUR",
        initial_weight_g: 250,
        remaining_weight_g: 180,
        status: "active",
        created_at: "2026-11-01T10:00:00Z",
      },
    ]);
    expect(summary).toEqual({
      bagPrice: 16.5,
      bagWeightG: 250,
      currency: "EUR",
      pricePerKg: 66,
      estCupCost18g: 1.19,
      totalSpent: 30.5,
      pricedBagCount: 2,
    });
    expect(getCoffeePricingSummary([])).toBeNull();
  });

  it("recomputes stopwatch duration accurately from timestamps across backgrounding", () => {
    const t0 = 1_000_000;
    // Simulate timer running for 27.4 seconds while browser tab was suspended in background
    const elapsed = computeElapsedMs({ accumulatedMs: 0, startedAtMs: t0 }, t0 + 27_400);
    expect(elapsed).toBe(27_400);
    expect(formatTimerSeconds(elapsed)).toBe("27.4");
    expect(elapsedMsToSeconds(elapsed)).toBe(27.4);

    // Pause after 10s, resume later for 15.5s -> total 25.5s
    const paused = { accumulatedMs: 10_000, startedAtMs: null };
    expect(computeElapsedMs(paused, t0 + 99_000)).toBe(10_000);
    const resumed = { accumulatedMs: 10_000, startedAtMs: t0 + 50_000 };
    expect(computeElapsedMs(resumed, t0 + 65_500)).toBe(25_500);
    expect(formatTimerSeconds(72_300)).toBe("1:12.3");
  });
});
