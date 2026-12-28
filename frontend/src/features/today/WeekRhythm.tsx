import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { formatNumber } from "@/lib/calculations";
import { dailyCounts } from "@/lib/insights";
import { countLabel } from "@/lib/plural";
import { useI18n } from "@/i18n";
import type { DashboardToday } from "@/lib/types";
import { Card, Stat } from "@/components/ui/Primitives";

const MAX_BEANS = 5;

function Bean({ delay }: { delay: number }) {
  return (
    <svg
      aria-hidden="true"
      viewBox="0 0 24 18"
      className="bean-drop w-6 h-[18px]"
      style={{ animationDelay: `${delay}ms` }}
    >
      <ellipse cx="12" cy="9" rx="11" ry="7.6" fill="var(--accent-warm)" />
      <path
        d="M2.5 10.5C7 6 10 12.5 14 9.5S20 6 21.5 7.5"
        fill="none"
        stroke="var(--bg-surface)"
        strokeWidth="1.8"
        strokeLinecap="round"
      />
    </svg>
  );
}

/** Shared by the week view and the run-out estimate, so the home page asks once. */
export function useRecentShots(enabled: boolean) {
  return useQuery({
    queryKey: ["extractions", "recent"],
    queryFn: () => api.listExtractions({ limit: 200 }),
    enabled,
  });
}

/** One bean per cup, for the last seven days. */
export function WeekRhythm({ progress }: { progress: DashboardToday["progress"] }) {
  const { locale } = useI18n();
  const isFr = locale !== "en";
  const { data: shots } = useRecentShots(true);
  const days = dailyCounts(shots ?? [], new Date());
  const total = days.reduce((sum, d) => sum + d.count, 0);
  const intl = locale === "en" ? "en-US" : "fr-FR";
  const cups = (n: number) => countLabel(isFr, n, ["café", "cafés"], ["cup", "cups"]);

  return (
    <Card className="flex flex-col gap-5">
      <div className="flex items-baseline justify-between gap-3">
        <h2 className="font-editorial text-xl font-semibold">{isFr ? "Vos 7 derniers jours" : "Your last 7 days"}</h2>
        {shots && <span className="text-sm font-semibold font-telemetry">{cups(total)}</span>}
      </div>

      <ol className="grid grid-cols-7 items-end min-h-32">
        {days.map((day, i) => {
          const isToday = i === days.length - 1;
          return (
            <li key={day.date.toISOString()} className="flex flex-col items-center gap-2">
              <span className="sr-only">
                {day.date.toLocaleDateString(intl, { weekday: "long" })} : {cups(day.count)}
              </span>
              <span aria-hidden="true" className="flex flex-col-reverse items-center gap-0.5">
                {day.count === 0 ? (
                  <span className="w-1.5 h-1.5 mb-1 rounded-full bg-[var(--border-strong)]" />
                ) : (
                  Array.from({ length: Math.min(day.count, MAX_BEANS) }, (_, n) => (
                    <Bean key={n} delay={i * 45 + n * 70} />
                  ))
                )}
                {day.count > MAX_BEANS && (
                  <span className="text-xs font-semibold font-telemetry">+{day.count - MAX_BEANS}</span>
                )}
              </span>
              <span
                aria-hidden="true"
                className={`text-xs size-7 grid place-items-center rounded-full ${isToday ? "font-bold" : ""}`}
                style={
                  isToday
                    ? { backgroundColor: "var(--accent-primary)", color: "var(--accent-primary-fg)" }
                    : { color: "var(--text-secondary)" }
                }
              >
                {day.date.toLocaleDateString(intl, { weekday: "narrow" })}
              </span>
            </li>
          );
        })}
      </ol>

      <div className="grid grid-cols-3 gap-3 pt-4 mt-auto border-t">
        <Stat label={isFr ? "En tout" : "All time"} value={formatNumber(progress.total_extractions, locale)} />
        <Stat label={isFr ? "Cafés goûtés" : "Coffees"} value={formatNumber(progress.total_coffees, locale)} />
        <Stat
          label={isFr ? "Note moyenne" : "Average"}
          value={progress.avg_rating_overall != null ? `${formatNumber(progress.avg_rating_overall, locale)}/10` : "—"}
        />
      </div>
    </Card>
  );
}
