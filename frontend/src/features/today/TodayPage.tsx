import React, { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Link, useNavigate } from "react-router-dom";
import {
  ArrowRight,
  Award,
  ChevronRight,
  Coffee,
  Globe,
  GraduationCap,
  Play,
  Plus,
  Sparkles,
  Timer,
  Wallet,
  Wrench,
} from "lucide-react";
import { api } from "@/lib/api";
import { formatBrewRatio, formatCurrency, formatNumber } from "@/lib/calculations";
import { useI18n } from "@/i18n";
import type { Extraction } from "@/lib/types";
import { Badge, Button, Card, EmptyState, ScoreRing, Skeleton, Stat } from "@/components/ui/Primitives";
import { RecommendationCard } from "@/components/recommendations/RecommendationCard";
import { ActiveCoffeeHero } from "./ActiveCoffeeHero";
import { WeekRhythm } from "./WeekRhythm";
import { QuickLogDrawer } from "./QuickLogDrawer";

function ExtractionSummaryBlock({ title, extraction }: { title: string; extraction: Extraction }) {
  const { locale, t } = useI18n();
  const metrics = [
    {
      label: t("extractions.fields.dose").split(" ")[0],
      value: extraction.dose_g != null ? `${formatNumber(extraction.dose_g, locale)} g` : "—",
    },
    {
      label: t("extractions.fields.yield").split(" ")[0],
      value: extraction.yield_g != null ? `${formatNumber(extraction.yield_g, locale)} g` : "—",
    },
    {
      label: t("extractions.fields.duration").split(" ")[0],
      value: extraction.duration_s != null ? `${formatNumber(extraction.duration_s, locale)} s` : "—",
    },
    {
      label: t("extractions.computed.ratio"),
      value: formatBrewRatio(extraction.brew_ratio, locale),
    },
  ];
  const grind = [extraction.grinder_name_snapshot, extraction.grind_setting && `${extraction.grind_setting} ${extraction.grinder_unit_snapshot ?? ""}`.trim()]
    .filter(Boolean)
    .join(" · ");

  return (
    <Card className="flex flex-col gap-4">
      <div className="flex items-center justify-between gap-3 min-h-13">
        <h2 className="text-base font-semibold">{title}</h2>
        {extraction.tasting?.overall_rating != null && <ScoreRing value={extraction.tasting.overall_rating} />}
      </div>

      <div className="grid grid-cols-4 gap-3">
        {metrics.map((m) => (
          <Stat key={m.label} label={m.label} value={m.value} />
        ))}
      </div>

      <div className="mt-auto flex items-center justify-between gap-3 text-sm">
        <span className="min-w-0 truncate" style={{ color: "var(--text-secondary)" }}>
          {grind}
        </span>
        <Link
          to={`/extract?from=${extraction.id}`}
          className="font-semibold inline-flex items-center gap-1 shrink-0 min-h-9 hover:underline"
          style={{ color: "var(--accent-warm)" }}
        >
          {t("extractions.reproduce")}
          <ArrowRight className="w-4 h-4" />
        </Link>
      </div>
    </Card>
  );
}

