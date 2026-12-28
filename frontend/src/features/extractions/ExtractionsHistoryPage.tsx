import { Fragment, useState } from "react";
import { keepPreviousData, useInfiniteQuery, useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useNavigate } from "react-router-dom";
import { Award, BookmarkPlus, BookOpen, Copy, GitCompare, Heart, MoreHorizontal, Play, Plus, Search, Trash2 } from "lucide-react";
import { api } from "@/lib/api";
import { formatBrewRatio, formatCurrency, formatNumber } from "@/lib/calculations";
import { dayHeading } from "@/lib/insights";
import { useDebounced } from "@/lib/useDebounced";
import { CoffeeCover } from "@/components/coffee/CoffeeCover";
import { useI18n } from "@/i18n";
import { useToast } from "@/components/ui/ToastProvider";
import type { Extraction } from "@/lib/types";
import { Badge, Button, Card, EmptyState, Input, Modal, ScoreRing, Select, Skeleton, Stat, useConfirm } from "@/components/ui/Primitives";

const PAGE_SIZE = 50;

export function ExtractionsHistoryPage() {
  const { locale, t } = useI18n();
  const isFr = locale !== "en";
  const { notify } = useToast();
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  const [askDelete, confirmDialog] = useConfirm();

  const [search, setSearch] = useState("");
  const query = useDebounced(search.trim());
  const [coffeeFilter, setCoffeeFilter] = useState("");
  const [methodFilter, setMethodFilter] = useState("");
  const [favoriteOnly, setFavoriteOnly] = useState(false);
  const [selectedIds, setSelectedIds] = useState<string[]>([]);
  const [moreId, setMoreId] = useState<string | null>(null);
  const [compareOpen, setCompareOpen] = useState(false);

  const { data: coffees = [] } = useQuery({
    queryKey: ["coffees", "filter"],
    queryFn: () => api.listCoffees(),
  });

  const { data, isLoading, hasNextPage, isFetchingNextPage, fetchNextPage } = useInfiniteQuery({
    queryKey: ["extractions", "journal", query, coffeeFilter, methodFilter, favoriteOnly],
    initialPageParam: 0,
    queryFn: ({ pageParam }) =>
      api.listExtractions({
        q: query || undefined,
        coffee_id: coffeeFilter || undefined,
        method: methodFilter || undefined,
        favorite_only: favoriteOnly || undefined,
        limit: PAGE_SIZE,
        offset: pageParam || undefined,
      }),
    getNextPageParam: (lastPage, pages) =>
      lastPage.length === PAGE_SIZE ? pages.length * PAGE_SIZE : undefined,
    placeholderData: keepPreviousData,
  });
  // A shot added between two page loads shifts the offsets: never list the same one twice.
  const extractions = [...new Map((data?.pages.flat() ?? []).map((e) => [e.id, e])).values()];
  const coffeeById = new Map(coffees.map((c) => [c.id, c]));
  const filtered = Boolean(query || coffeeFilter || methodFilter || favoriteOnly);
  const now = new Date();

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
        <h1 className="font-editorial text-[2rem] sm:text-4xl leading-tight font-medium">{t("extractions.historyTitle")}</h1>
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
        <div className="relative flex-1 max-sm:basis-[calc(100%-9rem)] sm:min-w-56">
          <Search
            className="w-4 h-4 absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none"
            style={{ color: "var(--text-muted)" }}
          />
          <Input
            type="search"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            aria-label={isFr ? "Rechercher dans le journal" : "Search the journal"}
            placeholder={isFr ? "Café, arôme, note…" : "Coffee, aroma, note…"}
            className="pl-10"
          />
        </div>
        <Select
          value={coffeeFilter}
          onChange={(e) => setCoffeeFilter(e.target.value)}
          className="max-sm:basis-[calc(50%-0.35rem)] min-w-0 w-48 max-sm:order-1"
        >
          <option value="">{isFr ? "Tous les cafés" : "All coffees"}</option>
          {coffees.map((c) => (
            <option key={c.id} value={c.id}>
              {c.name}
            </option>
          ))}
        </Select>

        <Select
          value={methodFilter}
          onChange={(e) => setMethodFilter(e.target.value)}
          className="max-sm:basis-[calc(50%-0.35rem)] min-w-0 w-48 max-sm:order-1"
        >
          <option value="">{isFr ? "Méthodes" : "Methods"}</option>
          {(["espresso", "ristretto", "lungo", "v60", "aeropress", "chemex", "french_press", "moka", "cold_brew"] as const).map((m) => (
            <option key={m} value={m}>
              {t(`extractions.methods.${m}`)}
            </option>
          ))}
        </Select>

        <button
          type="button"
          onClick={() => setFavoriteOnly((v) => !v)}
          className="inline-flex items-center gap-1.5 px-4 min-h-11 rounded-xl text-sm font-medium border cursor-pointer"
          style={{
            backgroundColor: favoriteOnly ? "var(--accent-warm)" : "var(--bg-surface)",
            color: favoriteOnly ? "var(--accent-warm-fg)" : "var(--text-secondary)",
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
      ) : extractions.length === 0 && filtered ? (
        <EmptyState
          icon={<Search className="w-6 h-6" />}
          title={isFr ? "Aucune extraction trouvée" : "No shots found"}
          description={
            isFr
              ? "Essayez un autre mot ou retirez un filtre."
              : "Try another word or remove a filter."
          }
          action={
            <Button
              variant="secondary"
              onClick={() => {
                setSearch("");
                setCoffeeFilter("");
                setMethodFilter("");
                setFavoriteOnly(false);
              }}
            >
              {isFr ? "Tout afficher" : "Show all"}
            </Button>
          }
        />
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
          {extractions.map((shot, index) => {
            const isSelected = selectedIds.includes(shot.id);
            const shotCost = shot.direct_cost ?? shot.estimated_cost;
            const day = dayHeading(shot.extracted_at, now, locale);
            const newDay = index === 0 || day !== dayHeading(extractions[index - 1].extracted_at, now, locale);
            const coffee = shot.coffee_id ? coffeeById.get(shot.coffee_id) : undefined;
            return (
              <Fragment key={shot.id}>
              {newDay && (
                <h2 className={`font-editorial text-xl font-semibold first-letter:uppercase ${index > 0 ? "mt-4" : ""}`}>
                  {day}
                </h2>
              )}
              <Card className="flex flex-col gap-4">
                <div className="flex items-center gap-3.5">
                  <CoffeeCover
                    coffeeId={shot.coffee_id ?? shot.coffee_name_snapshot ?? shot.method}
                    notes={coffee?.advertised_notes}
                    photoId={shot.photo_id ?? coffee?.photo_id}
                    className="size-14 rounded-xl shrink-0"
                  />
                  <div className="min-w-0 flex-1">
                    <h3 className="font-semibold text-lg leading-snug">
                      {shot.coffee_name_snapshot || t(`extractions.methods.${shot.method}`)}
                    </h3>
                    <p className="text-sm mt-0.5" style={{ color: "var(--text-secondary)" }}>
                      {[
                        new Date(shot.extracted_at).toLocaleTimeString(locale, {
                          hour: "2-digit",
                          minute: "2-digit",
                        }),
                        t(`extractions.methods.${shot.method}`),
                        shotCost != null &&
                          formatCurrency(shotCost, shot.estimated_cost_currency || "EUR", locale),
                      ]
                        .filter(Boolean)
                        .join(" · ")}
                    </p>
                    {shot.is_reference && (
                      <Badge tone="olive" className="mt-2">
                        <Award className="w-3.5 h-3.5" />
                        {t("app.reference")}
                      </Badge>
                    )}
                  </div>
                  {shot.tasting?.overall_rating != null && (
                    <ScoreRing value={shot.tasting.overall_rating} />
                  )}
                </div>

                <div className="grid grid-cols-3 sm:grid-cols-5 gap-x-4 gap-y-3">
                  <Stat label="Dose" value={shot.dose_g != null ? `${formatNumber(shot.dose_g, locale)} g` : "—"} />
                  <Stat label={isFr ? "Tasse" : "Out"} value={shot.yield_g != null ? `${formatNumber(shot.yield_g, locale)} g` : "—"} />
                  <Stat label={isFr ? "Durée" : "Time"} value={shot.duration_s != null ? `${formatNumber(shot.duration_s, locale)} s` : "—"} />
                  <Stat label="Ratio" value={formatBrewRatio(shot.brew_ratio, locale)} />
                  <Stat
                    label={isFr ? "Mouture" : "Grind"}
                    value={shot.grind_setting ? `${shot.grind_setting} ${shot.grinder_unit_snapshot ?? ""}` : "—"}
                  />
                </div>

                {((shot.tasting && shot.tasting.aromas.length > 0) || shot.notes) && (
                  <div className="text-sm flex flex-col gap-1">
                    {shot.tasting && shot.tasting.aromas.length > 0 && (
                      <p>{shot.tasting.aromas.map((a) => a.descriptor).join(", ")}</p>
                    )}
                    {shot.notes && (
                      <p className="max-w-prose" style={{ color: "var(--text-secondary)" }}>
                        {shot.notes}
                      </p>
                    )}
                  </div>
                )}

                {/* Actions: the usual one stays visible, the others open on demand */}
                <div className="flex flex-wrap items-center gap-1 sm:gap-2 pt-3 border-t" style={{ borderColor: "var(--border-subtle)" }}>
                  <Button size="sm" variant="secondary" onClick={() => navigate(`/extract?from=${shot.id}`)}>
                    <Play className="max-sm:hidden w-3.5 h-3.5" />
                    {t("extractions.reproduce")}
                  </Button>
                  <button
                    type="button"
                    onClick={() => patchMutation.mutate({ id: shot.id, payload: { is_favorite: !shot.is_favorite } })}
                    aria-label={t("app.favorite")}
                    aria-pressed={shot.is_favorite}
                    className="size-10 grid place-items-center rounded-full cursor-pointer hover:bg-[var(--bg-subtle)]"
                    style={{ color: shot.is_favorite ? "var(--accent-warm)" : "var(--text-muted)" }}
                  >
                    <Heart className={`w-4 h-4 ${shot.is_favorite ? "fill-current" : ""}`} />
                  </button>
                  <button
                    type="button"
                    onClick={() => setMoreId((id) => (id === shot.id ? null : shot.id))}
                    aria-label={isFr ? "Plus d'actions" : "More actions"}
                    aria-expanded={moreId === shot.id}
                    className="size-10 grid place-items-center rounded-full cursor-pointer hover:bg-[var(--bg-subtle)]"
                    style={{ color: "var(--text-secondary)" }}
                  >
                    <MoreHorizontal className="w-5 h-5" />
                  </button>
                  <label
                    className="ml-auto inline-flex items-center gap-2 min-h-10 text-sm cursor-pointer"
                    style={{ color: "var(--text-secondary)" }}
                  >
                    <input
                      type="checkbox"
                      checked={isSelected}
                      onChange={() => toggleSelect(shot.id)}
                      aria-label={isFr ? "Sélectionner pour comparer" : "Select for comparison"}
                      className="size-4 accent-[var(--accent-primary)] cursor-pointer"
                    />
                    {isFr ? "Comparer" : "Compare"}
                  </label>

                  {moreId === shot.id && (
                    <div className="basis-full flex flex-wrap gap-x-1 gap-y-1">
                      <Button size="sm" variant="ghost" onClick={() => duplicateMutation.mutate(shot.id)}>
                        <Copy className="w-4 h-4" />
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
                        <BookmarkPlus className="w-4 h-4" />
                        {isFr ? "Garder en recette" : "Save as recipe"}
                      </Button>
                      <Button
                        size="sm"
                        variant="ghost"
                        onClick={() => patchMutation.mutate({ id: shot.id, payload: { is_reference: !shot.is_reference } })}
                      >
                        <Award className="w-4 h-4" />
                        {shot.is_reference ? t("extractions.unmarkReference") : t("extractions.markReference")}
                      </Button>
                      <Button
                        size="sm"
                        variant="ghost"
                        style={{ color: "var(--danger)" }}
                        onClick={() => {
                          askDelete(() => deleteMutation.mutate(shot.id));
                        }}
                      >
                        <Trash2 className="w-4 h-4" />
                        {t("app.delete")}
                      </Button>
                    </div>
                  )}
                </div>
              </Card>
              </Fragment>
            );
          })}
          {hasNextPage && (
            <Button
              variant="secondary"
              className="self-center mt-2"
              disabled={isFetchingNextPage}
              onClick={() => void fetchNextPage()}
            >
              {isFr ? "Voir les extractions plus anciennes" : "Show older shots"}
            </Button>
          )}
        </div>
      )}
      {confirmDialog}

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
                    <div className="font-normal text-xs" style={{ color: "var(--text-muted)" }}>
                      {new Date(s.extracted_at).toLocaleDateString(locale)}
                    </div>
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="font-telemetry">
              {[
                { label: "Dose", get: (s: Extraction) => (s.dose_g != null ? `${formatNumber(s.dose_g, locale)} g` : "—") },
                { label: isFr ? "Tasse" : "Out", get: (s: Extraction) => (s.yield_g != null ? `${formatNumber(s.yield_g, locale)} g` : "—") },
                { label: isFr ? "Durée" : "Time", get: (s: Extraction) => (s.duration_s != null ? `${formatNumber(s.duration_s, locale)} s` : "—") },
                { label: "Ratio", get: (s: Extraction) => formatBrewRatio(s.brew_ratio, locale) },
                { label: isFr ? "Débit" : "Flow", get: (s: Extraction) => (s.avg_flow_rate_g_s != null ? `${formatNumber(s.avg_flow_rate_g_s, locale)} g/s` : "—") },
                { label: isFr ? "Mouture" : "Grind", get: (s: Extraction) => s.grind_setting ?? "—" },
                { label: isFr ? "Note" : "Rating", get: (s: Extraction) => (s.tasting?.overall_rating != null ? `${formatNumber(s.tasting.overall_rating, locale)}/10` : "—") },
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
