import { useQuery } from "@tanstack/react-query";
import { Link, useNavigate } from "react-router-dom";
import {
  ArrowRight,
  Award,
  Coffee,
  Play,
  Plus,
  Scale,
  Sparkles,
  Star,
  Timer,
  Wrench,
} from "lucide-react";
import { api, getUploadUrl } from "@/lib/api";
import { formatBrewRatio } from "@/lib/calculations";
import { useI18n } from "@/i18n";
import type { Extraction } from "@/lib/types";
import { Badge, Button, Card, EmptyState, Skeleton } from "@/components/ui/Primitives";
import { RecommendationCard } from "@/components/recommendations/RecommendationCard";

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
  return (
    <Card className="flex flex-col gap-3">
      <div className="flex items-center justify-between gap-2">
        <span className="text-xs font-semibold uppercase tracking-wide" style={{ color: "var(--text-secondary)" }}>
          {title}
        </span>
        {extraction.tasting?.overall_rating != null && (
          <Badge tone={badgeTone}>
            <Star className="w-3 h-3 fill-current" />
            <span className="font-telemetry">{extraction.tasting.overall_rating.toFixed(1)}/10</span>
          </Badge>
        )}
      </div>

      <div className="grid grid-cols-4 gap-2 text-center">
        <div className="rounded-xl p-2" style={{ backgroundColor: "var(--bg-subtle)" }}>
          <div className="text-[10px] uppercase" style={{ color: "var(--text-muted)" }}>
            {t("extractions.fields.dose").split(" ")[0]}
          </div>
          <div className="font-telemetry text-sm font-semibold mt-0.5">
            {extraction.dose_g != null ? `${extraction.dose_g}g` : "—"}
          </div>
        </div>
        <div className="rounded-xl p-2" style={{ backgroundColor: "var(--bg-subtle)" }}>
          <div className="text-[10px] uppercase" style={{ color: "var(--text-muted)" }}>
            {t("extractions.fields.yield").split(" ")[0]}
          </div>
          <div className="font-telemetry text-sm font-semibold mt-0.5">
            {extraction.yield_g != null ? `${extraction.yield_g}g` : "—"}
          </div>
        </div>
        <div className="rounded-xl p-2" style={{ backgroundColor: "var(--bg-subtle)" }}>
          <div className="text-[10px] uppercase" style={{ color: "var(--text-muted)" }}>
            {t("extractions.fields.duration").split(" ")[0]}
          </div>
          <div className="font-telemetry text-sm font-semibold mt-0.5">
            {extraction.duration_s != null ? `${extraction.duration_s}s` : "—"}
          </div>
        </div>
        <div className="rounded-xl p-2" style={{ backgroundColor: "var(--bg-subtle)" }}>
          <div className="text-[10px] uppercase" style={{ color: "var(--text-muted)" }}>
            {t("extractions.computed.ratio")}
          </div>
          <div className="font-telemetry text-sm font-semibold mt-0.5">
            {formatBrewRatio(extraction.brew_ratio)}
          </div>
        </div>
      </div>

      {(extraction.grinder_name_snapshot || extraction.grind_setting) && (
        <div className="text-xs flex flex-wrap items-center gap-2" style={{ color: "var(--text-secondary)" }}>
          {extraction.grinder_name_snapshot && <span>{extraction.grinder_name_snapshot}</span>}
          {extraction.grind_setting && (
            <Badge tone="neutral">
              <span className="font-telemetry">
                {extraction.grind_setting} {extraction.grinder_unit_snapshot ?? ""}
              </span>
            </Badge>
          )}
        </div>
      )}

      <div className="flex justify-end pt-1">
        <Link
          to={`/extract?from=${extraction.id}`}
          className="text-xs font-medium inline-flex items-center gap-1 hover:underline"
          style={{ color: "var(--accent-primary)" }}
        >
          {t("extractions.reproduce")}
          <ArrowRight className="w-3.5 h-3.5" />
        </Link>
      </div>
    </Card>
  );
}

