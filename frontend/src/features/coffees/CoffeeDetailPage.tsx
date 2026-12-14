import React, { Suspense, lazy, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Link, useNavigate, useParams } from "react-router-dom";
import { ArrowLeft, ExternalLink, Heart, PackagePlus, Pencil, Play, Sliders, Star, Trash2 } from "lucide-react";
import { api, getUploadUrl } from "@/lib/api";
import {
  computeCupCost,
  computePricePerKg,
  formatBrewRatio,
  formatCurrency,
  getCoffeePricingSummary,
} from "@/lib/calculations";
import { useI18n } from "@/i18n";
import { useToast } from "@/components/ui/ToastProvider";
import type { BagStatus, CoffeeBag, CoffeeStatus } from "@/lib/types";
import { Badge, Button, Card, Field, Input, Modal, Select, Skeleton, Textarea } from "@/components/ui/Primitives";
import { FreshnessBadge } from "@/components/coffee/FreshnessBadge";

const CoffeeEvolutionChart = lazy(() =>
  import("@/components/coffee/CoffeeEvolutionChart").then((m) => ({
    default: m.CoffeeEvolutionChart,
  }))
);

export function CoffeeDetailPage() {
  const { id = "" } = useParams();
  const { locale, t } = useI18n();
  const isFr = locale !== "en";
  const { notify } = useToast();
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  const [bagModalOpen, setBagModalOpen] = useState(false);
  const [editingBagId, setEditingBagId] = useState<string | null>(null);
  const [bagWeight, setBagWeight] = useState("250");
  const [bagRemainingWeight, setBagRemainingWeight] = useState("");
  const [bagPrice, setBagPrice] = useState("");
  const [bagCurrency, setBagCurrency] = useState("EUR");
  const [bagRoastDate, setBagRoastDate] = useState("");
  const [bagPurchaseDate, setBagPurchaseDate] = useState("");
  const [bagStatus, setBagStatus] = useState<BagStatus>("active");
  const [bagNotes, setBagNotes] = useState("");

  const { data: coffee, isLoading, error } = useQuery({
    queryKey: ["coffee", id],
    queryFn: () => api.getCoffee(id),
    enabled: Boolean(id),
  });

  const { data: extractions = [] } = useQuery({
    queryKey: ["extractions", "coffee", id],
    queryFn: () => api.listExtractions({ coffee_id: id, limit: 50 }),
    enabled: Boolean(id),
  });

  const invalidateCoffeeAndBudget = () => {
    void queryClient.invalidateQueries({ queryKey: ["coffee", id] });
    void queryClient.invalidateQueries({ queryKey: ["coffees"] });
    void queryClient.invalidateQueries({ queryKey: ["extractions", "coffee", id] });
    void queryClient.invalidateQueries({ queryKey: ["dashboard-today"] });
    void queryClient.invalidateQueries({ queryKey: ["budget-dashboard"] });
    void queryClient.invalidateQueries({ queryKey: ["budget-expenses"] });
  };

  const updateCoffeeMutation = useMutation({
    mutationFn: (payload: Record<string, unknown>) => api.updateCoffee(id, payload),
    onSuccess: () => {
      invalidateCoffeeAndBudget();
    },
    onError: (err) => notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error"),
  });

  const deleteCoffeeMutation = useMutation({
    mutationFn: () => api.deleteCoffee(id),
    onSuccess: () => {
      invalidateCoffeeAndBudget();
      navigate("/coffees");
    },
    onError: (err) => notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error"),
  });

  const saveBagMutation = useMutation({
    mutationFn: (payload: Record<string, unknown>) =>
      editingBagId
        ? api.updateCoffeeBag(editingBagId, payload)
        : api.createCoffeeBag(id, payload),
    onSuccess: () => {
      invalidateCoffeeAndBudget();
      setBagModalOpen(false);
      setEditingBagId(null);
      setBagPrice("");
      setBagRemainingWeight("");
      setBagRoastDate("");
      setBagPurchaseDate("");
      setBagNotes("");
      notify(editingBagId ? (isFr ? "Paquet mis à jour." : "Bag updated.") : t("coffees.addBag"));
    },
    onError: (err) => notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error"),
  });

  const updateBagMutation = useMutation({
    mutationFn: ({ bagId, payload }: { bagId: string; payload: Record<string, unknown> }) =>
      api.updateCoffeeBag(bagId, payload),
    onSuccess: () => {
      invalidateCoffeeAndBudget();
    },
    onError: (err) => notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error"),
  });

  const deleteBagMutation = useMutation({
    mutationFn: (bagId: string) => api.deleteCoffeeBag(bagId),
    onSuccess: () => {
      invalidateCoffeeAndBudget();
      notify(isFr ? "Paquet supprimé." : "Bag deleted.");
    },
    onError: (err) => notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error"),
  });

  const openAddBagModal = () => {
    setEditingBagId(null);
    setBagWeight("250");
    setBagRemainingWeight("");
    setBagPrice("");
    setBagCurrency("EUR");
    setBagRoastDate("");
    setBagPurchaseDate("");
    setBagStatus("active");
    setBagNotes("");
    setBagModalOpen(true);
  };

  const openEditBagModal = (bag: CoffeeBag) => {
    setEditingBagId(bag.id);
    setBagWeight(bag.initial_weight_g != null ? String(bag.initial_weight_g) : "");
    setBagRemainingWeight(bag.remaining_weight_g != null ? String(bag.remaining_weight_g) : "");
    setBagPrice(bag.price != null ? String(bag.price) : "");
    setBagCurrency(bag.currency || "EUR");
    setBagRoastDate(bag.roast_date || "");
    setBagPurchaseDate(bag.purchase_date || "");
    setBagStatus(bag.status);
    setBagNotes(bag.lot_notes || "");
    setBagModalOpen(true);
  };

  if (isLoading) {
    return (
      <div className="flex flex-col gap-4">
        <Skeleton className="h-8 w-40" />
        <Skeleton className="h-56 w-full" />
      </div>
    );
  }

  if (error || !coffee) {
    return (
      <Card>
        <p className="text-sm" style={{ color: "var(--danger)" }}>
          {error instanceof Error ? error.message : t("app.errorGeneric")}
        </p>
        <Button variant="secondary" size="sm" className="mt-3" onClick={() => navigate("/coffees")}>
          {t("app.back")}
        </Button>
      </Card>
    );
  }

  const photoUrl = getUploadUrl(coffee.photo_id);
  const pricing = getCoffeePricingSummary(coffee.bags);
  const costedShots = extractions
    .map((s) => s.direct_cost ?? s.estimated_cost)
    .filter((c): c is number => c != null && Number.isFinite(c));
  const avgRealShotCost =
    costedShots.length > 0
      ? Math.round((costedShots.reduce((a, b) => a + b, 0) / costedShots.length) * 100) / 100
      : null;

  const modalParsedPrice = bagPrice !== "" ? parseFloat(bagPrice) : null;
  const modalParsedWeight = bagWeight !== "" ? parseFloat(bagWeight) : null;
  const modalPricePerKg = computePricePerKg(modalParsedPrice, modalParsedWeight);
  const modalEstCup18g = computeCupCost(18, modalParsedPrice, modalParsedWeight);

  const handleSaveBag = (e: React.FormEvent) => {
    e.preventDefault();
    const payload: Record<string, unknown> = {
      initial_weight_g: bagWeight ? parseFloat(bagWeight) : null,
      price: bagPrice !== "" ? parseFloat(bagPrice) : null,
      currency: bagCurrency || "EUR",
      roast_date: bagRoastDate || null,
      purchase_date: bagPurchaseDate || null,
      status: bagStatus,
      lot_notes: bagNotes.trim() || null,
    };
    if (editingBagId && bagRemainingWeight !== "") {
      payload.remaining_weight_g = parseFloat(bagRemainingWeight);
    }
    saveBagMutation.mutate(payload);
  };

  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-wrap items-center justify-between gap-2.5">
        <Link
          to="/coffees"
          className="inline-flex items-center gap-1.5 text-sm font-medium hover:underline"
          style={{ color: "var(--text-secondary)" }}
        >
          <ArrowLeft className="w-4 h-4" />
          {t("coffees.title")}
        </Link>
        <div className="flex flex-wrap items-center gap-2">
          <Button
            variant="secondary"
            size="sm"
            aria-label={t("app.favorite")}
            onClick={() => updateCoffeeMutation.mutate({ is_favorite: !coffee.is_favorite })}
          >
            <Heart className={`w-4 h-4 ${coffee.is_favorite ? "fill-current" : ""}`} />
          </Button>
          <Button
            variant="secondary"
            size="sm"
            onClick={() => navigate(`/dial-in?coffee=${coffee.id}`)}
          >
            <Sliders className="w-3.5 h-3.5" />
            {t("dialIn.startForCoffee")}
          </Button>
          <Button size="sm" onClick={() => navigate(`/extract?coffee=${coffee.id}`)}>
            <Play className="w-3.5 h-3.5" />
            {t("coffees.brewThisCoffee")}
          </Button>
        </div>
      </div>

      {/* Header card */}
      <Card className="p-0 overflow-hidden">
        <div className="flex flex-col md:flex-row">
          {photoUrl && (
            <img src={photoUrl} alt={coffee.name} className="md:w-56 h-52 md:h-auto object-cover shrink-0" />
          )}
          <div className="p-5 sm:p-6 flex-1 flex flex-col gap-4">
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div>
                <h1 className="font-editorial text-3xl font-semibold">{coffee.name}</h1>
                <p className="text-sm mt-1" style={{ color: "var(--text-secondary)" }}>
                  {[coffee.roaster, coffee.origin_country, coffee.region].filter(Boolean).join(" · ")}
                </p>
              </div>
              <Select
                aria-label={t("coffees.fields.status")}
                value={coffee.status}
                onChange={(e) => updateCoffeeMutation.mutate({ status: e.target.value as CoffeeStatus })}
                className="w-40"
              >
                <option value="active">{t("coffees.statuses.active")}</option>
                <option value="in_stock">{t("coffees.statuses.in_stock")}</option>
                <option value="finished">{t("coffees.statuses.finished")}</option>
                <option value="wishlist">{t("coffees.statuses.wishlist")}</option>
              </Select>
            </div>

            {/* Dedicated Coffee Pricing Summary Strip */}
            {pricing && (
              <div
                className="rounded-2xl p-3.5 border grid grid-cols-2 sm:grid-cols-4 gap-3"
                style={{ backgroundColor: "var(--bg-canvas)", borderColor: "var(--border-subtle)" }}
              >
                <div>
                  <div className="text-[10px] uppercase tracking-wider font-semibold" style={{ color: "var(--text-muted)" }}>
                    {isFr ? "Prix du paquet" : "Bag price"}
                  </div>
                  <div className="font-telemetry text-base font-semibold mt-0.5">
                    {formatCurrency(pricing.bagPrice, pricing.currency, locale)}
                  </div>
                  {pricing.bagWeightG && (
                    <div className="text-[11px] font-telemetry" style={{ color: "var(--text-muted)" }}>
                      {pricing.bagWeightG} g
                    </div>
                  )}
                </div>
                <div>
                  <div className="text-[10px] uppercase tracking-wider font-semibold" style={{ color: "var(--text-muted)" }}>
                    {isFr ? "Prix au kilo" : "Price / kg"}
                  </div>
                  <div className="font-telemetry text-base font-semibold mt-0.5" style={{ color: "var(--accent-warm)" }}>
                    {pricing.pricePerKg != null
                      ? `${formatCurrency(pricing.pricePerKg, pricing.currency, locale)}/kg`
                      : "—"}
                  </div>
                </div>
                <div>
                  <div className="text-[10px] uppercase tracking-wider font-semibold" style={{ color: "var(--text-muted)" }}>
                    {avgRealShotCost != null
                      ? isFr
                        ? "Coût réel / tasse"
                        : "Real cost / cup"
                      : isFr
                        ? "Coût est. (18 g)"
                        : "Est. cup (18 g)"}
                  </div>
                  <div className="font-telemetry text-base font-semibold mt-0.5" style={{ color: "var(--accent-sage)" }}>
                    {avgRealShotCost != null
                      ? formatCurrency(avgRealShotCost, pricing.currency, locale)
                      : pricing.estCupCost18g != null
                        ? `~${formatCurrency(pricing.estCupCost18g, pricing.currency, locale)}`
                        : "—"}
                  </div>
                </div>
                <div>
                  <div className="text-[10px] uppercase tracking-wider font-semibold" style={{ color: "var(--text-muted)" }}>
                    {isFr ? "Total dépensé" : "Total spent"}
                  </div>
                  <div className="font-telemetry text-base font-semibold mt-0.5">
                    {formatCurrency(pricing.totalSpent, pricing.currency, locale)}
                  </div>
                  <div className="text-[11px] font-telemetry" style={{ color: "var(--text-muted)" }}>
                    {pricing.pricedBagCount} {isFr ? "lot(s)" : "bag(s)"}
                  </div>
                </div>
              </div>
            )}

            <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5 text-xs">
              {coffee.varietal && (
                <div className="rounded-xl p-2.5" style={{ backgroundColor: "var(--bg-subtle)" }}>
                  <div style={{ color: "var(--text-muted)" }}>{t("coffees.fields.varietal")}</div>
                  <div className="font-medium mt-0.5">{coffee.varietal}</div>
                </div>
              )}
              {coffee.process && (
                <div className="rounded-xl p-2.5" style={{ backgroundColor: "var(--bg-subtle)" }}>
                  <div style={{ color: "var(--text-muted)" }}>{t("coffees.fields.process")}</div>
                  <div className="font-medium mt-0.5">{coffee.process}</div>
                </div>
              )}
              {coffee.altitude && (
                <div className="rounded-xl p-2.5" style={{ backgroundColor: "var(--bg-subtle)" }}>
                  <div style={{ color: "var(--text-muted)" }}>{t("coffees.fields.altitude")}</div>
                  <div className="font-medium mt-0.5">{coffee.altitude}</div>
                </div>
              )}
              {coffee.roast_level && (
                <div className="rounded-xl p-2.5" style={{ backgroundColor: "var(--bg-subtle)" }}>
                  <div style={{ color: "var(--text-muted)" }}>{t("coffees.fields.roastLevel")}</div>
                  <div className="font-medium mt-0.5">{t(`coffees.roastLevels.${coffee.roast_level}`)}</div>
                </div>
              )}
            </div>

            {coffee.advertised_notes.length > 0 && (
              <div className="flex flex-wrap gap-1.5">
                {coffee.advertised_notes.map((n) => (
                  <Badge key={n} tone="warm">
                    {n}
                  </Badge>
                ))}
              </div>
            )}

            {coffee.comments && (
              <p className="text-sm leading-relaxed" style={{ color: "var(--text-secondary)" }}>
                {coffee.comments}
              </p>
            )}

            <div className="flex flex-wrap items-center justify-between gap-3 pt-3 border-t text-xs" style={{ borderColor: "var(--border-subtle)" }}>
              <div className="flex items-center gap-4 font-telemetry">
                <span>{coffee.extraction_count} shots</span>
                {coffee.avg_rating != null && (
                  <span>
                    {isFr ? "Moy." : "Avg"} {coffee.avg_rating}/10
                  </span>
                )}
                {coffee.best_rating != null && (
                  <span>
                    {isFr ? "Meilleure" : "Best"} {coffee.best_rating}/10
                  </span>
                )}
              </div>
              {coffee.roaster_url && (
                <a
                  href={coffee.roaster_url}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-1 font-medium hover:underline"
                  style={{ color: "var(--accent-primary)" }}
                >
                  {t("coffees.fields.roasterUrl")}
                  <ExternalLink className="w-3.5 h-3.5" />
                </a>
              )}
            </div>
          </div>
        </div>
      </Card>

      {/* Bags / Lots section (repurchase without losing history) */}
      <section className="flex flex-col gap-3">
        <div className="flex items-center justify-between gap-2">
          <h2 className="font-editorial text-xl font-semibold">{t("coffees.bagsTitle")}</h2>
          <Button size="sm" variant="secondary" onClick={openAddBagModal}>
            <PackagePlus className="w-4 h-4" />
            {t("coffees.addBag")}
          </Button>
        </div>

        {coffee.bags.length === 0 ? (
          <Card className="text-sm" style={{ color: "var(--text-secondary)" }}>
            —
          </Card>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            {coffee.bags.map((bag) => {
              const bagPerKg = computePricePerKg(bag.price, bag.initial_weight_g);
              const bagEstCup = computeCupCost(18, bag.price, bag.initial_weight_g);
              return (
                <Card key={bag.id} className="p-4 flex flex-col gap-3">
                  <div className="flex items-center justify-between gap-2">
                    <Badge tone={bag.status === "active" ? "olive" : "neutral"}>
                      {t(`coffees.bagStatuses.${bag.status}`)}
                    </Badge>
                    <div className="flex items-center gap-1.5">
                      <Select
                        aria-label={t("coffees.bagFields.status")}
                        value={bag.status}
                        onChange={(e) =>
                          updateBagMutation.mutate({ bagId: bag.id, payload: { status: e.target.value } })
                        }
                        className="w-32 min-h-8 py-1 text-xs"
                      >
                        <option value="unopened">{t("coffees.bagStatuses.unopened")}</option>
                        <option value="active">{t("coffees.bagStatuses.active")}</option>
                        <option value="finished">{t("coffees.bagStatuses.finished")}</option>
                      </Select>
                      <button
                        type="button"
                        onClick={() => openEditBagModal(bag)}
                        aria-label={t("app.edit")}
                        className="min-h-8 min-w-8 grid place-items-center rounded-lg hover:bg-[var(--bg-subtle)] cursor-pointer"
                        style={{ color: "var(--text-secondary)" }}
                      >
                        <Pencil className="w-3.5 h-3.5" />
                      </button>
                      <button
                        type="button"
                        onClick={() => {
                          if (window.confirm(t("app.confirmDelete"))) {
                            deleteBagMutation.mutate(bag.id);
                          }
                        }}
                        aria-label={t("app.delete")}
                        className="min-h-8 min-w-8 grid place-items-center rounded-lg hover:bg-[var(--danger-soft)] cursor-pointer"
                        style={{ color: "var(--danger)" }}
                      >
                        <Trash2 className="w-3.5 h-3.5" />
                      </button>
                    </div>
                  </div>

                  <div className="font-telemetry text-sm flex flex-wrap items-center gap-x-3 gap-y-1">
                    {bag.remaining_weight_g != null && (
                      <span>
                        <strong>{bag.remaining_weight_g} g</strong>
                        {bag.initial_weight_g ? ` / ${bag.initial_weight_g} g` : ""}
                      </span>
                    )}
                    {bag.days_since_roast != null && (
                      <FreshnessBadge days={bag.days_since_roast} />
                    )}
                  </div>

                  {bag.price != null ? (
                    <div
                      className="rounded-xl px-3 py-2 flex flex-wrap items-center justify-between gap-2 text-xs font-telemetry"
                      style={{ backgroundColor: "var(--bg-subtle)" }}
                    >
                      <div className="flex flex-wrap items-center gap-x-2.5 gap-y-0.5">
                        <span className="font-semibold text-sm" style={{ color: "var(--text-primary)" }}>
                          {formatCurrency(bag.price, bag.currency, locale)}
                        </span>
                        {bagPerKg != null && (
                          <span style={{ color: "var(--accent-warm)" }}>
                            {formatCurrency(bagPerKg, bag.currency, locale)}/kg
                          </span>
                        )}
                        {bagEstCup != null && (
                          <span style={{ color: "var(--accent-sage)" }}>
                            ~{formatCurrency(bagEstCup, bag.currency, locale)}/{isFr ? "tasse" : "cup"}
                          </span>
                        )}
                      </div>
                      {bag.estimated_remaining_cost != null && bag.status !== "finished" && (
                        <span style={{ color: "var(--text-muted)" }}>
                          {isFr ? "Reste" : "Left"} {formatCurrency(bag.estimated_remaining_cost, bag.currency, locale)}
                        </span>
                      )}
                    </div>
                  ) : (
                    <button
                      type="button"
                      onClick={() => openEditBagModal(bag)}
                      className="text-left text-xs underline underline-offset-4 cursor-pointer"
                      style={{ color: "var(--accent-warm)" }}
                    >
                      + {isFr ? "Ajouter le prix du paquet" : "Add bag price"}
                    </button>
                  )}

                  <div className="text-xs flex flex-wrap gap-x-2" style={{ color: "var(--text-muted)" }}>
                    <span>{bag.extraction_count} shots</span>
                    {bag.roast_date && (
                      <span>
                        · {isFr ? "Torréfié" : "Roasted"} {bag.roast_date}
                      </span>
                    )}
                    {bag.lot_notes && <span>· {bag.lot_notes}</span>}
                  </div>
                </Card>
              );
            })}
          </div>
        )}
      </section>

      {/* Visual dial-in evolution chart for this coffee */}
      {extractions.length >= 2 && (
        <Suspense fallback={null}>
          <CoffeeEvolutionChart extractions={extractions} />
        </Suspense>
      )}

      {/* Extractions associated with this coffee */}
      <section className="flex flex-col gap-3">
        <h2 className="font-editorial text-xl font-semibold">{t("coffees.extractionsForCoffee")}</h2>
        {extractions.length === 0 ? (
          <Card className="text-sm" style={{ color: "var(--text-secondary)" }}>
            {t("extractions.emptyHistory")}
          </Card>
        ) : (
          <div className="flex flex-col gap-2.5">
            {extractions.map((shot) => {
              const shotCost = shot.direct_cost ?? shot.estimated_cost;
              return (
                <Card key={shot.id} className="p-4 flex flex-wrap items-center justify-between gap-3">
                  <div className="min-w-0">
                    <div className="font-telemetry text-sm font-medium flex flex-wrap gap-x-3 gap-y-0.5">
                      <span>{shot.dose_g != null ? `${shot.dose_g}g` : "—"}</span>
                      <span>→ {shot.yield_g != null ? `${shot.yield_g}g` : "—"}</span>
                      <span>{shot.duration_s != null ? `${shot.duration_s}s` : "—"}</span>
                      <span>{formatBrewRatio(shot.brew_ratio)}</span>
                      {shot.grind_setting && (
                        <span style={{ color: "var(--accent-warm)" }}>
                          #{shot.grind_setting} {shot.grinder_unit_snapshot ?? ""}
                        </span>
                      )}
                      {shotCost != null && (
                        <span style={{ color: "var(--accent-sage)" }}>
                          {formatCurrency(shotCost, shot.estimated_cost_currency || "EUR", locale)}
                        </span>
                      )}
                    </div>
                    <div className="text-xs mt-1" style={{ color: "var(--text-muted)" }}>
                      {new Date(shot.extracted_at).toLocaleString(locale, { dateStyle: "short", timeStyle: "short" })}
                      {shot.notes ? ` · ${shot.notes}` : ""}
                    </div>
                  </div>
                  <div className="flex items-center gap-2 shrink-0">
                    {shot.tasting?.overall_rating != null && (
                      <Badge tone="warm">
                        <Star className="w-3 h-3 fill-current" />
                        <span className="font-telemetry">{shot.tasting.overall_rating.toFixed(1)}</span>
                      </Badge>
                    )}
                    <Button size="sm" variant="secondary" onClick={() => navigate(`/extract?from=${shot.id}`)}>
                      {t("extractions.reproduce")}
                    </Button>
                  </div>
                </Card>
              );
            })}
          </div>
        )}
      </section>

      {/* Safe deletion notice */}
      <Card className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <p className="text-xs leading-relaxed" style={{ color: "var(--text-secondary)" }}>
          {t("coffees.deleteWarning")}
        </p>
        <Button
          variant="danger"
          size="sm"
          onClick={() => {
            if (window.confirm(t("app.confirmDelete"))) {
              deleteCoffeeMutation.mutate();
            }
          }}
        >
          <Trash2 className="w-4 h-4" />
          {t("app.delete")}
        </Button>
      </Card>

      {/* Add / Edit bag modal */}
      <Modal
        open={bagModalOpen}
        onClose={() => setBagModalOpen(false)}
        title={
          editingBagId
            ? isFr
              ? "Modifier le paquet"
              : "Edit bag"
            : t("coffees.addBag")
        }
      >
        <form onSubmit={handleSaveBag} className="flex flex-col gap-4">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
            <Field label={t("coffees.bagFields.initialWeight")}>
              <Input
                type="number"
                step="1"
                min="1"
                inputMode="numeric"
                value={bagWeight}
                onChange={(e) => setBagWeight(e.target.value)}
              />
            </Field>
            {editingBagId && (
              <Field label={t("coffees.bagFields.remainingWeight")}>
                <Input
                  type="number"
                  step="0.5"
                  min="0"
                  inputMode="decimal"
                  value={bagRemainingWeight}
                  onChange={(e) => setBagRemainingWeight(e.target.value)}
                />
              </Field>
            )}
            <Field label={t("coffees.bagFields.price")}>
              <Input
                type="number"
                step="0.01"
                min="0"
                inputMode="decimal"
                placeholder="15.50"
                value={bagPrice}
                onChange={(e) => setBagPrice(e.target.value)}
              />
            </Field>
            <Field label={t("coffees.bagFields.currency")}>
              <Select value={bagCurrency} onChange={(e) => setBagCurrency(e.target.value)}>
                <option value="EUR">EUR (€)</option>
                <option value="USD">USD ($)</option>
                <option value="GBP">GBP (£)</option>
                <option value="CHF">CHF</option>
                <option value="CAD">CAD ($)</option>
              </Select>
            </Field>
            <Field label={t("coffees.bagFields.roastDate")}>
              <Input type="date" value={bagRoastDate} onChange={(e) => setBagRoastDate(e.target.value)} />
            </Field>
            <Field label={t("coffees.bagFields.purchaseDate")} hint={t("app.optional")}>
              <Input type="date" value={bagPurchaseDate} onChange={(e) => setBagPurchaseDate(e.target.value)} />
            </Field>
            <Field label={t("coffees.bagFields.status")}>
              <Select value={bagStatus} onChange={(e) => setBagStatus(e.target.value as BagStatus)}>
                <option value="active">{t("coffees.bagStatuses.active")}</option>
                <option value="unopened">{t("coffees.bagStatuses.unopened")}</option>
                <option value="finished">{t("coffees.bagStatuses.finished")}</option>
              </Select>
            </Field>
          </div>

          {modalPricePerKg != null && (
            <div
              className="rounded-xl px-3.5 py-2.5 text-xs font-telemetry flex flex-wrap items-center justify-between gap-2"
              style={{ backgroundColor: "var(--accent-warm-soft)", color: "var(--accent-warm)" }}
            >
              <span>
                {isFr ? "Équivalent" : "Equivalent"} :{" "}
                <strong>{formatCurrency(modalPricePerKg, bagCurrency, locale)}/kg</strong>
              </span>
              {modalEstCup18g != null && (
                <span>
                  ~<strong>{formatCurrency(modalEstCup18g, bagCurrency, locale)}</strong> / 18 g
                </span>
              )}
            </div>
          )}

          <Field label={t("coffees.bagFields.lotNotes")}>
            <Textarea value={bagNotes} onChange={(e) => setBagNotes(e.target.value)} />
          </Field>
          <div className="flex justify-end gap-2">
            <Button variant="secondary" onClick={() => setBagModalOpen(false)}>
              {t("app.cancel")}
            </Button>
            <Button type="submit" disabled={saveBagMutation.isPending}>
              {t("app.save")}
            </Button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
