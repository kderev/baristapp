import React, { Suspense, lazy, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Link, useNavigate, useParams } from "react-router-dom";
import { ArrowLeft, ExternalLink, Heart, PackagePlus, Pencil, Play, Sliders, Trash2 } from "lucide-react";
import { api } from "@/lib/api";
import {
  computeCupCost,
  computePricePerKg,
  formatBrewRatio,
  formatCurrency,
  formatNumber,
  getCoffeePricingSummary,
} from "@/lib/calculations";
import { countLabel } from "@/lib/plural";
import { coffeePalette } from "@/lib/coffeePalette";
import { CoffeeCover } from "@/components/coffee/CoffeeCover";
import { useI18n } from "@/i18n";
import { useToast } from "@/components/ui/ToastProvider";
import type { BagStatus, CoffeeBag, CoffeeStatus } from "@/lib/types";
import { Button, Card, Field, Input, Modal, Select, Skeleton, Textarea, Rating, Stat, useConfirm } from "@/components/ui/Primitives";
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
  const [askDelete, confirmDialog] = useConfirm();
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

  const palette = coffeePalette(coffee.id, coffee.advertised_notes);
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
        <div className="flex items-center gap-2 max-sm:w-full">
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
            className="max-sm:flex-1 max-sm:px-2"
            onClick={() => navigate(`/dial-in?coffee=${coffee.id}`)}
          >
            <Sliders className="max-sm:hidden w-3.5 h-3.5" />
            {t("dialIn.startForCoffee")}
          </Button>
          <Button size="sm" className="max-sm:flex-1 max-sm:px-2" onClick={() => navigate(`/extract?coffee=${coffee.id}`)}>
            <Play className="max-sm:hidden w-3.5 h-3.5" />
            {t("coffees.brewThisCoffee")}
          </Button>
        </div>
      </div>

      {/* Header card */}
      <Card className="p-0 overflow-hidden">
        <div className="relative isolate text-[#FAF5EE]" style={{ backgroundColor: palette.base }}>
          <CoffeeCover
            coffeeId={coffee.id}
            notes={coffee.advertised_notes}
            photoId={coffee.photo_id}
            className="absolute inset-0 -z-10 w-full h-full"
          />
          <div className="cover-scrim absolute inset-0 -z-10" style={{ "--scrim": palette.base } as React.CSSProperties} />
          <div className="min-h-72 sm:min-h-80 p-5 sm:p-8 flex flex-col justify-end gap-3">
            <div>
              <h1 className="font-editorial text-[2.25rem] sm:text-5xl leading-[1.05] font-medium max-w-2xl">{coffee.name}</h1>
              <p className="text-base mt-2 text-[#FAF5EE]/80">
                {[coffee.roaster, coffee.origin_country, coffee.region].filter(Boolean).join(" · ")}
              </p>
            </div>
            {coffee.advertised_notes.length > 0 && (
              <ul className="flex flex-wrap gap-1.5">
                {coffee.advertised_notes.map((note) => (
                  <li key={note} className="rounded-full px-3 py-1 text-sm font-medium bg-white/15">{note}</li>
                ))}
              </ul>
            )}
          </div>
        </div>
        <div>
          <div className="p-5 sm:p-7 flex flex-col gap-5">
            <label className="flex items-center justify-between gap-3 text-sm font-semibold">
              {t("coffees.fields.status")}
              <Select
                value={coffee.status}
                onChange={(e) => updateCoffeeMutation.mutate({ status: e.target.value as CoffeeStatus })}
                className="w-44"
              >
                <option value="active">{t("coffees.statuses.active")}</option>
                <option value="in_stock">{t("coffees.statuses.in_stock")}</option>
                <option value="finished">{t("coffees.statuses.finished")}</option>
                <option value="wishlist">{t("coffees.statuses.wishlist")}</option>
              </Select>
            </label>

            {(coffee.varietal || coffee.process || coffee.altitude || coffee.roast_level) && (
              <dl className="grid grid-cols-2 sm:grid-cols-4 gap-x-6 gap-y-4 pt-5 border-t border-[var(--border-subtle)]">
                {[
                  { label: isFr ? "Variété" : "Varietal", value: coffee.varietal },
                  { label: isFr ? "Traitement" : "Process", value: coffee.process },
                  { label: t("coffees.fields.altitude"), value: coffee.altitude },
                  {
                    label: isFr ? "Torréfaction" : "Roast",
                    value: coffee.roast_level && t(`coffees.roastLevels.${coffee.roast_level}`),
                  },
                ]
                  .filter((row) => row.value)
                  .map((row) => (
                    <div key={row.label}>
                      <dt className="stat-label">{row.label}</dt>
                      <dd className="font-medium">{row.value}</dd>
                    </div>
                  ))}
              </dl>
            )}

            {pricing && (
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-x-6 gap-y-4 pt-5 border-t border-[var(--border-subtle)]">
                <Stat
                  label={isFr ? "Paquet" : "Bag"}
                  value={formatCurrency(pricing.bagPrice, pricing.currency, locale)}
                  hint={pricing.bagWeightG ? `${pricing.bagWeightG} g` : undefined}
                />
                <Stat
                  label={isFr ? "Au kilo" : "Per kg"}
                  value={
                    pricing.pricePerKg != null ? formatCurrency(pricing.pricePerKg, pricing.currency, locale) : "—"
                  }
                />
                <Stat
                  label={isFr ? "La tasse" : "Per cup"}
                  value={
                    avgRealShotCost != null
                      ? formatCurrency(avgRealShotCost, pricing.currency, locale)
                      : pricing.estCupCost18g != null
                        ? `~${formatCurrency(pricing.estCupCost18g, pricing.currency, locale)}`
                        : "—"
                  }
                  hint={
                    avgRealShotCost != null
                      ? isFr
                        ? "coût réel moyen"
                        : "actual average"
                      : isFr
                        ? "estimé pour 18 g"
                        : "estimated for 18 g"
                  }
                />
                <Stat
                  label={isFr ? "Total dépensé" : "Total spent"}
                  value={formatCurrency(pricing.totalSpent, pricing.currency, locale)}
                  hint={countLabel(isFr, pricing.pricedBagCount, ["paquet", "paquets"], ["bag", "bags"])}
                />
              </div>
            )}

            {coffee.comments && (
              <p className="text-sm leading-relaxed" style={{ color: "var(--text-secondary)" }}>
                {coffee.comments}
              </p>
            )}

            <div className="flex flex-wrap items-center justify-between gap-3 pt-4 border-t text-sm" style={{ borderColor: "var(--border-subtle)" }}>
              <div className="flex flex-wrap items-center gap-x-4 gap-y-1 font-telemetry whitespace-nowrap">
                <span>{countLabel(isFr, coffee.extraction_count, ["extraction", "extractions"], ["shot", "shots"])}</span>
                {coffee.avg_rating != null && (
                  <span>
                    {isFr ? "Moy." : "Avg"} {formatNumber(coffee.avg_rating, locale)}/10
                  </span>
                )}
                {coffee.best_rating != null && (
                  <span>
                    {isFr ? "Meilleure" : "Best"} {formatNumber(coffee.best_rating, locale)}/10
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
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="font-telemetry text-lg font-semibold whitespace-nowrap">
                      {bag.remaining_weight_g != null ? (
                        <>
                          {bag.remaining_weight_g} g
                          {bag.initial_weight_g ? (
                            <span className="text-sm font-normal" style={{ color: "var(--text-muted)" }}>
                              {" "}
                              / {bag.initial_weight_g} g
                            </span>
                          ) : null}
                        </>
                      ) : (
                        t(`coffees.bagStatuses.${bag.status}`)
                      )}
                    </div>
                    <div className="flex items-center gap-1.5">
                      <Select
                        aria-label={t("coffees.bagFields.status")}
                        value={bag.status}
                        onChange={(e) =>
                          updateBagMutation.mutate({ bagId: bag.id, payload: { status: e.target.value } })
                        }
                        className="w-36"
                      >
                        <option value="unopened">{t("coffees.bagStatuses.unopened")}</option>
                        <option value="active">{t("coffees.bagStatuses.active")}</option>
                        <option value="finished">{t("coffees.bagStatuses.finished")}</option>
                      </Select>
                      <button
                        type="button"
                        onClick={() => openEditBagModal(bag)}
                        aria-label={t("app.edit")}
                        className="min-h-10 min-w-10 grid place-items-center rounded-lg hover:bg-[var(--bg-subtle)] cursor-pointer"
                        style={{ color: "var(--text-secondary)" }}
                      >
                        <Pencil className="w-3.5 h-3.5" />
                      </button>
                      <button
                        type="button"
                        onClick={() => {
                          askDelete(() => deleteBagMutation.mutate(bag.id));
                        }}
                        aria-label={t("app.delete")}
                        className="min-h-10 min-w-10 grid place-items-center rounded-lg hover:bg-[var(--danger-soft)] cursor-pointer"
                        style={{ color: "var(--danger)" }}
                      >
                        <Trash2 className="w-3.5 h-3.5" />
                      </button>
                    </div>
                  </div>

                  {bag.days_since_roast != null && (
                    <div>
                      <FreshnessBadge days={bag.days_since_roast} />
                    </div>
                  )}

                  {bag.price != null ? (
                    <p className="text-sm font-telemetry">
                      {[
                        formatCurrency(bag.price, bag.currency, locale),
                        bagPerKg != null && `${formatCurrency(bagPerKg, bag.currency, locale)}/kg`,
                        bagEstCup != null &&
                          `~${formatCurrency(bagEstCup, bag.currency, locale)} ${isFr ? "la tasse" : "per cup"}`,
                        bag.estimated_remaining_cost != null &&
                          bag.status !== "finished" &&
                          `${isFr ? "reste" : "left"} ${formatCurrency(bag.estimated_remaining_cost, bag.currency, locale)}`,
                      ]
                        .filter(Boolean)
                        .join(" · ")}
                    </p>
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

                  <p className="text-sm" style={{ color: "var(--text-secondary)" }}>
                    {[
                      countLabel(isFr, bag.extraction_count, ["extraction", "extractions"], ["shot", "shots"]),
                      bag.roast_date &&
                        `${isFr ? "torréfié le" : "roasted"} ${new Date(`${bag.roast_date}T00:00:00`).toLocaleDateString(locale, { day: "numeric", month: "long" })}`,
                      bag.lot_notes,
                    ]
                      .filter(Boolean)
                      .join(" · ")}
                  </p>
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
          <div className="surface-card rounded-2xl divide-y overflow-hidden">
            {extractions.map((shot) => {
              const shotCost = shot.direct_cost ?? shot.estimated_cost;
              return (
                <div key={shot.id} className="px-5 py-4 flex items-center justify-between gap-4">
                  <div className="min-w-0">
                    <p className="font-telemetry font-semibold">
                      {[
                        `${formatNumber(shot.dose_g, locale)} → ${formatNumber(shot.yield_g, locale)} g`,
                        shot.duration_s != null && `${formatNumber(shot.duration_s, locale)} s`,
                        shot.brew_ratio != null && formatBrewRatio(shot.brew_ratio, locale),
                      ]
                        .filter(Boolean)
                        .join(" · ")}
                    </p>
                    <p className="text-sm mt-0.5" style={{ color: "var(--text-secondary)" }}>
                      {[
                        new Date(shot.extracted_at).toLocaleDateString(locale, { day: "numeric", month: "long" }),
                        shot.grind_setting &&
                          `${isFr ? "mouture" : "grind"} ${shot.grind_setting} ${shot.grinder_unit_snapshot ?? ""}`.trim(),
                        shotCost != null && formatCurrency(shotCost, shot.estimated_cost_currency || "EUR", locale),
                      ]
                        .filter(Boolean)
                        .join(" · ")}
                    </p>
                    {shot.notes && <p className="text-sm mt-1">{shot.notes}</p>}
                  </div>
                  <div className="flex items-center gap-4 shrink-0">
                    {shot.tasting?.overall_rating != null && <Rating value={shot.tasting.overall_rating} />}
                    <Button
                      size="sm"
                      variant="secondary"
                      className="max-sm:w-10 max-sm:px-0"
                      onClick={() => navigate(`/extract?from=${shot.id}`)}
                      aria-label={t("extractions.reproduce")}
                    >
                      <Play className="w-3.5 h-3.5 sm:hidden" />
                      <span className="max-sm:hidden">{t("extractions.reproduce")}</span>
                    </Button>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </section>

      {/* Safe deletion notice */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pt-6 border-t">
        <p className="text-sm leading-relaxed" style={{ color: "var(--text-secondary)" }}>
          {t("coffees.deleteWarning")}
        </p>
        <Button
          variant="secondary"
          size="sm"
          style={{ color: "var(--danger)" }}
          onClick={() => {
            askDelete(() => deleteCoffeeMutation.mutate());
          }}
        >
          <Trash2 className="w-4 h-4" />
          {t("app.delete")}
        </Button>
      </div>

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
      {confirmDialog}
    </div>
  );
}
