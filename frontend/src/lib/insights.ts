/** Figures derived only from the user's own shots. Each one returns null when the data is too thin. */
import type { BrewMethod, Extraction, TimerConvention } from "@/lib/types";

const DAY_MS = 86_400_000;

export function startOfDay(date: Date): Date {
  return new Date(date.getFullYear(), date.getMonth(), date.getDate());
}

/** Calendar days between two dates, unaffected by daylight saving changes. */
export function calendarDaysBetween(from: Date, to: Date): number {
  const utc = (d: Date) => Date.UTC(d.getFullYear(), d.getMonth(), d.getDate());
  return Math.round((utc(to) - utc(from)) / DAY_MS);
}

export interface DayCount {
  date: Date;
  count: number;
}

export function dailyCounts(shots: Pick<Extraction, "extracted_at">[], now: Date, days = 7): DayCount[] {
  const result = Array.from({ length: days }, (_, i) => ({
    date: new Date(now.getFullYear(), now.getMonth(), now.getDate() - (days - 1 - i)),
    count: 0,
  }));
  for (const shot of shots) {
    const age = calendarDaysBetween(new Date(shot.extracted_at), now);
    if (age >= 0 && age < days) result[days - 1 - age].count += 1;
  }
  return result;
}

export interface RunOut {
  daysLeft: number;
  date: Date;
}

/**
 * When the bag will be empty at the pace of the last 14 days.
 * Needs three weighed shots from this bag, spread over at least three calendar days.
 */
export function estimateRunOut(
  shots: Pick<Extraction, "extracted_at" | "dose_g" | "coffee_bag_id">[],
  bagId: string | null | undefined,
  remainingG: number | null | undefined,
  now: Date
): RunOut | null {
  if (!bagId || remainingG == null || !Number.isFinite(remainingG) || remainingG <= 0) return null;
  const used = shots
    .filter((s) => s.coffee_bag_id === bagId && s.dose_g != null && s.dose_g > 0)
    .map((s) => ({ dose: s.dose_g as number, age: calendarDaysBetween(new Date(s.extracted_at), now) }))
    .filter((s) => s.age >= 0 && s.age < 14);
  if (used.length < 3) return null;
  const span = Math.max(...used.map((s) => s.age)) + 1;
  if (span < 3) return null;
  const perDay = used.reduce((sum, s) => sum + s.dose, 0) / span;
  const daysLeft = Math.floor(remainingG / perDay);
  return { daysLeft, date: new Date(now.getFullYear(), now.getMonth(), now.getDate() + daysLeft) };
}

export interface TimerTarget {
  seconds: number;
  kind: "reference" | "best" | "last";
}

/** A duration is only comparable when the method and the way of timing are the same. */
export function pickTimerTarget(
  shots: Extraction[],
  method: BrewMethod,
  convention: TimerConvention
): TimerTarget | null {
  const usable = shots
    .filter(
      (s) =>
        s.method === method && s.timer_convention === convention && s.duration_s != null && s.duration_s > 0
    )
    .sort((a, b) => Date.parse(b.extracted_at) - Date.parse(a.extracted_at));
  if (usable.length === 0) return null;
  const reference = usable.find((s) => s.is_reference);
  if (reference) return { seconds: reference.duration_s as number, kind: "reference" };
  const rated = usable.filter((s) => s.tasting?.overall_rating != null);
  if (rated.length > 0) {
    const best = rated.reduce((a, b) =>
      (b.tasting?.overall_rating ?? 0) > (a.tasting?.overall_rating ?? 0) ? b : a
    );
    return { seconds: best.duration_s as number, kind: "best" };
  }
  return { seconds: usable[0].duration_s as number, kind: "last" };
}

/** True when a rated cup beats every earlier rating of the same coffee. A first rating is not a record. */
export function isPersonalBest(rating: number | null | undefined, previousBest: number | null | undefined): boolean {
  return rating != null && previousBest != null && rating > previousBest;
}

export function dayHeading(iso: string, now: Date, locale: string): string {
  const date = new Date(iso);
  const age = calendarDaysBetween(date, now);
  if (age === 0) return locale === "en" ? "Today" : "Aujourd'hui";
  if (age === 1) return locale === "en" ? "Yesterday" : "Hier";
  return new Intl.DateTimeFormat(locale === "en" ? "en-US" : "fr-FR", {
    weekday: "long",
    day: "numeric",
    month: "long",
    ...(date.getFullYear() !== now.getFullYear() ? { year: "numeric" as const } : {}),
  }).format(date);
}
