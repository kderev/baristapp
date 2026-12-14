import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Link, useNavigate } from "react-router-dom";
import {
  ArrowRight,
  ArrowUpRight,
  Award,
  Coffee,
  Globe,
  GraduationCap,
  Play,
  Plus,
  Sparkles,
  Star,
  Timer,
  Wallet,
  Wrench,
  Zap,
} from "lucide-react";
import { api, getUploadUrl } from "@/lib/api";
import { formatBrewRatio, formatCurrency } from "@/lib/calculations";
import { useI18n } from "@/i18n";
import type { Extraction } from "@/lib/types";
import { Badge, Button, Card, EmptyState, Skeleton } from "@/components/ui/Primitives";
import { RecommendationCard } from "@/components/recommendations/RecommendationCard";
import { FreshnessBadge } from "@/components/coffee/FreshnessBadge";
import { QuickLogDrawer } from "./QuickLogDrawer";

function ExtractionSummaryBlock({
  title,
  extraction,
  badgeTone = "neutral",
}: {
  title: string;
  extraction: Extraction;
  badgeTone?: "neutral" | "olive" | "warm";
}) {
  const { t } = useI18n();
  const metrics = [
    {
      label: t("extractions.fields.dose").split(" ")[0],
      value: extraction.dose_g != null ? `${extraction.dose_g}g` : "—",
    },
    {
      label: t("extractions.fields.yield").split(" ")[0],
      value: extraction.yield_g != null ? `${extraction.yield_g}g` : "—",
    },
    {
      label: t("extractions.fields.duration").split(" ")[0],
      value: extraction.duration_s != null ? `${extraction.duration_s}s` : "—",
    },
    {
      label: t("extractions.computed.ratio"),
      value: formatBrewRatio(extraction.brew_ratio),
    },
  ];

  return (
    <Card className="flex flex-col justify-between gap-4">
      <div className="flex items-center justify-between gap-2">
        <span className="eyebrow">{title}</span>
        {extraction.tasting?.overall_rating != null && (
          <Badge tone={badgeTone}>
            <Star className="w-3 h-3 fill-current" />
            <span className="font-telemetry">{extraction.tasting.overall_rating.toFixed(1)}/10</span>
          </Badge>
        )}
      </div>

      {/* Open hairline-divided editorial telemetry strip (no nested grey boxes) */}
      <div
        className="grid grid-cols-4 divide-x py-1"
        style={{ borderColor: "var(--border-subtle)" }}
      >
        {metrics.map((m) => (
          <div key={m.label} className="px-2 first:pl-0 last:pr-0" style={{ borderColor: "var(--border-subtle)" }}>
            <div className="font-telemetry text-lg sm:text-xl font-semibold tracking-tight leading-none">
              {m.value}
            </div>
            <div className="text-[10px] uppercase tracking-wider mt-1.5" style={{ color: "var(--text-muted)" }}>
              {m.label}
            </div>
          </div>
        ))}
      </div>

      <div
        className="flex items-center justify-between gap-2 pt-3 border-t text-xs"
        style={{ borderColor: "var(--border-subtle)" }}
      >
        <div className="flex flex-wrap items-center gap-1.5 min-w-0" style={{ color: "var(--text-secondary)" }}>
          {extraction.grinder_name_snapshot && (
            <span className="truncate">{extraction.grinder_name_snapshot}</span>
          )}
          {extraction.grind_setting && (
            <span
              className="font-telemetry px-2 py-0.5 rounded-full text-[11px]"
              style={{ backgroundColor: "var(--bg-subtle)", color: "var(--text-primary)" }}
            >
              {extraction.grind_setting} {extraction.grinder_unit_snapshot ?? ""}
            </span>
          )}
        </div>
        <Link
          to={`/extract?from=${extraction.id}`}
          className="font-medium inline-flex items-center gap-1 shrink-0 hover:underline"
          style={{ color: "var(--accent-warm)" }}
        >
          {t("extractions.reproduce")}
          <ArrowRight className="w-3.5 h-3.5" />
        </Link>
      </div>
    </Card>
  );
}

