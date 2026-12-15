import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useNavigate } from "react-router-dom";
import { Award, BookOpen, Copy, GitCompare, Heart, Play, Plus, Star, Trash2 } from "lucide-react";
import { api } from "@/lib/api";
import { formatBrewRatio, formatCurrency } from "@/lib/calculations";
import { useI18n } from "@/i18n";
import { useToast } from "@/components/ui/ToastProvider";
import type { Extraction } from "@/lib/types";
import { Badge, Button, Card, EmptyState, Modal, Select, Skeleton } from "@/components/ui/Primitives";

export function ExtractionsHistoryPage() {
  const { locale, t } = useI18n();
  const isFr = locale !== "en";
  const { notify } = useToast();
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  const [coffeeFilter, setCoffeeFilter] = useState("");
  const [methodFilter, setMethodFilter] = useState("");
  const [favoriteOnly, setFavoriteOnly] = useState(false);
  const [selectedIds, setSelectedIds] = useState<string[]>([]);
  const [compareOpen, setCompareOpen] = useState(false);

  const { data: coffees = [] } = useQuery({
    queryKey: ["coffees", "filter"],
    queryFn: () => api.listCoffees(),
  });

  const { data: extractions = [], isLoading } = useQuery({
    queryKey: ["extractions", coffeeFilter, methodFilter, favoriteOnly],
    queryFn: () =>
      api.listExtractions({
        coffee_id: coffeeFilter || undefined,
        method: methodFilter || undefined,
        favorite_only: favoriteOnly || undefined,
        limit: 100,
      }),
  });

  const invalidate = () => {
    void queryClient.invalidateQueries({ queryKey: ["extractions"] });
    void queryClient.invalidateQueries({ queryKey: ["dashboard-today"] });
    void queryClient.invalidateQueries({ queryKey: ["coffees"] });
    void queryClient.invalidateQueries({ queryKey: ["budget-dashboard"] });
  };

  const duplicateMutation = useMutation({
    mutationFn: (id: string) => api.duplicateExtraction(id),
    onSuccess: () => {
      invalidate();
      notify(t("extractions.duplicate"));
    },
    onError: (err) => notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error"),
  });

  const patchMutation = useMutation({
    mutationFn: ({ id, payload }: { id: string; payload: Record<string, unknown> }) =>
      api.updateExtraction(id, payload),
    onSuccess: () => invalidate(),
    onError: (err) => notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error"),
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => api.deleteExtraction(id),
    onSuccess: () => {
      invalidate();
      notify(t("app.delete"));
    },
    onError: (err) => notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error"),
  });

  const toggleSelect = (id: string) => {
    setSelectedIds((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : prev.length < 4 ? [...prev, id] : prev
    );
  };

  const comparedShots: Extraction[] = extractions.filter((e) => selectedIds.includes(e.id));

  return (
    <div className="flex flex-col gap-5">
      <header className="flex flex-col sm:flex-row sm:items-end justify-between gap-3">
        <h1 className="font-editorial text-3xl font-semibold">{t("extractions.historyTitle")}</h1>
        <div className="flex items-center gap-2">
          {selectedIds.length >= 2 && (
            <Button variant="warm" size="sm" onClick={() => setCompareOpen(true)}>
              <GitCompare className="w-4 h-4" />
              {t("extractions.compare", { count: selectedIds.length })}
            </Button>
          )}
          <Button onClick={() => navigate("/extract")}>
            <Plus className="w-4 h-4" />
            {t("extractions.newTitle")}
          </Button>
        </div>
      </header>

      {/* Filters */}
      <div className="flex flex-wrap items-center gap-2.5">
        <Select
          value={coffeeFilter}
          onChange={(e) => setCoffeeFilter(e.target.value)}
          className="w-full sm:w-48"
        >
          <option value="">{t("app.all")} ({t("nav.coffees")})</option>
          {coffees.map((c) => (
            <option key={c.id} value={c.id}>
              {c.name}
            </option>
          ))}
        </Select>

        <Select
          value={methodFilter}
          onChange={(e) => setMethodFilter(e.target.value)}
          className="w-full sm:w-40"
        >
          <option value="">{t("app.all")} ({t("extractions.fields.method")})</option>
          {(["espresso", "ristretto", "lungo", "v60", "aeropress", "chemex", "french_press", "moka", "cold_brew"] as const).map((m) => (
            <option key={m} value={m}>
              {t(`extractions.methods.${m}`)}
            </option>
          ))}
        </Select>

        <button
          type="button"
          onClick={() => setFavoriteOnly((v) => !v)}
          className="inline-flex items-center gap-1.5 px-3 py-2.5 rounded-xl text-xs font-medium border cursor-pointer"
          style={{
            backgroundColor: favoriteOnly ? "var(--accent-warm)" : "var(--bg-surface)",
            color: favoriteOnly ? "#FFFFFF" : "var(--text-secondary)",
            borderColor: favoriteOnly ? "var(--accent-warm)" : "var(--border-subtle)",
          }}
        >
          <Heart className={`w-3.5 h-3.5 ${favoriteOnly ? "fill-current" : ""}`} />
          {t("coffees.favoritesOnly")}
        </button>

        {selectedIds.length > 0 && (
          <Button size="sm" variant="ghost" onClick={() => setSelectedIds([])}>
            {t("extractions.clearSelection")}
          </Button>
        )}
      </div>

      {isLoading ? (
        <div className="flex flex-col gap-3">
          <Skeleton className="h-28" />
          <Skeleton className="h-28" />
        </div>
      ) : extractions.length === 0 ? (
        <EmptyState
          icon={<BookOpen className="w-6 h-6" />}
          title={t("extractions.emptyHistory")}
          description={t("today.emptyBody")}
          action={
            <Button onClick={() => navigate("/extract")}>
              <Plus className="w-4 h-4" />
              {t("extractions.newTitle")}
            </Button>
          }
        />
      ) : (
        <div className="flex flex-col gap-3">
          {extractions.map((shot) => {
            const isSelected = selectedIds.includes(shot.id);
            const shotCost = shot.direct_cost ?? shot.estimated_cost;
            return (
              <Card key={shot.id} className="p-4 flex flex-col gap-3">
                <div className="flex items-start justify-between gap-3">
                  <div className="flex items-start gap-3 min-w-0">
                    <input
                      type="checkbox"
                      checked={isSelected}
                      onChange={() => toggleSelect(shot.id)}
                      aria-label="Select for comparison"
                      className="mt-1 accent-[var(--accent-primary)] cursor-pointer"
                    />
                    <div className="min-w-0">
                      <div className="flex flex-wrap items-center gap-1.5">
                        <span className="font-semibold text-base truncate">
                          {shot.coffee_name_snapshot || t(`extractions.methods.${shot.method}`)}
                        </span>
                        <Badge>{t(`extractions.methods.${shot.method}`)}</Badge>
                        {shotCost != null && (
                          <Badge tone="olive" className="font-telemetry">
                            {formatCurrency(shotCost, shot.estimated_cost_currency || "EUR", locale)}
                          </Badge>
                        )}
                        {shot.is_reference && (
                          <Badge tone="olive">
                            <Award className="w-3 h-3" />
                            {t("app.reference")}
                          </Badge>
                        )}
                      </div>
                      <div className="text-xs mt-0.5" style={{ color: "var(--text-muted)" }}>
                        {new Date(shot.extracted_at).toLocaleString(locale, { dateStyle: "short", timeStyle: "short" })}
                        {shot.machine_name_snapshot ? ` · ${shot.machine_name_snapshot}` : ""}
                        {shot.grinder_name_snapshot ? ` · ${shot.grinder_name_snapshot}` : ""}
                      </div>
                    </div>
                  </div>

                  {shot.tasting?.overall_rating != null && (
                    <Badge tone="warm" className="shrink-0">
                      <Star className="w-3 h-3 fill-current" />
                      <span className="font-telemetry">{shot.tasting.overall_rating.toFixed(1)}/10</span>
                    </Badge>
                  )}
                </div>

                {/* Telemetry row */}
                <div className="grid grid-cols-2 sm:grid-cols-5 gap-2 font-telemetry text-xs">
                  <div className="rounded-xl px-3 py-2" style={{ backgroundColor: "var(--bg-subtle)" }}>
                    <span style={{ color: "var(--text-muted)" }}>{isFr ? "Dose : " : "Dose: "}</span>
                    <strong>{shot.dose_g != null ? `${shot.dose_g}g` : "—"}</strong>
                  </div>
                  <div className="rounded-xl px-3 py-2" style={{ backgroundColor: "var(--bg-subtle)" }}>
                    <span style={{ color: "var(--text-muted)" }}>{isFr ? "Tasse : " : "Out: "}</span>
                    <strong>{shot.yield_g != null ? `${shot.yield_g}g` : "—"}</strong>
                  </div>
                  <div className="rounded-xl px-3 py-2" style={{ backgroundColor: "var(--bg-subtle)" }}>
                    <span style={{ color: "var(--text-muted)" }}>{isFr ? "Durée : " : "Time: "}</span>
                    <strong>{shot.duration_s != null ? `${shot.duration_s}s` : "—"}</strong>
                  </div>
                  <div className="rounded-xl px-3 py-2" style={{ backgroundColor: "var(--bg-subtle)" }}>
                    <span style={{ color: "var(--text-muted)" }}>Ratio: </span>
                    <strong>{formatBrewRatio(shot.brew_ratio)}</strong>
                  </div>
                  <div className="rounded-xl px-3 py-2 col-span-2 sm:col-span-1" style={{ backgroundColor: "var(--bg-subtle)" }}>
                    <span style={{ color: "var(--text-muted)" }}>{isFr ? "Mouture : " : "Grind: "}</span>
                    <strong>
                      {shot.grind_setting ? `${shot.grind_setting} ${shot.grinder_unit_snapshot ?? ""}` : "—"}
                    </strong>
                  </div>
                </div>

                {shot.tasting && shot.tasting.aromas.length > 0 && (
                  <div className="flex flex-wrap gap-1.5">
                    {shot.tasting.aromas.map((a, idx) => (
                      <Badge key={`${a.descriptor}-${idx}`} tone="neutral">
                        {a.descriptor} {"●".repeat(a.intensity)}
                      </Badge>
                    ))}
                  </div>
                )}

                {shot.notes && (
                  <p className="text-xs leading-relaxed" style={{ color: "var(--text-secondary)" }}>
                    {shot.notes}
                  </p>
                )}

                {/* Actions */}
                <div className="flex flex-wrap items-center gap-1.5 pt-2 border-t" style={{ borderColor: "var(--border-subtle)" }}>
                  <Button size="sm" variant="secondary" onClick={() => navigate(`/extract?from=${shot.id}`)}>
                    <Play className="w-3.5 h-3.5" />
                    {t("extractions.reproduce")}
                  </Button>
                  <Button size="sm" variant="ghost" onClick={() => duplicateMutation.mutate(shot.id)}>
                    <Copy className="w-3.5 h-3.5" />
                    {t("extractions.duplicate")}
                  </Button>
                  <Button
                    size="sm"
                    variant="ghost"
                    onClick={async () => {
                      try {
                        await api.createRecipeFromExtraction(shot.id);
                        void queryClient.invalidateQueries({ queryKey: ["recipes"] });
                        notify(isFr ? "Ajouté aux recettes" : "Saved to recipes");
                      } catch (err) {
                        notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error");
                      }
                    }}
                  >
                    {isFr ? "+ Recette" : "+ Recipe"}
                  </Button>
                  <Button
                    size="sm"
                    variant="ghost"
                    onClick={() => patchMutation.mutate({ id: shot.id, payload: { is_favorite: !shot.is_favorite } })}
                    aria-label={t("app.favorite")}
                  >
                    <Heart className={`w-3.5 h-3.5 ${shot.is_favorite ? "fill-current text-[var(--accent-warm)]" : ""}`} />
                  </Button>
                  <Button
                    size="sm"
                    variant="ghost"
                    onClick={() => patchMutation.mutate({ id: shot.id, payload: { is_reference: !shot.is_reference } })}
                  >
                    <Award className="w-3.5 h-3.5" />
                    {shot.is_reference ? t("extractions.unmarkReference") : t("extractions.markReference")}
                  </Button>
                  <Button
                    size="sm"
                    variant="ghost"
                    className="ml-auto"
                    onClick={() => {
                      if (window.confirm(t("app.confirmDelete"))) deleteMutation.mutate(shot.id);
                    }}
                    aria-label={t("app.delete")}
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                  </Button>
                </div>
              </Card>
            );
          })}
        </div>
      )}

      {/* Side-by-side comparison modal */}
      <Modal open={compareOpen} onClose={() => setCompareOpen(false)} title={t("extractions.compareTitle")}>
        <div className="overflow-x-auto">
          <table className="w-full text-xs text-left border-collapse">
            <thead>
              <tr className="border-b" style={{ borderColor: "var(--border-subtle)" }}>
                <th className="py-2 pr-3" style={{ color: "var(--text-muted)" }}>Param.</th>
                {comparedShots.map((s) => (
                  <th key={s.id} className="py-2 px-2 font-semibold">
                    {s.coffee_name_snapshot || s.method}
                    <div className="font-normal text-[10px]" style={{ color: "var(--text-muted)" }}>
                      {new Date(s.extracted_at).toLocaleDateString(locale)}
                    </div>
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="font-telemetry">
              {[
                { label: "Dose", get: (s: Extraction) => (s.dose_g != null ? `${s.dose_g}g` : "—") },
                { label: "Yield", get: (s: Extraction) => (s.yield_g != null ? `${s.yield_g}g` : "—") },
                { label: "Time", get: (s: Extraction) => (s.duration_s != null ? `${s.duration_s}s` : "—") },
                { label: "Ratio", get: (s: Extraction) => formatBrewRatio(s.brew_ratio) },
                { label: "Flow", get: (s: Extraction) => (s.avg_flow_rate_g_s != null ? `${s.avg_flow_rate_g_s} g/s` : "—") },
                { label: "Grind", get: (s: Extraction) => s.grind_setting ?? "—" },
                { label: "Rating", get: (s: Extraction) => (s.tasting?.overall_rating != null ? `${s.tasting.overall_rating}/10` : "—") },
              ].map((row) => (
                <tr key={row.label} className="border-b" style={{ borderColor: "var(--border-subtle)" }}>
                  <td className="py-2 pr-3 font-sans" style={{ color: "var(--text-secondary)" }}>
                    {row.label}
                  </td>
                  {comparedShots.map((s) => (
                    <td key={s.id} className="py-2 px-2">
                      {row.get(s)}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Modal>
    </div>
  );
}
