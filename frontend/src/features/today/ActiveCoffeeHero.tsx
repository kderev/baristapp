import type { CSSProperties } from "react";
import { Link, useNavigate } from "react-router-dom";
import { CalendarClock, Play, Zap } from "lucide-react";
import { formatCurrency, formatNumber } from "@/lib/calculations";
import { coffeePalette } from "@/lib/coffeePalette";
import { estimateRunOut } from "@/lib/insights";
import type { ActiveCoffeeSummary } from "@/lib/types";
import { useI18n } from "@/i18n";
import { CoffeeCover } from "@/components/coffee/CoffeeCover";
import { FreshnessBadge } from "@/components/coffee/FreshnessBadge";
import { useRecentShots } from "./WeekRhythm";

const LOW_STOCK_DAYS = 5;

export function ActiveCoffeeHero({
  coffee,
  onQuickLog,
}: {
  coffee: ActiveCoffeeSummary;
  onQuickLog: () => void;
}) {
  const { locale, t } = useI18n();
  const isFr = locale !== "en";
  const navigate = useNavigate();
  const { data: shots } = useRecentShots(true);
  const palette = coffeePalette(coffee.coffee_id, coffee.advertised_notes);
  const runOut = estimateRunOut(shots ?? [], coffee.active_bag_id, coffee.remaining_weight_g, new Date());
  const share =
    coffee.remaining_weight_g != null && coffee.initial_weight_g != null && coffee.initial_weight_g > 0
      ? Math.max(0, Math.min(1, coffee.remaining_weight_g / coffee.initial_weight_g))
      : null;
  const cups = coffee.estimated_remaining_shots;
  const low = runOut != null && runOut.daysLeft <= LOW_STOCK_DAYS;
  const runOutDate = runOut?.date.toLocaleDateString(isFr ? "fr-FR" : "en-US", { day: "numeric", month: "long" });

  return (
    <section
      className="relative isolate rounded-[1.75rem] overflow-hidden text-[#FAF5EE]"
      style={{ backgroundColor: palette.base, boxShadow: `0 26px 48px -26px ${palette.base}` }}
    >
      <CoffeeCover
        coffeeId={coffee.coffee_id}
        notes={coffee.advertised_notes}
        photoId={coffee.photo_id}
        className="absolute inset-0 -z-10 w-full h-full"
      />
      <div className="cover-scrim absolute inset-0 -z-10" style={{ "--scrim": palette.base } as CSSProperties} />

      <div className="flex flex-col gap-6 p-6 sm:p-8 min-h-[25rem] sm:min-h-[22rem]">
        <div className="mt-auto max-w-xl">
          <p className="text-sm font-semibold" style={{ color: palette.glow }}>
            {t("today.activeCoffee")}
          </p>
          <Link to={`/coffees/${coffee.coffee_id}`} className="block mt-1.5">
            <h2 className="font-editorial text-[2.4rem] sm:text-5xl leading-[1.04] font-medium tracking-[-0.03em]">
              {coffee.name}
            </h2>
          </Link>
          {(coffee.roaster || coffee.origin_country) && (
            <p className="text-base mt-2 text-[#FAF5EE]/80">
              {[coffee.roaster, coffee.origin_country].filter(Boolean).join(" · ")}
            </p>
          )}
          <div className="mt-3 flex flex-wrap items-center gap-x-4 gap-y-1.5 text-sm">
            {coffee.days_since_roast != null && <FreshnessBadge days={coffee.days_since_roast} variant="hero" />}
            {coffee.estimated_cup_cost != null && (
              <span className="font-telemetry">
                {formatCurrency(coffee.estimated_cup_cost, coffee.bag_currency || "EUR", locale)}{" "}
                {isFr ? "la tasse" : "per cup"}
              </span>
            )}
          </div>
        </div>

        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-5">
          {coffee.remaining_weight_g != null && (
            <div className="flex items-center gap-4">
              {share != null && (
                <span aria-hidden="true" className="relative size-[4.5rem] shrink-0 grid place-items-center">
                  <svg viewBox="0 0 72 72" className="absolute inset-0 -rotate-90">
                    <circle cx="36" cy="36" r="31" fill="none" stroke="rgba(255,255,255,0.18)" strokeWidth="6" />
                    {share > 0 && (
                      <circle
                        cx="36"
                        cy="36"
                        r="31"
                        fill="none"
                        stroke={palette.glow}
                        strokeWidth="6"
                        strokeLinecap="round"
                        pathLength={100}
                        strokeDasharray={`${share * 100} 100`}
                        className="ring-draw"
                      />
                    )}
                  </svg>
                  <span className="relative text-base font-bold font-telemetry">{Math.round(share * 100)}%</span>
                </span>
              )}
              <div className="text-sm leading-snug font-telemetry">
                {cups != null && (
                  <p className="text-lg font-semibold">{t("today.remainingShots", { shots: cups })}</p>
                )}
                <p className="text-[#FAF5EE]/80">
                  {t("today.remainingStock", { grams: formatNumber(coffee.remaining_weight_g, locale) })}
                </p>
                {runOut && (
                  <p
                    className="mt-1 flex items-center gap-1.5"
                    style={{ color: low ? palette.glow : "rgba(250, 245, 238, 0.8)", fontWeight: low ? 600 : 400 }}
                  >
                    <CalendarClock className="w-4 h-4 shrink-0" />
                    {low
                      ? isFr
                        ? `À racheter, fini vers le ${runOutDate}`
                        : `Time to restock, empty around ${runOutDate}`
                      : isFr
                        ? `À votre rythme, fini vers le ${runOutDate}`
                        : `At your pace, empty around ${runOutDate}`}
                  </p>
                )}
              </div>
            </div>
          )}

          <div className="flex items-center gap-2 sm:ml-auto shrink-0 max-sm:*:flex-1">
            <button
              type="button"
              onClick={onQuickLog}
              className="inline-flex items-center justify-center gap-1.5 rounded-full px-3 sm:px-5 min-h-12 text-sm font-semibold whitespace-nowrap cursor-pointer active:scale-[0.97] bg-white/12 hover:bg-white/20 border border-white/25"
            >
              <Zap className="max-sm:hidden w-4 h-4" style={{ color: palette.glow }} />
              {t("quickLog.title")}
            </button>
            <button
              type="button"
              onClick={() => navigate(`/extract?coffee=${coffee.coffee_id}`)}
              className="inline-flex items-center justify-center gap-2 rounded-full px-3 sm:px-6 min-h-12 text-sm font-semibold whitespace-nowrap cursor-pointer active:scale-[0.97] hover:opacity-90 bg-[#FAF5EE]"
              style={{ color: palette.base }}
            >
              <Play className="max-sm:hidden w-3.5 h-3.5 fill-current" />
              {t("coffees.brewThisCoffee")}
            </button>
          </div>
        </div>
      </div>
    </section>
  );
}