export function TodayPage() {
  const { locale, t } = useI18n();
  const isFr = locale !== "en";
  const navigate = useNavigate();
  const [quickLogOpen, setQuickLogOpen] = useState(false);

  const { data, isLoading, error } = useQuery({
    queryKey: ["dashboard-today"],
    queryFn: api.getTodayDashboard,
  });

  const now = new Date();
  const hour = now.getHours();
  const formattedDate = new Intl.DateTimeFormat(locale === "en" ? "en-US" : "fr-FR", {
    weekday: "long",
    day: "numeric",
    month: "long",
  }).format(now);

  const greeting = (() => {
    const name = data?.display_name;
    if (hour < 12) return name ? t("today.greetingMorning", { name }) : t("today.greetingMorningAnon");
    if (hour < 18) return name ? t("today.greetingAfternoon", { name }) : t("today.greetingAfternoonAnon");
    return name ? t("today.greetingEvening", { name }) : t("today.greetingEveningAnon");
  })();

  if (isLoading) {
    return (
      <div className="flex flex-col gap-6">
        <Skeleton className="h-12 w-64" />
        <Skeleton className="h-52 w-full" />
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Skeleton className="h-40 w-full" />
          <Skeleton className="h-40 w-full" />
        </div>
      </div>
    );
  }

  if (error || !data) {
    return (
      <Card>
        <p className="text-sm" style={{ color: "var(--danger)" }}>
          {error instanceof Error ? error.message : t("app.errorGeneric")}
        </p>
      </Card>
    );
  }

  const activePhotoUrl = getUploadUrl(data.active_coffee?.photo_id);
  const stockDenominator =
    data.active_coffee?.initial_weight_g && data.active_coffee.initial_weight_g > 0
      ? data.active_coffee.initial_weight_g
      : 250;
  const stockPercent =
    data.active_coffee?.remaining_weight_g != null
      ? Math.max(
          4,
          Math.min(100, Math.round((data.active_coffee.remaining_weight_g / stockDenominator) * 100))
        )
      : null;

  return (
    <div className="flex flex-col gap-7">
      {/* Editorial Header */}
      <header className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
        <div>
          <p className="eyebrow capitalize">{formattedDate}</p>
          <h1 className="font-editorial text-3xl sm:text-[2.6rem] font-medium mt-1.5 tracking-[-0.03em]">
            {greeting}
          </h1>
        </div>
        <div className="flex flex-wrap items-center gap-2.5">
          <Button variant="secondary" className="whitespace-nowrap" onClick={() => navigate("/extract?timer=1")}>
            <Timer className="w-4 h-4 shrink-0" />
            {t("today.startTimer")}
          </Button>
          <Button className="whitespace-nowrap" onClick={() => navigate("/extract")}>
            <Plus className="w-4 h-4 shrink-0" />
            {t("today.newExtraction")}
          </Button>
        </div>
      </header>

      {/* Honest empty state when no extractions exist yet */}
      {!data.has_extractions && (
        <EmptyState
          icon={<Coffee className="w-5 h-5" />}
          title={t("today.emptyTitle")}
          description={t("today.emptyBody")}
          action={
            <>
              {!data.has_coffees && (
                <Button variant="secondary" onClick={() => navigate("/coffees")}>
                  <Coffee className="w-4 h-4" />
                  {t("today.addFirstCoffee")}
                </Button>
              )}
              {!data.has_equipment && (
                <Button variant="secondary" onClick={() => navigate("/equipment")}>
                  <Wrench className="w-4 h-4" />
                  {t("today.addEquipment")}
                </Button>
              )}
              <Button onClick={() => navigate("/extract")}>
                <Play className="w-4 h-4" />
                {t("today.newExtraction")}
              </Button>
            </>
          }
        />
      )}

      {/* Signature Roasted Espresso Hero — Active Coffee Spotlight */}
      {data.active_coffee && (
        <section className="surface-hero rounded-3xl overflow-hidden relative">
          {/* Delicate botanical coffee ring ornament in background */}
          {!activePhotoUrl && (
            <svg
              aria-hidden="true"
              viewBox="0 0 220 220"
              className="pointer-events-none absolute -right-10 -top-10 w-64 h-64 opacity-[0.07]"
            >
              <circle cx="110" cy="110" r="90" fill="none" stroke="#DF9E64" strokeWidth="1.5" />
              <circle cx="110" cy="110" r="68" fill="none" stroke="#DF9E64" strokeWidth="1" strokeDasharray="4 6" />
              <circle cx="110" cy="110" r="44" fill="none" stroke="#DF9E64" strokeWidth="0.75" />
            </svg>
          )}

          <div className="flex flex-col sm:flex-row relative">
            {activePhotoUrl && (
              <div className="sm:w-48 h-48 sm:h-auto shrink-0 relative">
                <img
                  src={activePhotoUrl}
                  alt={data.active_coffee.name}
                  className="w-full h-full object-cover"
                />
              </div>
            )}

            <div className="p-6 sm:p-7 flex-1 flex flex-col justify-between gap-6">
              <div>
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span
                    className="text-[11px] font-semibold uppercase tracking-[0.14em]"
                    style={{ color: "#DF9E64" }}
                  >
                    {t("today.activeCoffee")}
                  </span>
                  {data.active_coffee.days_since_roast != null && (
                    <FreshnessBadge days={data.active_coffee.days_since_roast} variant="hero" />
                  )}
                </div>

                <Link
                  to={`/coffees/${data.active_coffee.coffee_id}`}
                  className="group inline-flex items-baseline gap-2 mt-2"
                >
                  <h2 className="font-editorial text-2xl sm:text-3xl font-medium tracking-[-0.025em] group-hover:underline">
                    {data.active_coffee.name}
                  </h2>
                  <ArrowUpRight className="w-4 h-4 opacity-50 group-hover:opacity-100 transition-opacity shrink-0" />
                </Link>

                {(data.active_coffee.roaster || data.active_coffee.origin_country) && (
                  <p className="text-sm mt-1" style={{ color: "var(--text-on-espresso-muted)" }}>
                    {[data.active_coffee.roaster, data.active_coffee.origin_country].filter(Boolean).join(" · ")}
                  </p>
                )}

                {data.active_coffee.bag_price != null && (
                  <div className="mt-2.5 flex flex-wrap items-center gap-2 text-xs font-telemetry">
                    <span className="inline-flex items-center gap-1.5 rounded-full px-2.5 py-0.5 bg-white/10 text-[#FAF5EE]">
                      {formatCurrency(
                        data.active_coffee.bag_price,
                        data.active_coffee.bag_currency || "EUR",
                        locale
                      )}
                      {data.active_coffee.initial_weight_g ? ` / ${data.active_coffee.initial_weight_g} g` : ""}
                    </span>
                    {data.active_coffee.price_per_kg != null && (
                      <span className="inline-flex items-center rounded-full px-2.5 py-0.5 bg-white/8 text-[#DF9E64]">
                        {formatCurrency(
                          data.active_coffee.price_per_kg,
                          data.active_coffee.bag_currency || "EUR",
                          locale
                        )}
                        /kg
                      </span>
                    )}
                    {data.active_coffee.estimated_cup_cost != null && (
                      <span className="inline-flex items-center rounded-full px-2.5 py-0.5 bg-white/8 text-[#9EC7A7]">
                        {formatCurrency(
                          data.active_coffee.estimated_cup_cost,
                          data.active_coffee.bag_currency || "EUR",
                          locale
                        )}
                        /{isFr ? "tasse" : "cup"}
                      </span>
                    )}
                  </div>
                )}
              </div>

              <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 pt-4 border-t border-white/10">
                <div className="flex-1 max-w-xs flex flex-col gap-2">
                  {data.active_coffee.remaining_weight_g != null && (
                    <>
                      <div className="flex items-baseline justify-between gap-2 text-xs">
                        <span className="font-telemetry font-medium text-[#FAF5EE]">
                          {t("today.remainingStock", { grams: data.active_coffee.remaining_weight_g })}
                        </span>
                        {data.active_coffee.estimated_remaining_shots != null && (
                          <span className="font-telemetry text-[11px]" style={{ color: "var(--text-on-espresso-muted)" }}>
                            {t("today.remainingShots", { shots: data.active_coffee.estimated_remaining_shots })}
                          </span>
                        )}
                      </div>
                      {stockPercent != null && (
                        <div className="h-1.5 rounded-full overflow-hidden bg-white/12">
                          <div
                            className="h-full rounded-full transition-all duration-500"
                            style={{
                              width: `${stockPercent}%`,
                              backgroundColor: stockPercent < 20 ? "#E47165" : "#DF9E64",
                            }}
                          />
                        </div>
                      )}
                    </>
                  )}
                </div>

                <div className="flex flex-wrap items-center gap-2 shrink-0">
                  <button
                    type="button"
                    onClick={() => setQuickLogOpen(true)}
                    className="inline-flex items-center justify-center gap-1.5 rounded-full px-4 min-h-10 text-xs font-semibold cursor-pointer active:scale-[0.97] hover:bg-white/15 border border-white/18 bg-white/8 text-[#FAF5EE]"
                  >
                    <Zap className="w-3.5 h-3.5 text-[#DF9E64]" />
                    {isFr ? "Tirage express" : "Express shot"}
                  </button>
                  <button
                    type="button"
                    onClick={() => navigate(`/extract?coffee=${data.active_coffee!.coffee_id}`)}
                    className="inline-flex items-center justify-center gap-2 rounded-full px-5 min-h-10 text-xs font-semibold cursor-pointer active:scale-[0.97] hover:opacity-90"
                    style={{
                      backgroundColor: "#FAF5EE",
                      color: "#1B1410",
                    }}
                  >
                    <Play className="w-3.5 h-3.5 fill-current" />
                    {t("coffees.brewThisCoffee")}
                  </button>
                </div>
              </div>
            </div>
          </div>
        </section>
      )}

      {/* Active dial-in shortcut when a session is running */}
      {data.active_dial_in_session_id && (
        <div
          className="surface-card rounded-2xl px-5 py-3.5 flex items-center justify-between gap-3"
          style={{ borderLeft: "3px solid var(--accent-warm)" }}
        >
          <div className="text-sm font-medium">{t("dialIn.resumeActive")}</div>
          <Button size="sm" variant="warm" onClick={() => navigate(`/dial-in/${data.active_dial_in_session_id}`)}>
            {t("dialIn.resumeSession")}
          </Button>
        </div>
      )}

      {/* Editorial Barista Note (RecommendationCard) */}
      {data.today_recommendation ? (
        <RecommendationCard recommendation={data.today_recommendation} compact />
      ) : (
        data.factual_note_key && (
          <div
            className="surface-card rounded-2xl p-5 flex items-start gap-3.5"
            style={{ borderLeft: "3px solid var(--accent-warm)" }}
          >
            <Sparkles className="w-4 h-4 shrink-0 mt-0.5" style={{ color: "var(--accent-warm)" }} />
            <div>
              <div className="eyebrow" style={{ color: "var(--accent-warm)" }}>
                {t("today.factualNoteTitle")}
              </div>
              <p className="text-sm mt-1.5 leading-relaxed" style={{ color: "var(--text-primary)" }}>
                {t(`today.notes.${data.factual_note_key}`, data.factual_note_params)}
              </p>
            </div>
          </div>
        )
      )}

      {/* Last & Reference / Best Extractions */}
      {(data.last_extraction || data.best_extraction_for_active_coffee || data.reference_extraction_for_active_coffee) && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {data.last_extraction && (
            <ExtractionSummaryBlock title={t("today.lastExtraction")} extraction={data.last_extraction} />
          )}
          {data.reference_extraction_for_active_coffee ? (
            <ExtractionSummaryBlock
              title={t("today.referenceRecipe")}
              extraction={data.reference_extraction_for_active_coffee}
              badgeTone="olive"
            />
          ) : (
            data.best_extraction_for_active_coffee && (
              <ExtractionSummaryBlock
                title={t("today.bestExtraction")}
                extraction={data.best_extraction_for_active_coffee}
                badgeTone="warm"
              />
            )
          )}
        </div>
      )}

      {/* Unified Horizontal Activity Ribbon */}
      {(data.has_extractions || data.has_coffees) && (
        <section className="flex flex-col gap-3">
          <h2 className="eyebrow">{t("today.progressTitle")}</h2>
          <div className="surface-card rounded-2xl grid grid-cols-2 sm:grid-cols-4 overflow-hidden">
            {[
              { label: t("today.totalShots"), value: String(data.progress.total_extractions) },
              { label: t("today.last7Days"), value: String(data.progress.extractions_last_7_days) },
              { label: t("today.coffeesLogged"), value: String(data.progress.total_coffees) },
              {
                label: t("today.avgRating"),
                value: data.progress.avg_rating_overall != null ? `${data.progress.avg_rating_overall}/10` : "—",
              },
            ].map((stat, idx) => (
              <div
                key={stat.label}
                className={`px-5 py-4 ${idx >= 2 ? "border-t sm:border-t-0" : ""} ${idx % 2 === 1 ? "border-l" : ""} ${idx > 0 ? "sm:border-l" : ""}`}
                style={{ borderColor: "var(--border-subtle)" }}
              >
                <div className="text-[11px]" style={{ color: "var(--text-muted)" }}>
                  {stat.label}
                </div>
                <div className="font-telemetry text-2xl font-semibold mt-1 tracking-tight">
                  {stat.value}
                </div>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Interconnected Modules Overview: Budget, Passport & Academy */}
      {(data.budget_summary || data.passport_summary || data.academy_summary) && (
        <section className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {data.budget_summary && (
            <Link to="/budget" className="block">
              <Card className="h-full flex flex-col justify-between gap-3 hover:border-[var(--accent-sage)]">
                <div className="flex items-center justify-between">
                  <span className="eyebrow" style={{ color: "var(--accent-sage)" }}>
                    Coffee Budget
                  </span>
                  <Wallet className="w-4 h-4" style={{ color: "var(--accent-sage)" }} />
                </div>
                <div>
                  <div className="font-telemetry text-2xl font-semibold">
                    {formatCurrency(data.budget_summary.month_spend, data.budget_summary.currency, locale)}
                  </div>
                  <div className="text-xs mt-0.5" style={{ color: "var(--text-secondary)" }}>
                    {isFr ? "Dépenses du mois" : "Spent this month"}
                    {data.budget_summary.monthly_budget != null
                      ? ` / ${formatCurrency(data.budget_summary.monthly_budget, data.budget_summary.currency, locale)}`
                      : ""}
                  </div>
                </div>
                <div className="text-[11px] font-telemetry pt-2 border-t flex items-center justify-between" style={{ borderColor: "var(--border-subtle)", color: "var(--text-muted)" }}>
                  <span>
                    {data.budget_summary.avg_cup_cost != null
                      ? `${isFr ? "Moy." : "Avg."} ${formatCurrency(data.budget_summary.avg_cup_cost, data.budget_summary.currency, locale)}/${isFr ? "tasse" : "cup"}`
                      : isFr
                        ? "Coût/tasse auto"
                        : "Auto cup cost"}
                  </span>
                  <ArrowRight className="w-3.5 h-3.5" style={{ color: "var(--accent-sage)" }} />
                </div>
              </Card>
            </Link>
          )}

          {data.passport_summary && (
            <Link to="/passport" className="block">
              <Card className="h-full flex flex-col justify-between gap-3 hover:border-[var(--accent-warm)]">
                <div className="flex items-center justify-between">
                  <span className="eyebrow" style={{ color: "var(--accent-warm)" }}>
                    Coffee Passport
                  </span>
                  <Globe className="w-4 h-4" style={{ color: "var(--accent-warm)" }} />
                </div>
                <div>
                  <div className="font-telemetry text-2xl font-semibold">
                    {data.passport_summary.discovered_count}
                    <span className="text-sm font-normal" style={{ color: "var(--text-muted)" }}>
                      {" "}
                      / {data.passport_summary.total_countries}
                    </span>
                  </div>
                  <div className="text-xs mt-0.5 truncate" style={{ color: "var(--text-secondary)" }}>
                    {data.passport_summary.latest_country_name
                      ? `${data.passport_summary.latest_country_flag || ""} ${data.passport_summary.latest_country_name}`
                      : isFr
                        ? "Origines dégustées"
                        : "Origins tasted"}
                  </div>
                </div>
                <div className="text-[11px] pt-2 border-t flex items-center justify-between" style={{ borderColor: "var(--border-subtle)", color: "var(--text-muted)" }}>
                  <span className="font-telemetry">{data.passport_summary.global_progress_pct}%</span>
                  <ArrowRight className="w-3.5 h-3.5" style={{ color: "var(--accent-warm)" }} />
                </div>
              </Card>
            </Link>
          )}

          {data.academy_summary && (
            <Link
              to={
                data.academy_summary.next_lesson_slug
                  ? `/academy?lesson=${encodeURIComponent(data.academy_summary.next_lesson_slug)}`
                  : "/academy"
              }
              className="block"
            >
              <Card className="h-full flex flex-col justify-between gap-3 hover:border-[var(--accent-primary)]">
                <div className="flex items-center justify-between">
                  <span className="eyebrow">Coffee Academy</span>
                  <GraduationCap className="w-4 h-4" style={{ color: "var(--accent-warm)" }} />
                </div>
                <div>
                  <div className="text-xs font-semibold line-clamp-2 leading-snug">
                    {data.academy_summary.next_lesson_title ||
                      (isFr ? "Parcours terminé !" : "Curriculum complete!")}
                  </div>
                  <div className="text-[11px] mt-1" style={{ color: "var(--text-secondary)" }}>
                    {data.academy_summary.rank_title} · {data.academy_summary.total_xp} XP
                  </div>
                </div>
                <div className="text-[11px] font-telemetry pt-2 border-t flex items-center justify-between" style={{ borderColor: "var(--border-subtle)", color: "var(--text-muted)" }}>
                  <span>
                    {data.academy_summary.completed_lessons}/{data.academy_summary.total_lessons}{" "}
                    {isFr ? "leçons" : "lessons"}
                  </span>
                  <ArrowRight className="w-3.5 h-3.5" style={{ color: "var(--accent-warm)" }} />
                </div>
              </Card>
            </Link>
          )}
        </section>
      )}

      {/* Recent Extractions Editorial Ledger (single hairline-divided table instead of stacked cards) */}
      {data.recent_extractions.length > 0 && (
        <section className="flex flex-col gap-3">
          <div className="flex items-center justify-between">
            <h2 className="eyebrow">{t("today.recentHistory")}</h2>
            <Link
              to="/history"
              className="text-xs font-medium inline-flex items-center gap-1 hover:underline"
              style={{ color: "var(--accent-warm)" }}
            >
              {t("today.viewAll")}
              <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>
          <div className="surface-card rounded-2xl divide-y overflow-hidden" style={{ borderColor: "var(--border-subtle)" }}>
            {data.recent_extractions.map((shot) => (
              <Link
                key={shot.id}
                to={`/extract?from=${shot.id}`}
                className="px-5 py-3.5 flex items-center justify-between gap-4 hover:bg-[var(--bg-subtle)]/55 transition-colors"
                style={{ borderColor: "var(--border-subtle)" }}
              >
                <div className="min-w-0">
                  <div className="flex items-center gap-2">
                    <span className="font-medium text-sm truncate">
                      {shot.coffee_name_snapshot || t(`extractions.methods.${shot.method}`)}
                    </span>
                    {shot.is_reference && (
                      <Badge tone="olive">
                        <Award className="w-3 h-3" />
                        {t("app.reference")}
                      </Badge>
                    )}
                  </div>
                  <div
                    className="font-telemetry text-xs mt-1 flex flex-wrap gap-x-3 gap-y-0.5"
                    style={{ color: "var(--text-secondary)" }}
                  >
                    {shot.dose_g != null && <span>{shot.dose_g}g</span>}
                    {shot.yield_g != null && <span>→ {shot.yield_g}g</span>}
                    {shot.duration_s != null && <span>{shot.duration_s}s</span>}
                    {shot.brew_ratio != null && <span>{formatBrewRatio(shot.brew_ratio)}</span>}
                    {shot.grind_setting && <span>#{shot.grind_setting}</span>}
                  </div>
                </div>
                {shot.tasting?.overall_rating != null && (
                  <Badge tone="warm" className="shrink-0">
                    <Star className="w-3 h-3 fill-current" />
                    <span className="font-telemetry">{shot.tasting.overall_rating.toFixed(1)}</span>
                  </Badge>
                )}
              </Link>
            ))}
          </div>
        </section>
      )}
      <QuickLogDrawer open={quickLogOpen} onClose={() => setQuickLogOpen(false)} dashboard={data} />
    </div>
  );
}
