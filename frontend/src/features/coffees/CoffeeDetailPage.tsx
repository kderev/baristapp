import React, { Suspense, lazy, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Link, useNavigate, useParams } from "react-router-dom";
import { ArrowLeft, ExternalLink, Heart, PackagePlus, Play, Sliders, Star, Trash2 } from "lucide-react";
import { api, getUploadUrl } from "@/lib/api";
import { formatBrewRatio } from "@/lib/calculations";
import { useI18n } from "@/i18n";
import { useToast } from "@/components/ui/ToastProvider";
import type { BagStatus, CoffeeStatus } from "@/lib/types";
import { Badge, Button, Card, Field, Input, Modal, Select, Skeleton, Textarea } from "@/components/ui/Primitives";
import { FreshnessBadge } from "@/components/coffee/FreshnessBadge";

const CoffeeEvolutionChart = lazy(() =>
  import("@/components/coffee/CoffeeEvolutionChart").then((m) => ({
    default: m.CoffeeEvolutionChart,
  }))
);

export function CoffeeDetailPage() {
  const { id = "" } = useParams();
  const { t } = useI18n();
  const { notify } = useToast();
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  const [bagModalOpen, setBagModalOpen] = useState(false);
  const [bagWeight, setBagWeight] = useState("250");
  const [bagPrice, setBagPrice] = useState("");
  const [bagCurrency, setBagCurrency] = useState("EUR");
  const [bagRoastDate, setBagRoastDate] = useState("");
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

  const updateCoffeeMutation = useMutation({
    mutationFn: (payload: Record<string, unknown>) => api.updateCoffee(id, payload),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["coffee", id] });
      void queryClient.invalidateQueries({ queryKey: ["coffees"] });
      void queryClient.invalidateQueries({ queryKey: ["dashboard-today"] });
    },
    onError: (err) => notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error"),
  });

  const deleteCoffeeMutation = useMutation({
    mutationFn: () => api.deleteCoffee(id),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["coffees"] });
      void queryClient.invalidateQueries({ queryKey: ["dashboard-today"] });
      navigate("/coffees");
    },
    onError: (err) => notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error"),
  });

  const addBagMutation = useMutation({
    mutationFn: (payload: Record<string, unknown>) => api.createCoffeeBag(id, payload),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["coffee", id] });
      void queryClient.invalidateQueries({ queryKey: ["coffees"] });
      void queryClient.invalidateQueries({ queryKey: ["dashboard-today"] });
      setBagModalOpen(false);
      setBagPrice("");
      setBagRoastDate("");
      setBagNotes("");
      notify(t("coffees.addBag"));
    },
    onError: (err) => notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error"),
  });

  const updateBagMutation = useMutation({
    mutationFn: ({ bagId, payload }: { bagId: string; payload: Record<string, unknown> }) =>
      api.updateCoffeeBag(bagId, payload),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["coffee", id] });
      void queryClient.invalidateQueries({ queryKey: ["dashboard-today"] });
    },
    onError: (err) => notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error"),
  });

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

  const handleAddBag = (e: React.FormEvent) => {
    e.preventDefault();
    addBagMutation.mutate({
      initial_weight_g: bagWeight ? parseFloat(bagWeight) : null,
      price: bagPrice ? parseFloat(bagPrice) : null,
      currency: bagCurrency || "EUR",
      roast_date: bagRoastDate || null,
      status: bagStatus,
      lot_notes: bagNotes.trim() || null,
    });
  };

  return (
    <div className="flex flex-col gap-6">
      <div className="flex items-center justify-between gap-2">
        <Link
          to="/coffees"
          className="inline-flex items-center gap-1.5 text-sm font-medium hover:underline"
          style={{ color: "var(--text-secondary)" }}
        >
          <ArrowLeft className="w-4 h-4" />
          {t("coffees.title")}
        </Link>
        <div className="flex items-center gap-2">
          <Button
            variant="secondary"
            size="sm"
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
          <div className="p-6 flex-1 flex flex-col gap-4">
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
                {coffee.avg_rating != null && <span>Avg {coffee.avg_rating}/10</span>}
                {coffee.best_rating != null && <span>Best {coffee.best_rating}/10</span>}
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
          <Button size="sm" variant="secondary" onClick={() => setBagModalOpen(true)}>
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
            {coffee.bags.map((bag) => (
              <Card key={bag.id} className="p-4 flex flex-col gap-2.5">
                <div className="flex items-center justify-between gap-2">
                  <Badge tone={bag.status === "active" ? "olive" : "neutral"}>
                    {t(`coffees.bagStatuses.${bag.status}`)}
                  </Badge>
                  <Select
                    aria-label={t("coffees.bagFields.status")}
                    value={bag.status}
                    onChange={(e) =>
                      updateBagMutation.mutate({ bagId: bag.id, payload: { status: e.target.value } })
                    }
                    className="w-36 min-h-8 py-1 text-xs"
                  >
                    <option value="unopened">{t("coffees.bagStatuses.unopened")}</option>
                    <option value="active">{t("coffees.bagStatuses.active")}</option>
                    <option value="finished">{t("coffees.bagStatuses.finished")}</option>
                  </Select>
                </div>

                <div className="font-telemetry text-sm flex flex-wrap gap-x-4 gap-y-1">
                  {bag.remaining_weight_g != null && (
                    <span>
                      <strong>{bag.remaining_weight_g} g</strong>
                      {bag.initial_weight_g ? ` / ${bag.initial_weight_g} g` : ""}
                    </span>
                  )}
                  {bag.days_since_roast != null && (
                    <FreshnessBadge days={bag.days_since_roast} />
                  )}
                  {bag.price != null && (
                    <span style={{ color: "var(--text-secondary)" }}>
                      {bag.price} {bag.currency}
                    </span>
                  )}
                </div>
                <div className="text-xs" style={{ color: "var(--text-muted)" }}>
                  {bag.extraction_count} shots · {bag.roast_date ? `Torréfié ${bag.roast_date}` : ""}
                </div>
              </Card>
            ))}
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
            {extractions.map((shot) => (
              <Card key={shot.id} className="p-4 flex items-center justify-between gap-3">
                <div>
                  <div className="font-telemetry text-sm font-medium flex flex-wrap gap-x-3">
                    <span>{shot.dose_g != null ? `${shot.dose_g}g` : "—"}</span>
                    <span>→ {shot.yield_g != null ? `${shot.yield_g}g` : "—"}</span>
                    <span>{shot.duration_s != null ? `${shot.duration_s}s` : "—"}</span>
                    <span>{formatBrewRatio(shot.brew_ratio)}</span>
                    {shot.grind_setting && (
                      <span style={{ color: "var(--accent-warm)" }}>
                        #{shot.grind_setting} {shot.grinder_unit_snapshot ?? ""}
                      </span>
                    )}
                  </div>
                  <div className="text-xs mt-1" style={{ color: "var(--text-muted)" }}>
                    {new Date(shot.extracted_at).toLocaleString()}
                    {shot.notes ? ` · ${shot.notes}` : ""}
                  </div>
                </div>
                <div className="flex items-center gap-2">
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
            ))}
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

      {/* Add new bag modal */}
      <Modal open={bagModalOpen} onClose={() => setBagModalOpen(false)} title={t("coffees.addBag")}>
        <form onSubmit={handleAddBag} className="flex flex-col gap-4">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
            <Field label={t("coffees.bagFields.initialWeight")}>
              <Input type="number" step="1" min="1" value={bagWeight} onChange={(e) => setBagWeight(e.target.value)} />
            </Field>
            <Field label={t("coffees.bagFields.roastDate")}>
              <Input type="date" value={bagRoastDate} onChange={(e) => setBagRoastDate(e.target.value)} />
            </Field>
            <Field label={t("coffees.bagFields.price")}>
              <Input type="number" step="0.1" min="0" value={bagPrice} onChange={(e) => setBagPrice(e.target.value)} />
            </Field>
            <Field label={t("coffees.bagFields.currency")}>
              <Input value={bagCurrency} onChange={(e) => setBagCurrency(e.target.value.toUpperCase())} maxLength={8} />
            </Field>
            <Field label={t("coffees.bagFields.status")}>
              <Select value={bagStatus} onChange={(e) => setBagStatus(e.target.value as BagStatus)}>
                <option value="active">{t("coffees.bagStatuses.active")}</option>
                <option value="unopened">{t("coffees.bagStatuses.unopened")}</option>
                <option value="finished">{t("coffees.bagStatuses.finished")}</option>
              </Select>
            </Field>
          </div>
          <Field label={t("coffees.bagFields.lotNotes")}>
            <Textarea value={bagNotes} onChange={(e) => setBagNotes(e.target.value)} />
          </Field>
          <div className="flex justify-end gap-2">
            <Button variant="secondary" onClick={() => setBagModalOpen(false)}>
              {t("app.cancel")}
            </Button>
            <Button type="submit" disabled={addBagMutation.isPending}>
              {t("app.save")}
            </Button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
