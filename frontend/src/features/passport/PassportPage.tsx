import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  Award,
  BookOpen,
  Globe,
  Heart,
  MapPin,
  Sparkles,
  Stamp,
  Star,
  TrendingUp,
} from "lucide-react";
import { api } from "@/lib/api";
import { formatCurrency } from "@/lib/calculations";
import { useI18n } from "@/i18n";
import { useToast } from "@/components/ui/ToastProvider";
import { Badge, Button, Card, EmptyState, Input, Modal, Skeleton } from "@/components/ui/Primitives";
import { WorldCoffeeMap, type MapCountryPoint } from "./WorldCoffeeMap";

type PassportTab = "map" | "stamps" | "achievements" | "recommendations";

function PassportStampSvg({ motif }: { motif: string }) {
  // Original heirloom travel-stamp emblem rendered purely in SVG
  return (
    <svg viewBox="0 0 64 64" className="w-12 h-12 shrink-0" aria-hidden="true">
      <circle
        cx="32"
        cy="32"
        r="29"
        fill="none"
        stroke="var(--accent-warm)"
        strokeWidth="1.5"
        strokeDasharray="3 2.5"
      />
      <circle cx="32" cy="32" r="23" fill="var(--accent-warm-soft)" stroke="var(--accent-warm)" strokeWidth="1" />
      {motif === "volcano" || motif === "andes" || motif === "peak" ? (
        <path d="M16 42 L28 22 L35 32 L41 25 L48 42 Z" fill="none" stroke="var(--accent-warm)" strokeWidth="1.8" strokeLinejoin="round" />
      ) : motif === "island" || motif === "sun" ? (
        <>
          <circle cx="32" cy="28" r="6" fill="none" stroke="var(--accent-warm)" strokeWidth="1.8" />
          <path d="M18 41 Q32 35 46 41" fill="none" stroke="var(--accent-warm)" strokeWidth="1.8" />
        </>
      ) : (
        <path d="M32 19 C39 24 41 35 32 45 C23 35 25 24 32 19 Z M32 23 L32 42" fill="none" stroke="var(--accent-warm)" strokeWidth="1.7" />
      )}
    </svg>
  );
}

