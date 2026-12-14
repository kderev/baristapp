import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import {
  Bar,
  BarChart,
  CartesianGrid,
  PolarAngleAxis,
  PolarGrid,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { Award, BarChart3, Sparkles } from "lucide-react";
import { api } from "@/lib/api";
import { formatCurrency } from "@/lib/calculations";
import { useI18n } from "@/i18n";
import { Badge, Card, EmptyState, Select, Skeleton } from "@/components/ui/Primitives";

export function StatsPage() {
  const { locale, t } = useI18n();
  const isFr = locale !== "en";
  const [tab, setTab] = useState<"overview" | "taste" | "wrapped">("overview");
  const [period, setPeriod] = useState("all");
  const [method, setMethod] = useState("");
  const currentYear = new Date().getFullYear();
  const [year, setYear] = useState(currentYear);

  const { data: overview, isLoading } = useQuery({
    queryKey: ["stats-overview", period, method],
    queryFn: () => api.getStatsOverview({ period, method: method || undefined }),
  });

  const { data: taste } = useQuery({
    queryKey: ["stats-taste-profile"],
    queryFn: api.getTasteProfile,
  });

  const { data: wrapped } = useQuery({
    queryKey: ["stats-wrapped", year],
    queryFn: () => api.getAnnualWrapped(year),
    enabled: tab === "wrapped",
  });

  const o = (overview ?? {}) as Record<string, any>;
  const tp = (taste ?? {}) as Record<string, any>;
  const wr = (wrapped ?? {}) as Record<string, any>;

  return (
    <div className="flex flex-col gap-5">
      <header className="flex flex-col sm:flex-row sm:items-end justify-between gap-3">
        <div>
          <h1 className="font-editorial text-3xl font-semibold">
            {isFr ? "Statistiques & Profil gustatif" : "Statistics & Taste Profile"}
          </h1>
          <p className="text-sm mt-1" style={{ color: "var(--text-secondary)" }}>
            {isFr
              ? "Calculs 100 % fondés sur vos extractions réelles, avec taille d'échantillon transparente."
              : "100% computed from your real logged extractions, with transparent sample sizes."}
          </p>
        </div>
        <div
          className="inline-flex rounded-xl p-1 border text-xs font-medium"
          style={{ backgroundColor: "var(--bg-surface)", borderColor: "var(--border-subtle)" }}
        >
          {(
            [
              ["overview", isFr ? "Statistiques" : "Stats"],
              ["taste", isFr ? "Profil gustatif" : "Taste Profile"],
              ["wrapped", `Wrapped ${year}`],
            ] as const
          ).map(([key, label]) => (
            <button
              key={key}
              type="button"
              onClick={() => setTab(key)}
              className="px-3.5 py-1.5 rounded-full cursor-pointer"
              style={
                tab === key
                  ? { backgroundColor: "var(--accent-primary)", color: "var(--accent-primary-fg)" }
                  : { color: "var(--text-secondary)" }
              }
            >
              {label}
            </button>
          ))}
        </div>
      </header>

      {tab === "overview" && (
        <>
          <div className="flex flex-wrap gap-2.5">
            <Select value={period} onChange={(e) => setPeriod(e.target.value)} className="sm:max-w-48">
              <option value="all">{isFr ? "Toute la période" : "All time"}</option>
              <option value="7d">{isFr ? "7 derniers jours" : "Last 7 days"}</option>
              <option value="30d">{isFr ? "30 derniers jours" : "Last 30 days"}</option>
              <option value="90d">{isFr ? "90 derniers jours" : "Last 90 days"}</option>
              <option value="365d">{isFr ? "12 derniers mois" : "Last 12 months"}</option>
            </Select>
            <Select value={method} onChange={(e) => setMethod(e.target.value)} className="sm:max-w-48">
              <option value="">{t("app.all")}</option>
              <option value="espresso">Espresso</option>
              <option value="v60">V60</option>
              <option value="aeropress">AeroPress</option>
              <option value="french_press">French Press</option>
            </Select>
          </div>

          {isLoading ? (
            <Skeleton className="h-56" />
          ) : (o.total_extractions ?? 0) === 0 ? (
            <EmptyState
              icon={<BarChart3 className="w-6 h-6" />}
              title={isFr ? "Aucune donnée sur cette période" : "No data for this period"}
              description={
                isFr
                  ? "BaristApp n'invente jamais de statistiques. Enregistrez quelques extractions pour voir vos courbes réelles apparaître ici."
                  : "BaristApp never fabricates statistics. Log a few extractions to see your real trends here."
              }
            />
          ) : (
            <div className="flex flex-col gap-5">
              {/* Unified Horizontal KPI Ledger Ribbon */}
              <div className="surface-card rounded-2xl grid grid-cols-2 sm:grid-cols-4 overflow-hidden">
                <div className="px-4 sm:px-5 py-4" style={{ borderColor: "var(--border-subtle)" }}>
                  <div className="text-[11px]" style={{ color: "var(--text-muted)" }}>
                    {isFr ? "Extractions" : "Extractions"}
                  </div>
                  <div className="font-telemetry text-2xl font-semibold mt-1">{o.total_extractions}</div>
                  <div className="text-[11px] font-telemetry mt-0.5" style={{ color: "var(--text-muted)" }}>
                    {o.total_grams_brewed} g
                  </div>
                </div>
                <div className="px-4 sm:px-5 py-4 border-l" style={{ borderColor: "var(--border-subtle)" }}>
                  <div className="text-[11px]" style={{ color: "var(--text-muted)" }}>
                    {isFr ? "Note moyenne" : "Avg rating"}
                  </div>
                  <div className="font-telemetry text-2xl font-semibold mt-1">
                    {o.avg_rating != null ? `${o.avg_rating}/10` : "—"}
                  </div>
                  {o.rating_consistency_stddev != null && (
                    <div className="text-[11px] font-telemetry mt-0.5" style={{ color: "var(--text-muted)" }}>
                      σ = {o.rating_consistency_stddev}
                    </div>
                  )}
                </div>
                <div className="px-4 sm:px-5 py-4 border-t sm:border-t-0 sm:border-l" style={{ borderColor: "var(--border-subtle)" }}>
                  <div className="text-[11px]" style={{ color: "var(--text-muted)" }}>
                    {isFr ? "Coût moyen / tasse" : "Avg cost / cup"}
                  </div>
                  <div className="font-telemetry text-2xl font-semibold mt-1">
                    {o.avg_cup_cost != null ? formatCurrency(o.avg_cup_cost, "EUR", locale) : "—"}
                  </div>
                  <div className="text-[11px] font-telemetry mt-0.5" style={{ color: "var(--text-muted)" }}>
                    {isFr ? "Mois" : "Month"}:{" "}
                    {o.monthly_spend != null ? formatCurrency(o.monthly_spend, "EUR", locale) : "—"}
                  </div>
                </div>
                <div className="px-4 sm:px-5 py-4 border-t border-l sm:border-t-0" style={{ borderColor: "var(--border-subtle)" }}>
                  <div className="text-[11px]" style={{ color: "var(--text-muted)" }}>
                    {isFr ? "Ratio / Durée moy." : "Avg Ratio / Time"}
                  </div>
                  <div className="font-telemetry text-2xl font-semibold mt-1">
                    {o.avg_ratio != null ? `1:${o.avg_ratio}` : "—"}
                  </div>
                  <div className="text-[11px] font-telemetry mt-0.5" style={{ color: "var(--text-muted)" }}>
                    {o.avg_duration_s != null ? `${o.avg_duration_s} s` : "—"}
                  </div>
                </div>
              </div>

              {/* Monthly Volume Chart */}
              {Array.isArray(o.monthly_series) && o.monthly_series.length > 0 && (
                <Card>
                  <h2 className="font-editorial text-xl font-medium mb-4">
                    {isFr ? "Consommation mensuelle (extractions)" : "Monthly brews"}
                  </h2>
                  <div className="h-56 w-full">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={o.monthly_series}>
                        <CartesianGrid strokeDasharray="3 3" stroke="var(--border-subtle)" vertical={false} />
                        <XAxis dataKey="month" tick={{ fontSize: 11, fill: "var(--text-muted)" }} axisLine={false} tickLine={false} />
                        <YAxis allowDecimals={false} tick={{ fontSize: 11, fill: "var(--text-muted)" }} axisLine={false} tickLine={false} />
                        <Tooltip
                          cursor={{ fill: "rgba(181, 97, 44, 0.14)" }}
                          contentStyle={{
                            backgroundColor: "var(--bg-surface)",
                            borderColor: "var(--border-strong)",
                            color: "var(--text-primary)",
                            borderRadius: 12,
                            fontSize: 12,
                          }}
                          labelStyle={{ color: "var(--text-secondary)" }}
                          itemStyle={{ color: "var(--text-primary)" }}
                        />
                        <Bar dataKey="extractions" fill="var(--accent-warm)" radius={[8, 8, 0, 0]} maxBarSize={64} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                </Card>
              )}

              {/* Top Coffees & Aromas */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <Card>
                  <h2 className="font-editorial text-lg font-semibold mb-3">
                    {isFr ? "Cafés les mieux évalués" : "Highest-rated coffees"}
                  </h2>
                  {o.top_coffees?.length ? (
                    <div className="flex flex-col gap-2">
                      {o.top_coffees.map((c: any) => (
                        <div key={c.name} className="flex items-center justify-between text-sm">
                          <span className="truncate">{c.name}</span>
                          <Badge tone="warm" className="font-telemetry">
                            {c.avg_rating}/10 (n={c.sample_size})
                          </Badge>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <p className="text-xs" style={{ color: "var(--text-muted)" }}>—</p>
                  )}
                </Card>

                <Card>
                  <h2 className="font-editorial text-lg font-semibold mb-3">
                    {isFr ? "Distribution aromatique" : "Aroma distribution"}
                  </h2>
                  {o.aroma_distribution?.length ? (
                    <div className="flex flex-wrap gap-2">
                      {o.aroma_distribution.map((a: any) => (
                        <Badge key={a.category} tone="olive">
                          {t(`tasting.aromaCategories.${a.category}`)} · {a.count}
                        </Badge>
                      ))}
                    </div>
                  ) : (
                    <p className="text-xs" style={{ color: "var(--text-muted)" }}>—</p>
                  )}
                </Card>
              </div>
            </div>
          )}
        </>
      )}

      {tab === "taste" && (
        <div className="flex flex-col gap-4">
          <Card>
            <div className="flex flex-wrap items-center justify-between gap-2 mb-3">
              <div>
                <h2 className="font-editorial text-xl font-semibold">
                  {isFr ? "Radar gustatif personnel" : "Personal Taste Radar"}
                </h2>
                <p className="text-xs mt-0.5" style={{ color: "var(--text-secondary)" }}>
                  {isFr
                    ? `Établi à partir de n = ${tp.sample_size ?? 0} extraction(s) notée(s). Une corrélation n'implique pas une causalité.`
                    : `Built from n = ${tp.sample_size ?? 0} rated extraction(s). Correlation does not imply causation.`}
                </p>
              </div>
              <Badge tone={tp.sufficient_data ? "olive" : "neutral"}>
                {tp.sufficient_data
                  ? isFr ? "Signal exploitable" : "Actionable signal"
                  : isFr ? "Données encore limitées (n < 3)" : "Limited data (n < 3)"}
              </Badge>
            </div>

            {tp.radar && (
              <div className="h-72 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <RadarChart data={tp.radar}>
                    <PolarGrid stroke="var(--border-subtle)" />
                    <PolarAngleAxis
                      dataKey="axis"
                      tick={{ fontSize: 12, fill: "var(--text-secondary)" }}
                    />
                    <Radar
                      name="Profil"
                      dataKey="score"
                      stroke="var(--accent-warm)"
                      fill="var(--accent-warm)"
                      fillOpacity={0.35}
                    />
                    <Tooltip
                      contentStyle={{
                        backgroundColor: "var(--bg-surface)",
                        borderColor: "var(--border-strong)",
                        color: "var(--text-primary)",
                        borderRadius: 12,
                        fontSize: 12,
                      }}
                      labelStyle={{ color: "var(--text-secondary)" }}
                      itemStyle={{ color: "var(--text-primary)" }}
                    />
                  </RadarChart>
                </ResponsiveContainer>
              </div>
            )}
          </Card>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <Card>
              <div className="text-xs font-semibold uppercase" style={{ color: "var(--text-muted)" }}>
                {isFr ? "Origines préférées" : "Preferred origins"}
              </div>
              <div className="mt-2 flex flex-col gap-1.5 text-sm">
                {tp.preferred_origins?.length ? (
                  tp.preferred_origins.map((item: any) => (
                    <div key={item.label} className="flex justify-between">
                      <span>{item.label}</span>
                      <span className="font-telemetry text-xs" style={{ color: "var(--accent-warm)" }}>
                        {item.avg_rating}/10 (n={item.sample_size})
                      </span>
                    </div>
                  ))
                ) : (
                  <span className="text-xs" style={{ color: "var(--text-muted)" }}>—</span>
                )}
              </div>
            </Card>

            <Card>
              <div className="text-xs font-semibold uppercase" style={{ color: "var(--text-muted)" }}>
                {isFr ? "Procédés préférés" : "Preferred processes"}
              </div>
              <div className="mt-2 flex flex-col gap-1.5 text-sm">
                {tp.preferred_processes?.length ? (
                  tp.preferred_processes.map((item: any) => (
                    <div key={item.label} className="flex justify-between">
                      <span>{item.label}</span>
                      <span className="font-telemetry text-xs" style={{ color: "var(--accent-warm)" }}>
                        {item.avg_rating}/10 (n={item.sample_size})
                      </span>
                    </div>
                  ))
                ) : (
                  <span className="text-xs" style={{ color: "var(--text-muted)" }}>—</span>
                )}
              </div>
            </Card>

            <Card>
              <div className="text-xs font-semibold uppercase" style={{ color: "var(--text-muted)" }}>
                {isFr ? "Ratio le mieux noté" : "Best-rated ratio"}
              </div>
              <div className="font-telemetry text-2xl font-semibold mt-2">
                {tp.sweet_spot_ratio != null ? `1:${tp.sweet_spot_ratio}` : "—"}
              </div>
              <div className="text-xs mt-1" style={{ color: "var(--text-muted)" }}>
                n = {tp.sweet_spot_ratio_n ?? 0}
              </div>
            </Card>
          </div>
        </div>
      )}

      {tab === "wrapped" && (
        <div className="flex flex-col gap-4">
          <div className="flex items-center gap-2">
            <Select value={String(year)} onChange={(e) => setYear(parseInt(e.target.value, 10))} className="w-32">
              {[currentYear, currentYear - 1, currentYear - 2].map((y) => (
                <option key={y} value={y}>{y}</option>
              ))}
            </Select>
          </div>

          {!wr.has_data ? (
            <EmptyState
              icon={<Sparkles className="w-6 h-6" />}
              title={`BaristApp Wrapped ${year}`}
              description={
                isFr
                  ? `Aucune extraction enregistrée pour ${year}. Votre rétrospective annuelle se construira automatiquement au fil de vos tasses.`
                  : `No extractions logged in ${year} yet. Your annual recap builds automatically from your real brews.`
              }
            />
          ) : (
            <Card className="p-6 flex flex-col gap-5">
              <div className="flex items-center gap-3">
                <div className="w-11 h-11 rounded-2xl grid place-items-center text-white" style={{ backgroundColor: "var(--accent-warm)" }}>
                  <Award className="w-6 h-6" />
                </div>
                <div>
                  <div className="text-xs uppercase font-semibold tracking-wider" style={{ color: "var(--accent-warm)" }}>
                    BaristApp Wrapped
                  </div>
                  <h2 className="font-editorial text-2xl font-semibold">
                    {isFr ? `Votre année café ${year}` : `Your ${year} Coffee Year`}
                  </h2>
                </div>
              </div>

              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 font-telemetry">
                <div className="rounded-xl p-3.5" style={{ backgroundColor: "var(--bg-subtle)" }}>
                  <div className="text-[11px] font-sans" style={{ color: "var(--text-muted)" }}>
                    {isFr ? "Tasses préparées" : "Cups brewed"}
                  </div>
                  <div className="text-2xl font-semibold mt-1">{wr.total_extractions}</div>
                </div>
                <div className="rounded-xl p-3.5" style={{ backgroundColor: "var(--bg-subtle)" }}>
                  <div className="text-[11px] font-sans" style={{ color: "var(--text-muted)" }}>
                    {isFr ? "Café moulu" : "Coffee ground"}
                  </div>
                  <div className="text-2xl font-semibold mt-1">{wr.total_grams_brewed} g</div>
                </div>
                <div className="rounded-xl p-3.5" style={{ backgroundColor: "var(--bg-subtle)" }}>
                  <div className="text-[11px] font-sans" style={{ color: "var(--text-muted)" }}>
                    {isFr ? "Cafés explorés" : "Coffees explored"}
                  </div>
                  <div className="text-2xl font-semibold mt-1">{wr.unique_coffees}</div>
                </div>
                <div className="rounded-xl p-3.5" style={{ backgroundColor: "var(--bg-subtle)" }}>
                  <div className="text-[11px] font-sans" style={{ color: "var(--text-muted)" }}>
                    {isFr ? "Jours actifs" : "Active days"}
                  </div>
                  <div className="text-2xl font-semibold mt-1">{wr.active_brew_days}</div>
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-sm">
                {wr.top_coffee && (
                  <div className="rounded-xl p-3.5 border" style={{ borderColor: "var(--border-subtle)" }}>
                    <div className="text-xs" style={{ color: "var(--text-muted)" }}>{isFr ? "Café favori" : "Top coffee"}</div>
                    <div className="font-editorial text-lg font-semibold mt-0.5">{wr.top_coffee}</div>
                  </div>
                )}
                {wr.top_origin && (
                  <div className="rounded-xl p-3.5 border" style={{ borderColor: "var(--border-subtle)" }}>
                    <div className="text-xs" style={{ color: "var(--text-muted)" }}>{isFr ? "Origine n°1" : "Top origin"}</div>
                    <div className="font-editorial text-lg font-semibold mt-0.5">{wr.top_origin}</div>
                  </div>
                )}
                {wr.top_aroma && (
                  <div className="rounded-xl p-3.5 border" style={{ borderColor: "var(--border-subtle)" }}>
                    <div className="text-xs" style={{ color: "var(--text-muted)" }}>{isFr ? "Arôme signature" : "Signature aroma"}</div>
                    <div className="font-editorial text-lg font-semibold mt-0.5">{wr.top_aroma}</div>
                  </div>
                )}
                {wr.highest_rated_shot && (
                  <div className="rounded-xl p-3.5 border" style={{ borderColor: "var(--border-subtle)" }}>
                    <div className="text-xs" style={{ color: "var(--text-muted)" }}>{isFr ? "Meilleure tasse" : "Best cup"}</div>
                    <div className="font-editorial text-lg font-semibold mt-0.5">
                      {wr.highest_rated_shot.coffee} ({wr.highest_rated_shot.rating}/10)
                    </div>
                  </div>
                )}
              </div>
            </Card>
          )}
        </div>
      )}
    </div>
  );
}
