import { describe, expect, it } from "vitest";
import { dailyCounts, dayHeading, estimateRunOut, isPersonalBest, pickTimerTarget } from "../src/lib/insights";
import { flavourFamily } from "../src/lib/coffeePalette";
import { formatBrewRatio, formatNumber } from "../src/lib/calculations";
import type { Extraction } from "../src/lib/types";

const now = new Date(2026, 11, 29, 9, 0);
const at = (daysAgo: number, hour = 8) => new Date(2026, 11, 29 - daysAgo, hour).toISOString();
const shot = (over: Record<string, unknown>) =>
  ({
    extracted_at: at(0),
    coffee_bag_id: "bag",
    dose_g: 18,
    duration_s: 28,
    method: "espresso",
    timer_convention: "pump_start",
    is_reference: false,
    tasting: null,
    ...over,
  }) as unknown as Extraction;

describe("dailyCounts", () => {
  it("groups by local calendar day and ends today", () => {
    const days = dailyCounts([shot({}), shot({}), shot({ extracted_at: at(6, 23) }), shot({ extracted_at: at(7) })], now);
    expect(days.map((d) => d.count)).toEqual([1, 0, 0, 0, 0, 0, 2]);
  });
});

describe("estimateRunOut", () => {
  const three = [shot({}), shot({ extracted_at: at(1) }), shot({ extracted_at: at(2) })];

  it("projects the recent pace of this bag", () => {
    expect(estimateRunOut(three, "bag", 90, now)?.daysLeft).toBe(5);
    expect(estimateRunOut(three, "bag", 90, now)?.date.getDate()).toBe(3);
  });

  it("stays silent when the data is too thin", () => {
    expect(estimateRunOut(three.slice(0, 2), "bag", 90, now)).toBeNull();
    expect(estimateRunOut([shot({}), shot({}), shot({})], "bag", 90, now)).toBeNull();
    expect(estimateRunOut(three.map((s) => ({ ...s, dose_g: null })), "bag", 90, now)).toBeNull();
    expect(estimateRunOut(three, "other", 90, now)).toBeNull();
    expect(estimateRunOut(three, "bag", 0, now)).toBeNull();
    expect(estimateRunOut(three, null, 90, now)).toBeNull();
  });
});

describe("pickTimerTarget", () => {
  it("prefers the reference, then the best rated, then the latest shot", () => {
    const last = shot({ duration_s: 31 });
    const best = shot({ extracted_at: at(3), duration_s: 27, tasting: { overall_rating: 9 } });
    const ref = shot({ extracted_at: at(9), duration_s: 29, is_reference: true });
    expect(pickTimerTarget([last, best, ref], "espresso", "pump_start")).toEqual({ seconds: 29, kind: "reference" });
    expect(pickTimerTarget([last, best], "espresso", "pump_start")).toEqual({ seconds: 27, kind: "best" });
    expect(pickTimerTarget([last], "espresso", "pump_start")).toEqual({ seconds: 31, kind: "last" });
  });

  it("never compares another method, another timing convention or a missing duration", () => {
    expect(pickTimerTarget([shot({})], "v60", "pump_start")).toBeNull();
    expect(pickTimerTarget([shot({})], "espresso", "first_drop")).toBeNull();
    expect(pickTimerTarget([shot({ duration_s: null })], "espresso", "pump_start")).toBeNull();
  });
});

describe("small helpers", () => {
  it("only calls a record a record when an earlier rating exists", () => {
    expect(isPersonalBest(9, 8.5)).toBe(true);
    expect(isPersonalBest(8.5, 8.5)).toBe(false);
    expect(isPersonalBest(9, null)).toBe(false);
    expect(isPersonalBest(null, 8)).toBe(false);
  });

  it("names days", () => {
    expect(dayHeading(at(0), now, "fr")).toBe("Aujourd'hui");
    expect(dayHeading(at(1, 23), now, "en")).toBe("Yesterday");
    expect(dayHeading(at(4), now, "fr")).toBe("vendredi 25 décembre");
  });

  it("formats decimals for the language", () => {
    expect(formatNumber(18.5, "fr")).toBe("18,5");
    expect(formatNumber(18.5, "en")).toBe("18.5");
    expect(formatNumber(null, "fr")).toBe("—");
    expect(formatBrewRatio(2.1, "fr")).toBe("1:2,1");
    expect(formatBrewRatio(2.1)).toBe("1:2.1");
  });

  it("colours a coffee from its notes, with a stable fallback", () => {
    expect(flavourFamily("a", ["Bergamote", "Jasmin"])).toBe("citrus");
    expect(flavourFamily("a", ["Pêche"])).toBe("tropical");
    expect(flavourFamily("abc", [])).toBe(flavourFamily("abc", null));
  });
});