export function PassportPage() {
  const { locale, t } = useI18n();
  const isFr = locale !== "en";
  const { notify } = useToast();
  const queryClient = useQueryClient();

  const [tab, setTab] = useState<PassportTab>("map");
  const [searchCountry, setSearchCountry] = useState("");
  const [selectedCode, setSelectedCode] = useState<string | null>(null);
  const [useAiRecs, setUseAiRecs] = useState(false);

  const { data: overview, isLoading } = useQuery({
    queryKey: ["passport-overview"],
    queryFn: api.getPassportOverview,
  });

  const { data: countryDetail, isLoading: loadingDetail } = useQuery({
    queryKey: ["passport-country", selectedCode],
    queryFn: () => api.getPassportCountry(selectedCode!),
    enabled: Boolean(selectedCode),
  });

  const { data: recsData, isLoading: loadingRecs } = useQuery({
    queryKey: ["passport-recommendations", useAiRecs],
    queryFn: () => api.getPassportRecommendations(useAiRecs),
    enabled: tab === "recommendations",
  });

  const wishlistMutation = useMutation({
    mutationFn: (code: string) => api.addPassportCountryWishlist(code),
    onSuccess: (res) => {
      void queryClient.invalidateQueries({ queryKey: ["coffees"] });
      notify(
        isFr
          ? `« ${res.name} » ajouté à votre Wishlist !`
          : `"${res.name}" added to your Wishlist!`
      );
    },
    onError: (err) => notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error"),
  });

  const d = (overview ?? {}) as Record<string, any>;
  const mapCountries: MapCountryPoint[] = Array.isArray(d.map_countries) ? d.map_countries : [];
  const stamps: Array<Record<string, any>> = Array.isArray(d.stamps) ? d.stamps : [];
  const achievements: Array<Record<string, any>> = Array.isArray(d.achievements) ? d.achievements : [];
  const stats = (d.stats ?? {}) as Record<string, any>;
  const detail = (countryDetail ?? null) as Record<string, any> | null;
  const recs = (recsData ?? {}) as Record<string, any>;

  const filteredCountries = mapCountries.filter((c) => {
    if (!searchCountry.trim()) return true;
    const q = searchCountry.toLowerCase();
    return c.name.toLowerCase().includes(q) || c.continent_label.toLowerCase().includes(q);
  });

  return (
    <div className="flex flex-col gap-6">
      {/* Passport Cover Hero Header */}
      <section className="surface-hero rounded-3xl p-6 sm:p-7 flex flex-col gap-4 relative overflow-hidden">
        <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
          <div>
            <span className="text-[11px] font-semibold uppercase tracking-[0.16em]" style={{ color: "#DF9E64" }}>
              {isFr ? "Carnet de voyage café" : "Specialty coffee travelogue"}
            </span>
            <h1 className="font-editorial text-3xl sm:text-4xl font-medium mt-1">Coffee Passport</h1>
            <p className="text-xs sm:text-sm mt-1.5 max-w-xl" style={{ color: "var(--text-on-espresso-muted)" }}>
              {isFr
                ? "Chaque nouvelle origine réellement dégustée dans votre journal débloque un tampon officiel dans votre passeport."
                : "Every new producing country you actually brew and taste unlocks an official stamp in your passport."}
            </p>
          </div>

          <div className="flex items-center gap-4 shrink-0">
            <div className="text-right">
              <div className="font-telemetry text-3xl font-semibold text-[#FAF5EE]">
                {d.discovered_count ?? 0}
                <span className="text-base font-normal opacity-60"> / {d.total_countries ?? 25}</span>
              </div>
              <div className="text-[11px]" style={{ color: "var(--text-on-espresso-muted)" }}>
                {isFr ? "Origines dégustées" : "Origins tasted"} ({d.global_progress_pct ?? 0}%)
              </div>
            </div>
          </div>
        </div>

        <div className="h-2 rounded-full overflow-hidden bg-white/15">
          <div
            className="h-full rounded-full transition-all duration-500"
            style={{ width: `${d.global_progress_pct ?? 0}%`, backgroundColor: "#DF9E64" }}
          />
        </div>

        <div className="flex flex-wrap items-center justify-between gap-2 text-xs" style={{ color: "var(--text-on-espresso-muted)" }}>
          <span>
            {d.latest_discovery
              ? `${isFr ? "Dernière découverte" : "Latest discovery"} : ${d.latest_discovery.flag} ${d.latest_discovery.country_name}`
              : isFr
                ? "Enregistrez une extraction avec un pays d'origine pour débloquer votre premier tampon."
                : "Log an extraction with an origin country to unlock your first passport stamp."}
          </span>
          <span className="font-telemetry">
            {d.unlocked_achievements_count ?? 0} / {achievements.length} {isFr ? "succès" : "badges"}
          </span>
        </div>
      </section>

      {/* Module Tabs */}
      <div className="flex flex-wrap items-center gap-2 border-b pb-3" style={{ borderColor: "var(--border-subtle)" }}>
        {(
          [
            ["map", isFr ? "Carte & Pays" : "World Map", Globe],
            ["stamps", isFr ? `Tampons (${stamps.length})` : `Stamps (${stamps.length})`, Stamp],
            ["achievements", isFr ? "Succès & Stats" : "Badges & Stats", Award],
            ["recommendations", isFr ? "Recommandations" : "Recommendations", Sparkles],
          ] as const
        ).map(([key, label, Icon]) => (
          <button
            key={key}
            type="button"
            onClick={() => setTab(key)}
            className="inline-flex items-center gap-2 px-4 py-2 rounded-full text-xs font-semibold cursor-pointer border"
            style={{
              backgroundColor: tab === key ? "var(--accent-primary)" : "var(--bg-surface)",
              color: tab === key ? "var(--accent-primary-fg)" : "var(--text-secondary)",
              borderColor: tab === key ? "var(--accent-primary)" : "var(--border-subtle)",
            }}
          >
            <Icon className="w-3.5 h-3.5" />
            {label}
          </button>
        ))}
      </div>

      {isLoading ? (
        <Skeleton className="h-72 w-full" />
      ) : (
        <>
          {/* ==================== TAB 1: WORLD MAP & COUNTRY ATLAS ==================== */}
          {tab === "map" && (
            <div className="flex flex-col gap-5">
              <WorldCoffeeMap
                countries={mapCountries}
                isFr={isFr}
                onSelectCountry={(code) => setSelectedCode(code)}
              />

              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                <h2 className="font-editorial text-2xl font-medium">
                  {isFr ? "Atlas des 25 pays producteurs" : "Atlas of 25 Producing Countries"}
                </h2>
                <Input
                  placeholder={isFr ? "Filtrer un pays ou continent…" : "Filter country or continent…"}
                  value={searchCountry}
                  onChange={(e) => setSearchCountry(e.target.value)}
                  className="sm:max-w-xs"
                />
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3.5">
                {filteredCountries.map((c) => (
                  <Card
                    key={c.code}
                    onClick={() => setSelectedCode(c.code)}
                    className="p-4 flex items-center justify-between gap-3"
                  >
                    <div className="flex items-center gap-3 min-w-0">
                      <span className="text-2xl shrink-0">{c.flag}</span>
                      <div className="min-w-0">
                        <div className="font-semibold text-sm truncate">{c.name}</div>
                        <div className="text-[11px] truncate" style={{ color: "var(--text-muted)" }}>
                          {c.continent_label}
                        </div>
                      </div>
                    </div>
                    <div className="flex flex-col items-end gap-1 shrink-0">
                      <Badge tone={c.status === "tasted" ? "warm" : "neutral"}>
                        {c.status === "tasted"
                          ? `${c.extraction_count} ${isFr ? "tasse(s)" : "brew(s)"}`
                          : isFr
                            ? "À découvrir"
                            : "Explore"}
                      </Badge>
                      {c.avg_rating != null && (
                        <span className="font-telemetry text-[11px] inline-flex items-center gap-0.5" style={{ color: "var(--accent-warm)" }}>
                          <Star className="w-3 h-3 fill-current" />
                          {c.avg_rating}
                        </span>
                      )}
                    </div>
                  </Card>
                ))}
              </div>
            </div>
          )}

          {/* ==================== TAB 2: PASSPORT STAMP COLLECTION ==================== */}
          {tab === "stamps" && (
            <div className="flex flex-col gap-4">
              {stamps.length === 0 ? (
                <EmptyState
                  icon={<Stamp className="w-5 h-5" />}
                  title={isFr ? "Votre passeport attend son premier tampon" : "Your passport awaits its first stamp"}
                  description={
                    isFr
                      ? "Un simple achat ne suffit pas : enregistrez une extraction d'un café dont le pays d'origine est renseigné pour tamponner automatiquement votre passeport."
                      : "Buying beans alone doesn't stamp your passport: log an extraction of a coffee with a producing country to unlock your first stamp."
                  }
                />
              ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {stamps.map((s) => (
                    <Card
                      key={s.code}
                      onClick={() => setSelectedCode(s.code)}
                      className="flex items-center gap-4 border-dashed"
                      style={{ borderColor: "var(--accent-warm)" }}
                    >
                      <PassportStampSvg motif={s.stamp_motif} />
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center justify-between gap-2">
                          <div className="flex items-center gap-2 min-w-0">
                            <span className="text-xl">{s.flag}</span>
                            <h3 className="font-editorial text-xl font-semibold truncate">
                              {s.country_name}
                            </h3>
                          </div>
                          <span className="font-telemetry text-[11px] px-2 py-0.5 rounded-full" style={{ backgroundColor: "var(--accent-warm-soft)", color: "var(--accent-warm)" }}>
                            {s.code}
                          </span>
                        </div>
                        <p className="text-xs mt-1 truncate" style={{ color: "var(--text-secondary)" }}>
                          {isFr ? "Premier café" : "First coffee"} : <strong>{s.first_coffee_name}</strong>
                        </p>
                        <div className="flex flex-wrap items-center gap-x-3 gap-y-1 mt-2 text-[11px] font-telemetry" style={{ color: "var(--text-muted)" }}>
                          <span>
                            {isFr ? "Débloqué le" : "Stamped"} {String(s.first_tasted_at).slice(0, 10)}
                          </span>
                          <span>
                            · {s.extraction_count} {isFr ? "dégustation(s)" : "tasting(s)"}
                          </span>
                          {s.avg_rating != null && (
                            <span style={{ color: "var(--accent-warm)" }}>· ★ {s.avg_rating}/10</span>
                          )}
                        </div>
                      </div>
                    </Card>
                  ))}
                </div>
              )}
            </div>
          )}

          {/* ==================== TAB 3: ACHIEVEMENTS & PERSONAL STATS ==================== */}
          {tab === "achievements" && (
            <div className="flex flex-col gap-6">
              {/* Personal Origin KPIs */}
              <div className="surface-card rounded-2xl grid grid-cols-2 lg:grid-cols-4 divide-y lg:divide-y-0 lg:divide-x overflow-hidden">
                {[
                  {
                    label: isFr ? "Continent préféré" : "Favorite continent",
                    value: stats.favorite_continent || "—",
                  },
                  {
                    label: isFr ? "Origine la plus bue" : "Most-brewed origin",
                    value: stats.favorite_origin
                      ? `${stats.favorite_origin.flag} ${stats.favorite_origin.name}`
                      : "—",
                  },
                  {
                    label: isFr ? "Origine la mieux notée" : "Highest-rated origin",
                    value: stats.highest_rated_origin
                      ? `${stats.highest_rated_origin.flag} ${stats.highest_rated_origin.avg_rating}/10`
                      : "—",
                  },
                  {
                    label: isFr ? "Producteurs vs Torréfaction" : "Producing vs Roasting",
                    value: `${stats.producing_countries_count ?? 0} / ${stats.roaster_countries_count ?? 0}`,
                  },
                ].map((k) => (
                  <div key={k.label} className="px-5 py-4" style={{ borderColor: "var(--border-subtle)" }}>
                    <div className="text-[11px]" style={{ color: "var(--text-muted)" }}>
                      {k.label}
                    </div>
                    <div className="font-editorial text-lg sm:text-xl font-semibold mt-1 truncate">
                      {k.value}
                    </div>
                  </div>
                ))}
              </div>

              {/* Achievements Grid */}
              <section className="flex flex-col gap-3">
                <h2 className="font-editorial text-2xl font-medium">
                  {isFr ? "Succès & Objectifs de découverte" : "Discovery Achievements"}
                </h2>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3.5">
                  {achievements.map((a) => (
                    <Card
                      key={a.id}
                      className="p-4 flex flex-col gap-2.5"
                      style={{
                        opacity: a.unlocked ? 1 : 0.82,
                        borderColor: a.unlocked ? "var(--accent-warm)" : "var(--border-subtle)",
                      }}
                    >
                      <div className="flex items-center justify-between gap-2">
                        <div className="flex items-center gap-2">
                          <Award
                            className="w-4 h-4 shrink-0"
                            style={{ color: a.unlocked ? "var(--accent-warm)" : "var(--text-muted)" }}
                          />
                          <span className="font-semibold text-sm">{a.title}</span>
                        </div>
                        <Badge tone={a.unlocked ? "olive" : "neutral"} className="font-telemetry">
                          {a.current}/{a.target}
                        </Badge>
                      </div>
                      <p className="text-xs" style={{ color: "var(--text-secondary)" }}>
                        {a.criteria}
                      </p>
                      <div className="h-1.5 rounded-full overflow-hidden" style={{ backgroundColor: "var(--bg-subtle)" }}>
                        <div
                          className="h-full rounded-full"
                          style={{
                            width: `${a.progress_pct}%`,
                            backgroundColor: a.unlocked ? "var(--accent-sage)" : "var(--accent-warm)",
                          }}
                        />
                      </div>
                    </Card>
                  ))}
                </div>
              </section>

              {/* Varietals, Processes, Roasting Countries & Value-for-Money */}
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
                <Card className="flex flex-col gap-3">
                  <h3 className="font-editorial text-xl font-medium">
                    {isFr ? "Variétés & Traitements favoris" : "Favorite Varietals & Processes"}
                  </h3>
                  <div className="flex flex-wrap gap-1.5">
                    {(stats.top_varietals || []).map((v: any) => (
                      <Badge key={v.name} tone="warm">
                        {v.name} ({v.count})
                      </Badge>
                    ))}
                    {(stats.top_processes || []).map((p: any) => (
                      <Badge key={p.name} tone="olive">
                        {p.name} ({p.count})
                      </Badge>
                    ))}
                    {!(stats.top_varietals?.length || stats.top_processes?.length) && (
                      <p className="text-xs" style={{ color: "var(--text-muted)" }}>
                        {isFr
                          ? "Renseignez variété et traitement sur vos cafés pour enrichir ces statistiques."
                          : "Fill in varietal and process on your coffees to unlock these stats."}
                      </p>
                    )}
                  </div>

                  {Array.isArray(stats.roaster_countries) && stats.roaster_countries.length > 0 && (
                    <div className="pt-3 border-t flex flex-col gap-2" style={{ borderColor: "var(--border-subtle)" }}>
                      <span className="eyebrow">
                        {isFr ? "Pays de torréfaction (distincts des origines)" : "Roasting countries (distinct from origins)"}
                      </span>
                      <div className="flex flex-wrap gap-1.5">
                        {stats.roaster_countries.map((rc: any) => (
                          <Badge key={rc.country} tone="neutral">
                            <MapPin className="w-3 h-3" />
                            {rc.country} ({rc.extractions})
                          </Badge>
                        ))}
                      </div>
                    </div>
                  )}
                </Card>

                <Card className="flex flex-col gap-3">
                  <div className="flex items-center gap-2">
                    <TrendingUp className="w-4 h-4" style={{ color: "var(--accent-sage)" }} />
                    <h3 className="font-editorial text-xl font-medium">
                      {isFr ? "Origines : qualité vs coût / tasse" : "Origins: Rating vs. Cup Cost"}
                    </h3>
                  </div>
                  {Array.isArray(stats.origin_value_comparison) && stats.origin_value_comparison.length > 0 ? (
                    <div className="divide-y" style={{ borderColor: "var(--border-subtle)" }}>
                      {stats.origin_value_comparison.map((o: any) => (
                        <div key={o.code} className="py-2 flex items-center justify-between text-xs">
                          <span className="font-medium">
                            {o.flag} {o.country_name}
                          </span>
                          <span className="font-telemetry">
                            ★ {o.avg_rating}/10 · {formatCurrency(o.avg_cup_cost, "EUR", locale)}
                          </span>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <p className="text-xs" style={{ color: "var(--text-muted)" }}>
                      {isFr
                        ? "Croisement automatique avec Coffee Budget dès que vos paquets ont un prix et des notes."
                        : "Automatically linked with Coffee Budget once your bags have prices and ratings."}
                    </p>
                  )}
                </Card>
              </div>

              {/* Chronological Discovery Timeline */}
              {Array.isArray(stats.discovery_timeline) && stats.discovery_timeline.length > 0 && (
                <Card className="flex flex-col gap-3">
                  <h3 className="font-editorial text-xl font-medium">
                    {isFr ? "Historique chronologique des découvertes" : "Chronological Discovery Timeline"}
                  </h3>
                  <div className="divide-y" style={{ borderColor: "var(--border-subtle)" }}>
                    {stats.discovery_timeline.map((item: any) => (
                      <div key={item.code} className="py-2.5 flex items-center justify-between gap-3 text-xs">
                        <div className="flex items-center gap-2.5">
                          <span className="text-lg">{item.flag}</span>
                          <div>
                            <div className="font-semibold">{item.country_name}</div>
                            <div style={{ color: "var(--text-muted)" }}>{item.first_coffee_name}</div>
                          </div>
                        </div>
                        <span className="font-telemetry" style={{ color: "var(--text-secondary)" }}>
                          {String(item.discovered_at).slice(0, 10)}
                        </span>
                      </div>
                    ))}
                  </div>
                </Card>
              )}
            </div>
          )}

          {/* ==================== TAB 4: SMART RECOMMENDATIONS ==================== */}
          {tab === "recommendations" && (
            <div className="flex flex-col gap-4">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div>
                  <h2 className="font-editorial text-2xl font-medium">
                    {isFr ? "Prochaines origines suggérées" : "Recommended Next Origins"}
                  </h2>
                  <p className="text-xs mt-1" style={{ color: "var(--text-secondary)" }}>
                    {recs.disclaimer}
                  </p>
                </div>
                <label className="inline-flex items-center gap-2 text-xs font-medium cursor-pointer">
                  <input
                    type="checkbox"
                    checked={useAiRecs}
                    onChange={(e) => setUseAiRecs(e.target.checked)}
                  />
                  {isFr ? "Enrichir l'explication avec mon IA (si activée)" : "Enhance reasoning with my AI (if enabled)"}
                </label>
              </div>

              {loadingRecs ? (
                <Skeleton className="h-44" />
              ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {(recs.recommendations || []).map((r: any) => (
                    <Card key={r.code} className="flex flex-col justify-between gap-3">
                      <div className="flex flex-col gap-2">
                        <div className="flex items-center justify-between gap-2">
                          <div className="flex items-center gap-2">
                            <span className="text-2xl">{r.flag}</span>
                            <div>
                              <h3 className="font-editorial text-xl font-semibold">{r.country_name}</h3>
                              <div className="text-[11px]" style={{ color: "var(--text-muted)" }}>
                                {r.continent_label}
                              </div>
                            </div>
                          </div>
                          {r.source?.startsWith("ai:") && (
                            <Badge tone="warm">
                              <Sparkles className="w-3 h-3" />
                              IA
                            </Badge>
                          )}
                        </div>
                        <p className="text-xs leading-relaxed" style={{ color: "var(--text-primary)" }}>
                          <strong>{isFr ? "Pourquoi cette origine ?" : "Why this origin?"}</strong> {r.why}
                        </p>
                        <p className="text-xs leading-relaxed" style={{ color: "var(--text-secondary)" }}>
                          {r.aromatic_tendencies}
                        </p>
                        <div className="flex flex-wrap gap-1.5 pt-1">
                          {(r.regions || []).map((reg: string) => (
                            <Badge key={reg} tone="neutral">
                              {reg}
                            </Badge>
                          ))}
                        </div>
                      </div>
                      <div className="flex items-center justify-between gap-2 pt-3 border-t" style={{ borderColor: "var(--border-subtle)" }}>
                        <Button size="sm" variant="secondary" onClick={() => setSelectedCode(r.code)}>
                          <BookOpen className="w-3.5 h-3.5" />
                          {isFr ? "Fiche pays" : "Country guide"}
                        </Button>
                        <Button
                          size="sm"
                          variant="warm"
                          onClick={() => wishlistMutation.mutate(r.code)}
                          disabled={wishlistMutation.isPending}
                        >
                          <Heart className="w-3.5 h-3.5" />
                          Wishlist
                        </Button>
                      </div>
                    </Card>
                  ))}
                </div>
              )}
            </div>
          )}
        </>
      )}

      {/* Detailed Country Sheet Modal */}
      <Modal
        open={Boolean(selectedCode)}
        onClose={() => setSelectedCode(null)}
        title={detail ? `${detail.flag} ${detail.name}` : "..."}
      >
        {loadingDetail || !detail ? (
          <Skeleton className="h-64" />
        ) : (
          <div className="flex flex-col gap-4 text-sm leading-relaxed">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex flex-wrap gap-1.5">
                <Badge tone="neutral">{detail.continent_label}</Badge>
                <Badge tone="olive">{detail.altitude}</Badge>
                <Badge tone={detail.tasted ? "warm" : "neutral"}>
                  {detail.tasted
                    ? isFr
                      ? `Tamponné · ${detail.extraction_count} dégustation(s)`
                      : `Stamped · ${detail.extraction_count} tasting(s)`
                    : isFr
                      ? "Pas encore dégusté"
                      : "Not tasted yet"}
                </Badge>
              </div>
              <Button
                size="sm"
                variant="secondary"
                onClick={() => wishlistMutation.mutate(detail.code)}
                disabled={wishlistMutation.isPending}
              >
                <Heart className="w-3.5 h-3.5" />
                {isFr ? "Wishlist" : "Wishlist"}
              </Button>
            </div>

            <div>
              <h3 className="eyebrow mb-1">{isFr ? "Culture café" : "Coffee culture"}</h3>
              <p className="text-xs leading-relaxed" style={{ color: "var(--text-secondary)" }}>
                {detail.culture}
              </p>
            </div>

            <div>
              <h3 className="eyebrow mb-1">{isFr ? "Histoire locale" : "Local history"}</h3>
              <p className="text-xs leading-relaxed" style={{ color: "var(--text-secondary)" }}>
                {detail.history}
              </p>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 rounded-2xl p-3.5 border text-xs" style={{ backgroundColor: "var(--bg-subtle)", borderColor: "var(--border-subtle)" }}>
              <div>
                <strong>{isFr ? "Régions clés" : "Key regions"}:</strong> {(detail.regions || []).join(", ")}
              </div>
              <div>
                <strong>{isFr ? "Variétés" : "Varietals"}:</strong> {(detail.varietals || []).join(", ")}
              </div>
              <div>
                <strong>{isFr ? "Traitements courants" : "Common processes"}:</strong> {(detail.processes || []).join(", ")}
              </div>
              <div>
                <strong>{isFr ? "Récolte" : "Harvest"}:</strong> {detail.harvest}
              </div>
            </div>

            <div>
              <h3 className="eyebrow mb-1">{isFr ? "Terroir & particularités" : "Terroir"}</h3>
              <p className="text-xs leading-relaxed" style={{ color: "var(--text-secondary)" }}>
                {detail.terroir}
              </p>
            </div>

            <div className="rounded-2xl p-3.5 border text-xs" style={{ backgroundColor: "var(--accent-warm-soft)", borderColor: "transparent" }}>
              <strong>{isFr ? "Tendances aromatiques fréquentes (non systématiques)" : "Typical aromatic tendencies (not absolute)"}:</strong>{" "}
              {detail.aromatic_tendencies}
            </div>

            {Array.isArray(detail.tasted_coffees) && detail.tasted_coffees.length > 0 && (
              <div className="pt-2 border-t flex flex-col gap-2" style={{ borderColor: "var(--border-subtle)" }}>
                <h3 className="eyebrow">
                  {isFr ? "Vos cafés dégustés de cette origine" : "Your tasted coffees from this origin"}
                </h3>
                {detail.tasted_coffees.map((c: any) => (
                  <div key={c.id} className="flex items-center justify-between text-xs py-1">
                    <div>
                      <span className="font-semibold">{c.name}</span>
                      {c.roaster && <span style={{ color: "var(--text-muted)" }}> · {c.roaster}</span>}
                    </div>
                    <span className="font-telemetry">
                      {c.extractions}× {c.avg_rating != null ? `· ★ ${c.avg_rating}` : ""}
                    </span>
                  </div>
                ))}
              </div>
            )}

            <div className="pt-2 border-t text-[11px]" style={{ borderColor: "var(--border-subtle)", color: "var(--text-muted)" }}>
              <strong>{isFr ? "Sources documentées" : "Sources"}:</strong> {(detail.sources || []).join(" · ")}
            </div>
          </div>
        )}
      </Modal>
    </div>
  );
}
