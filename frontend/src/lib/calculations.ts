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

export function formatBrewRatio(ratio: number | null | undefined): string {
  if (ratio == null || !Number.isFinite(ratio) || ratio <= 0) return "—";
  const rounded = Number.isInteger(ratio) ? ratio.toFixed(0) : ratio.toFixed(1).replace(/\.0$/, "");
  return `1:${rounded}`;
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