export function TodayPage() {
  const { t } = useI18n();
  const navigate = useNavigate();

  const { data, isLoading, error } = useQuery({
    queryKey: ["dashboard-today"],
    queryFn: api.getTodayDashboard,
  });

  const hour = new Date().getHours();
  const greeting = (() => {
    const name = data?.display_name;
    if (hour < 12) return name ? t("today.greetingMorning", { name }) : t("today.greetingMorningAnon");
    if (hour < 18) return name ? t("today.greetingAfternoon", { name }) : t("today.greetingAfternoonAnon");
    return name ? t("today.greetingEvening", { name }) : t("today.greetingEveningAnon");
  })();

  if (isLoading) {
    return (
      <div className="flex flex-col gap-5">
        <Skeleton className="h-10 w-64" />
        <Skeleton className="h-44 w-full" />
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

  return (
    <div className="flex flex-col gap-6">
      {/* Header + primary actions */}
      <header className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
        <div>
          <p className="text-xs font-semibold uppercase tracking-widest" style={{ color: "var(--accent-primary)" }}>
            BaristApp
          </p>
          <h1 className="font-editorial text-3xl sm:text-4xl font-semibold mt-1">{greeting}</h1>
        </div>
        <div className="flex items-center gap-2.5">
          <Button variant="secondary" onClick={() => navigate("/extract?timer=1")}>
            <Timer className="w-4 h-4" />
            {t("today.startTimer")}
          </Button>
          <Button onClick={() => navigate("/extract")}>
            <Plus className="w-4 h-4" />
            {t("today.newExtraction")}
          </Button>
        </div>
      </header>

      {/* Honest empty state when no extractions exist yet */}
      {!data.has_extractions && (
        <EmptyState
          icon={<Coffee className="w-6 h-6" />}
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

      {/* Active coffee spotlight */}
      {data.active_coffee && (
        <Card className="p-0 overflow-hidden">
          <div className="flex flex-col sm:flex-row">
            {activePhotoUrl && (
              <div className="sm:w-44 h-44 sm:h-auto shrink-0">
                <img
                  src={activePhotoUrl}
                  alt={data.active_coffee.name}
                  className="w-full h-full object-cover"
                />
              </div>
            )}
            <div className="p-5 flex-1 flex flex-col justify-between gap-4">
              <div>
                <div className="flex items-center justify-between gap-2">
                  <span className="text-xs font-semibold uppercase tracking-wide" style={{ color: "var(--accent-warm)" }}>
                    {t("today.activeCoffee")}
                  </span>
                  {data.active_coffee.days_since_roast != null && (
                    <Badge tone="olive">
                      {t("today.daysSinceRoast", { days: data.active_coffee.days_since_roast })}
                    </Badge>
                  )}
                </div>
                <Link
                  to={`/coffees/${data.active_coffee.coffee_id}`}
                  className="font-editorial text-2xl font-semibold mt-1 inline-block hover:underline"
                >
                  {data.active_coffee.name}
                </Link>
                {(data.active_coffee.roaster || data.active_coffee.origin_country) && (
                  <p className="text-sm mt-0.5" style={{ color: "var(--text-secondary)" }}>
                    {[data.active_coffee.roaster, data.active_coffee.origin_country].filter(Boolean).join(" · ")}
                  </p>
                )}
              </div>

              <div className="flex flex-wrap items-center justify-between gap-3 pt-3 border-t" style={{ borderColor: "var(--border-subtle)" }}>
                <div className="flex flex-wrap items-center gap-3 text-xs" style={{ color: "var(--text-secondary)" }}>
                  {data.active_coffee.remaining_weight_g != null && (
                    <span className="inline-flex items-center gap-1.5 font-telemetry">
                      <Scale className="w-3.5 h-3.5" style={{ color: "var(--accent-primary)" }} />
                      {t("today.remainingStock", { grams: data.active_coffee.remaining_weight_g })}
                    </span>
                  )}
                  {data.active_coffee.estimated_remaining_shots != null && (
                    <span className="font-telemetry" style={{ color: "var(--text-muted)" }}>
                      ({t("today.remainingShots", { shots: data.active_coffee.estimated_remaining_shots })})
                    </span>
                  )}
                </div>
                <Button
                  size="sm"
                  onClick={() => navigate(`/extract?coffee=${data.active_coffee!.coffee_id}`)}
                >
                  {t("coffees.brewThisCoffee")}
                </Button>
              </div>
            </div>
          </div>
        </Card>
      )}

      {/* Active dial-in shortcut when a session is running */}
      {data.active_dial_in_session_id && (
        <Card className="p-4 flex items-center justify-between gap-3">
          <div className="text-sm font-medium">{t("dialIn.resumeActive")}</div>
          <Button size="sm" variant="warm" onClick={() => navigate(`/dial-in/${data.active_dial_in_session_id}`)}>
            {t("dialIn.resumeSession")}
          </Button>
        </Card>
      )}

      {/* Deterministic barista recommendation grounded in real logged data (never shown when empty) */}
      {data.today_recommendation ? (
        <RecommendationCard recommendation={data.today_recommendation} compact />
      ) : (
        data.factual_note_key && (
          <Card className="flex items-start gap-3.5">
            <div
              className="w-9 h-9 rounded-xl grid place-items-center shrink-0"
              style={{ backgroundColor: "var(--accent-primary-soft)", color: "var(--accent-primary)" }}
            >
              <Sparkles className="w-4 h-4" />
            </div>
            <div>
              <div className="text-xs font-semibold uppercase tracking-wide" style={{ color: "var(--accent-primary)" }}>
                {t("today.factualNoteTitle")}
              </div>
              <p className="text-sm mt-1 leading-relaxed" style={{ color: "var(--text-primary)" }}>
                {t(`today.notes.${data.factual_note_key}`, data.factual_note_params)}
              </p>
            </div>
          </Card>
        )
      )}

      {/* Last & Best / Reference extractions */}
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

      {/* Real logged progress metrics (only when user has activity) */}
      {(data.has_extractions || data.has_coffees) && (
        <section className="flex flex-col gap-3">
          <h2 className="text-xs font-semibold uppercase tracking-wider" style={{ color: "var(--text-secondary)" }}>
            {t("today.progressTitle")}
          </h2>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
            <Card className="p-4">
              <div className="text-xs" style={{ color: "var(--text-muted)" }}>
                {t("today.totalShots")}
              </div>
              <div className="font-telemetry text-2xl font-semibold mt-1">{data.progress.total_extractions}</div>
            </Card>
            <Card className="p-4">
              <div className="text-xs" style={{ color: "var(--text-muted)" }}>
                {t("today.last7Days")}
              </div>
              <div className="font-telemetry text-2xl font-semibold mt-1">{data.progress.extractions_last_7_days}</div>
            </Card>
            <Card className="p-4">
              <div className="text-xs" style={{ color: "var(--text-muted)" }}>
                {t("today.coffeesLogged")}
              </div>
              <div className="font-telemetry text-2xl font-semibold mt-1">{data.progress.total_coffees}</div>
            </Card>
            <Card className="p-4">
              <div className="text-xs" style={{ color: "var(--text-muted)" }}>
                {t("today.avgRating")}
              </div>
              <div className="font-telemetry text-2xl font-semibold mt-1">
                {data.progress.avg_rating_overall != null ? `${data.progress.avg_rating_overall}/10` : "—"}
              </div>
            </Card>
          </div>
        </section>
      )}

      {/* Recent extractions list */}
      {data.recent_extractions.length > 0 && (
        <section className="flex flex-col gap-3">
          <div className="flex items-center justify-between">
            <h2 className="text-xs font-semibold uppercase tracking-wider" style={{ color: "var(--text-secondary)" }}>
              {t("today.recentHistory")}
            </h2>
            <Link to="/history" className="text-xs font-medium hover:underline" style={{ color: "var(--accent-primary)" }}>
              {t("today.viewAll")}
            </Link>
          </div>
          <div className="flex flex-col gap-2.5">
            {data.recent_extractions.map((shot) => (
              <Card key={shot.id} className="p-4 flex items-center justify-between gap-3">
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
                  <div className="font-telemetry text-xs mt-1 flex flex-wrap gap-x-3 gap-y-0.5" style={{ color: "var(--text-secondary)" }}>
                    {shot.dose_g != null && <span>{shot.dose_g}g</span>}
                    {shot.yield_g != null && <span>→ {shot.yield_g}g</span>}
                    {shot.duration_s != null && <span>{shot.duration_s}s</span>}
                    {shot.brew_ratio != null && <span>{formatBrewRatio(shot.brew_ratio)}</span>}
                    {shot.grind_setting && <span>#{shot.grind_setting}</span>}
                  </div>
                </div>
                {shot.tasting?.overall_rating != null && (
                  <Badge tone="warm" className="shrink-0">
                    <span className="font-telemetry">{shot.tasting.overall_rating.toFixed(1)}</span>
                  </Badge>
                )}
              </Card>
            ))}
          </div>
        </section>
      )}
    </div>
  );
}
