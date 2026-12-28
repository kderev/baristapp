/**
 * Zero-safe specialty coffee calculations and background-safe timestamp timer math.
 */

export function computeBrewRatio(doseG: number | null | undefined, yieldG: number | null | undefined): number | null {
  if (doseG == null || yieldG == null || !Number.isFinite(doseG) || !Number.isFinite(yieldG)) {
    return null;
  }
  if (doseG <= 0 || yieldG <= 0) {
    return null;
  }
  return Math.round((yieldG / doseG) * 100) / 100;
}

/** Up to two decimals, with the decimal mark of the language. */
export function formatNumber(value: number | null | undefined, locale = "fr"): string {
  if (value == null || !Number.isFinite(value)) return "—";
  return new Intl.NumberFormat(locale === "en" ? "en-US" : "fr-FR", { maximumFractionDigits: 2 }).format(value);
}

export function formatBrewRatio(ratio: number | null | undefined, locale = "en"): string {
  if (ratio == null || !Number.isFinite(ratio) || ratio <= 0) return "—";
  const rounded = Number.isInteger(ratio) ? ratio.toFixed(0) : ratio.toFixed(1).replace(/\.0$/, "");
  return `1:${locale === "en" ? rounded : rounded.replace(".", ",")}`;
}

export function computeAvgFlowRate(yieldG: number | null | undefined, durationS: number | null | undefined): number | null {
  if (yieldG == null || durationS == null || !Number.isFinite(yieldG) || !Number.isFinite(durationS)) {
    return null;
  }
  if (yieldG <= 0 || durationS <= 0) {
    return null;
  }
  return Math.round((yieldG / durationS) * 100) / 100;
}

export function computeCupCost(
  doseG: number | null | undefined,
  bagPrice: number | null | undefined,
  bagInitialWeightG: number | null | undefined
): number | null {
  if (
    doseG == null ||
    bagPrice == null ||
    bagInitialWeightG == null ||
    !Number.isFinite(doseG) ||
    !Number.isFinite(bagPrice) ||
    !Number.isFinite(bagInitialWeightG) ||
    doseG <= 0 ||
    bagPrice < 0 ||
    bagInitialWeightG <= 0
  ) {
    return null;
  }
  return Math.round(((doseG / bagInitialWeightG) * bagPrice) * 100) / 100;
}

export function computePricePerKg(
  bagPrice: number | null | undefined,
  bagInitialWeightG: number | null | undefined
): number | null {
  if (
    bagPrice == null ||
    bagInitialWeightG == null ||
    !Number.isFinite(bagPrice) ||
    !Number.isFinite(bagInitialWeightG) ||
    bagPrice < 0 ||
    bagInitialWeightG <= 0
  ) {
    return null;
  }
  return Math.round(((bagPrice / bagInitialWeightG) * 1000) * 100) / 100;
}

export function formatCurrency(
  amount: number | null | undefined,
  currency = "EUR",
  locale = "fr"
): string {
  if (amount == null || !Number.isFinite(amount)) return "—";
  try {
    return new Intl.NumberFormat(locale === "en" ? "en-US" : "fr-FR", {
      style: "currency",
      currency: currency || "EUR",
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    }).format(amount);
  } catch {
    return `${amount.toFixed(2)} ${currency || "EUR"}`;
  }
}

export interface CoffeeBagPriceLike {
  price: number | null;
  currency: string;
  initial_weight_g: number | null;
  remaining_weight_g: number | null;
  status: string;
  created_at?: string;
}

export interface CoffeePricingSummary {
  bagPrice: number;
  bagWeightG: number | null;
  currency: string;
  pricePerKg: number | null;
  estCupCost18g: number | null;
  totalSpent: number;
  pricedBagCount: number;
}

export function getCoffeePricingSummary(
  bags: CoffeeBagPriceLike[] | null | undefined
): CoffeePricingSummary | null {
  if (!bags || bags.length === 0) return null;
  const priced = bags.filter((b) => b.price != null && Number.isFinite(b.price) && b.price >= 0);
  if (priced.length === 0) return null;

  const statusOrder: Record<string, number> = { active: 0, unopened: 1, finished: 2 };
  const sorted = [...priced].sort((a, b) => {
    const sa = statusOrder[a.status] ?? 3;
    const sb = statusOrder[b.status] ?? 3;
    if (sa !== sb) return sa - sb;
    const ta = a.created_at ? Date.parse(a.created_at) : 0;
    const tb = b.created_at ? Date.parse(b.created_at) : 0;
    return tb - ta;
  });

  const ref = sorted[0];
  const bagPrice = ref.price as number;
  const bagWeightG = ref.initial_weight_g && ref.initial_weight_g > 0 ? ref.initial_weight_g : null;
  const currency = ref.currency || "EUR";
  const pricePerKg = computePricePerKg(bagPrice, bagWeightG);
  const estCupCost18g = computeCupCost(18, bagPrice, bagWeightG);
  const totalSpent =
    Math.round(priced.reduce((sum, b) => sum + (b.price ?? 0), 0) * 100) / 100;

  return {
    bagPrice,
    bagWeightG,
    currency,
    pricePerKg,
    estCupCost18g,
    totalSpent,
    pricedBagCount: priced.length,
  };
}

export interface TimerState {
  accumulatedMs: number;
  startedAtMs: number | null;
}

/**
 * Compute elapsed milliseconds purely from timestamps so backgrounding iOS Safari never drifts.
 */
export function computeElapsedMs(state: TimerState, nowMs: number = Date.now()): number {
  const runningDelta = state.startedAtMs !== null ? Math.max(0, nowMs - state.startedAtMs) : 0;
  return Math.max(0, state.accumulatedMs + runningDelta);
}

export function formatTimerSeconds(elapsedMs: number): string {
  const safeMs = Number.isFinite(elapsedMs) ? Math.max(0, elapsedMs) : 0;
  const totalTenths = Math.floor(safeMs / 100);
  const tenths = totalTenths % 10;
  const totalSeconds = Math.floor(totalTenths / 10);
  const minutes = Math.floor(totalSeconds / 60);
  const seconds = totalSeconds % 60;
  if (minutes > 0) {
    return `${minutes}:${String(seconds).padStart(2, "0")}.${tenths}`;
  }
  return `${String(seconds).padStart(2, "0")}.${tenths}`;
}

export function elapsedMsToSeconds(elapsedMs: number): number {
  const safeMs = Number.isFinite(elapsedMs) ? Math.max(0, elapsedMs) : 0;
  return Math.floor(safeMs / 100) / 10;
}