/** One tile per module: a figure, a name, and progress when there is a real goal to measure. */
function ModuleTile({
  to,
  icon,
  title,
  detail,
  value,
  share,
}: {
  to: string;
  icon: React.ReactNode;
  title: string;
  detail: React.ReactNode;
  value: React.ReactNode;
  share: number | null;
}) {
  return (
    <Link
      to={to}
      className="surface-card rounded-2xl p-5 flex flex-col gap-3 hover:-translate-y-0.5 hover:shadow-[var(--shadow-md)]"
    >
      <span className="flex items-center gap-2.5 text-sm font-semibold">
        <span
          className="size-9 grid place-items-center rounded-xl"
          style={{ backgroundColor: "var(--accent-warm-soft)", color: "var(--accent-warm)" }}
        >
          {icon}
        </span>
        {title}
        <ChevronRight className="w-4 h-4 ml-auto" style={{ color: "var(--text-muted)" }} />
      </span>
      <span className="font-editorial text-3xl font-medium font-telemetry">{value}</span>
      {share != null && (
        <span className="h-1.5 rounded-full overflow-hidden" style={{ backgroundColor: "var(--bg-subtle)" }}>
          <span
            className="block h-full rounded-full"
            style={{
              width: `${Math.max(0, Math.min(1, share)) * 100}%`,
              backgroundColor: share > 1 ? "var(--danger)" : "var(--accent-warm)",
            }}
          />
        </span>
      )}
      <span className="text-sm truncate" style={{ color: "var(--text-secondary)" }}>{detail}</span>
    </Link>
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

  return (
    <div className="flex flex-col gap-7">
      {/* Editorial Header */}
      <header className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
        <div>
          <p className="text-sm first-letter:uppercase" style={{ color: "var(--text-secondary)" }}>{formattedDate}</p>
          <h1 className="font-editorial text-[2.5rem] leading-tight sm:text-5xl font-medium mt-1 tracking-[-0.03em]">
            {greeting}
          </h1>
        </div>
        <div className="flex flex-wrap items-center gap-2.5">
          <Button variant="secondary" className="whitespace-nowrap" onClick={() => navigate("/extract?timer=1")}>
            <Timer className="w-4 h-4 shrink-0" />
            {t("today.startTimer")}
          </Button>
          {/* The hero below and the navigation already offer to brew when a coffee is active. */}
          {!data.active_coffee && (
            <Button onClick={() => navigate("/extract")}>
              <Plus className="w-4 h-4 shrink-0" />
              {t("today.newExtraction")}
            </Button>
          )}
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

      {data.active_coffee && (
        <ActiveCoffeeHero coffee={data.active_coffee} onQuickLog={() => setQuickLogOpen(true)} />
      )}

      {/* Active dial-in shortcut when a session is running */}
      {data.active_dial_in_session_id && (
        <div
          className="rounded-2xl px-5 py-3 flex items-center justify-between gap-3"
          style={{ backgroundColor: "var(--accent-warm-soft)" }}
        >
          <div className="font-semibold">{t("dialIn.resumeActive")}</div>
          <Button size="sm" variant="warm" onClick={() => navigate(`/dial-in/${data.active_dial_in_session_id}`)}>
            {t("dialIn.resumeSession")}
          </Button>
        </div>
      )}

      <div className={`grid grid-cols-1 gap-4 ${data.has_extractions ? "lg:grid-cols-2" : ""}`}>
      {data.has_extractions && <WeekRhythm progress={data.progress} />}
      {data.today_recommendation ? (
        <RecommendationCard recommendation={data.today_recommendation} compact />
      ) : (
        data.factual_note_key && (
          <div
            className="surface-card rounded-2xl p-5 flex items-start gap-3.5"
          >
            <Sparkles className="w-4 h-4 shrink-0 mt-0.5" style={{ color: "var(--accent-warm)" }} />
            <div>
              <div className="eyebrow" style={{ color: "var(--accent-warm)" }}>
                {t("today.factualNoteTitle")}
              </div>
              <p className="text-base mt-1" style={{ color: "var(--text-primary)" }}>
                {t(`today.notes.${data.factual_note_key}`, data.factual_note_params)}
              </p>
            </div>
          </div>
        )
      )}
      </div>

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
            />
          ) : (
            data.best_extraction_for_active_coffee && (
              <ExtractionSummaryBlock
                title={t("today.bestExtraction")}
                extraction={data.best_extraction_for_active_coffee}
              />
            )
          )}
        </div>
      )}

      {/* Recent Extractions Editorial Ledger (single hairline-divided table instead of stacked cards) */}
      {data.recent_extractions.length > 0 && (
        <section className="flex flex-col gap-3">
          <div className="flex items-center justify-between">
            <h2 className="font-editorial text-xl font-semibold">{t("today.recentHistory")}</h2>
            <Link
              to="/history"
              className="text-sm font-semibold inline-flex items-center gap-1 min-h-9 hover:underline"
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
                className="px-5 py-4 flex items-center justify-between gap-4 hover:bg-[var(--bg-subtle)]/55 transition-colors"
                style={{ borderColor: "var(--border-subtle)" }}
              >
                <div className="min-w-0">
                  <div className="flex items-center gap-2">
                    <span className="font-semibold truncate">
                      {shot.coffee_name_snapshot || t(`extractions.methods.${shot.method}`)}
                    </span>
                    {shot.is_reference && (
                      <Badge tone="olive">
                        <Award className="w-3 h-3" />
                        {t("app.reference")}
                      </Badge>
                    )}
                  </div>
                  <div className="font-telemetry text-sm mt-0.5" style={{ color: "var(--text-secondary)" }}>
                    {[
                      shot.dose_g != null && shot.yield_g != null
                        ? `${formatNumber(shot.dose_g, locale)} → ${formatNumber(shot.yield_g, locale)} g`
                        : shot.dose_g != null
                          ? `${formatNumber(shot.dose_g, locale)} g`
                          : shot.yield_g != null && `→ ${formatNumber(shot.yield_g, locale)} g`,
                      shot.duration_s != null && `${formatNumber(shot.duration_s, locale)} s`,
                      shot.brew_ratio != null && formatBrewRatio(shot.brew_ratio, locale),
                    ]
                      .filter(Boolean)
                      .join(" · ")}
                  </div>
                </div>
                {shot.tasting?.overall_rating != null && (
                  <ScoreRing value={shot.tasting.overall_rating} size={44} />
                )}
              </Link>
            ))}
          </div>
        </section>
      )}

      {/* Budget, Passport & Academy: one tile each */}
      {(data.budget_summary || data.passport_summary || data.academy_summary) && (
        <section className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          {data.budget_summary && (
            <ModuleTile
              to="/budget"
              icon={<Wallet className="w-5 h-5" />}
              title="Budget"
              detail={
                data.budget_summary.monthly_budget != null
                  ? `${isFr ? "Ce mois-ci, sur" : "This month, of"} ${formatCurrency(data.budget_summary.monthly_budget, data.budget_summary.currency, locale)}`
                  : isFr
                    ? "Dépenses du mois"
                    : "Spent this month"
              }
              value={formatCurrency(data.budget_summary.month_spend, data.budget_summary.currency, locale)}
              share={
                data.budget_summary.monthly_budget
                  ? data.budget_summary.month_spend / data.budget_summary.monthly_budget
                  : null
              }
            />
          )}
          {data.passport_summary && (
            <ModuleTile
              to="/passport"
              icon={<Globe className="w-5 h-5" />}
              title={isFr ? "Passeport" : "Passport"}
              detail={
                data.passport_summary.latest_country_name
                  ? `${isFr ? "Dernière origine :" : "Latest origin:"} ${data.passport_summary.latest_country_name}`
                  : isFr
                    ? "Origines dégustées"
                    : "Origins tasted"
              }
              value={`${data.passport_summary.discovered_count}/${data.passport_summary.total_countries}`}
              share={data.passport_summary.discovered_count / Math.max(1, data.passport_summary.total_countries)}
            />
          )}
          {data.academy_summary && (
            <ModuleTile
              to={
                data.academy_summary.next_lesson_slug
                  ? `/academy?lesson=${encodeURIComponent(data.academy_summary.next_lesson_slug)}`
                  : "/academy"
              }
              icon={<GraduationCap className="w-5 h-5" />}
              title="Academy"
              detail={
                data.academy_summary.next_lesson_title || (isFr ? "Parcours terminé !" : "Curriculum complete!")
              }
              value={`${data.academy_summary.completed_lessons}/${data.academy_summary.total_lessons}`}
              share={data.academy_summary.completed_lessons / Math.max(1, data.academy_summary.total_lessons)}
            />
          )}
        </section>
      )}
      <QuickLogDrawer open={quickLogOpen} onClose={() => setQuickLogOpen(false)} dashboard={data} />
    </div>
  );
}
