import React, { useRef, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useNavigate } from "react-router-dom";
import { Coffee as CoffeeIcon, Heart, LayoutGrid, List, Plus, ScanLine, Search, Star } from "lucide-react";
import { api, getUploadUrl } from "@/lib/api";
import {
  computeCupCost,
  computePricePerKg,
  formatCurrency,
  getCoffeePricingSummary,
} from "@/lib/calculations";
import { useI18n } from "@/i18n";
import { useToast } from "@/components/ui/ToastProvider";
import type { Coffee, CoffeeStatus, RoastLevel } from "@/lib/types";
import {
  Badge,
  Button,
  Card,
  EmptyState,
  Field,
  Input,
  Modal,
  Select,
  Skeleton,
  Textarea,
} from "@/components/ui/Primitives";
import { ImageUpload } from "@/components/ui/ImageUpload";

export function CoffeesPage() {
  const { locale, t } = useI18n();
  const isFr = locale !== "en";
  const { notify } = useToast();
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState<string>("");
  const [favoriteOnly, setFavoriteOnly] = useState(false);
  const [sort, setSort] = useState("updated_desc");
  const [view, setView] = useState<"grid" | "list">("grid");
  const [modalOpen, setModalOpen] = useState(false);
  const scanInputRef = useRef<HTMLInputElement>(null);
  const [scanConsent, setScanConsent] = useState(false);
  const [scanning, setScanning] = useState(false);
  const [uncertainFields, setUncertainFields] = useState<string[]>([]);

  // Add Coffee form state
  const [name, setName] = useState("");
  const [roaster, setRoaster] = useState("");
  const [roasterCountry, setRoasterCountry] = useState("");
  const [originCountry, setOriginCountry] = useState("");
  const [region, setRegion] = useState("");
  const [farm, setFarm] = useState("");
  const [varietal, setVarietal] = useState("");
  const [altitude, setAltitude] = useState("");
  const [process, setProcess] = useState("");
  const [roastLevel, setRoastLevel] = useState<RoastLevel | "">("");
  const [status, setStatus] = useState<CoffeeStatus>("active");
  const [advertisedNotes, setAdvertisedNotes] = useState("");
  const [roasterUrl, setRoasterUrl] = useState("");
  const [comments, setComments] = useState("");
  const [photoId, setPhotoId] = useState<string | null>(null);

  // Optional initial bag
  const [bagWeight, setBagWeight] = useState("250");
  const [bagPrice, setBagPrice] = useState("");
  const [bagCurrency, setBagCurrency] = useState("EUR");
  const [bagRoastDate, setBagRoastDate] = useState("");

  const handleBagScanFile = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setScanning(true);
    setUncertainFields([]);
    try {
      const res = await api.scanCoffeeBag(file, scanConsent);
      if (res.photo_id) setPhotoId(res.photo_id);
      if (res.name) setName(res.name);
      if (res.roaster) setRoaster(res.roaster);
      if (res.origin_country) setOriginCountry(res.origin_country);
      if (res.region) setRegion(res.region);
      if (res.varietal) setVarietal(res.varietal);
      if (res.process) setProcess(res.process);
      if (res.altitude) setAltitude(res.altitude);
      if (res.roast_level) setRoastLevel(res.roast_level);
      if (res.advertised_notes.length > 0) setAdvertisedNotes(res.advertised_notes.join(", "));
      if (res.roast_date) setBagRoastDate(res.roast_date);
      if (res.initial_weight_g) setBagWeight(String(res.initial_weight_g));
      setUncertainFields(res.uncertain_fields);
      notify(res.notes || `${t("bagScan.button")} (${res.used_provider})`);
    } catch (err) {
      notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error");
    } finally {
      setScanning(false);
      if (scanInputRef.current) scanInputRef.current.value = "";
    }
  };

  const { data: coffees = [], isLoading } = useQuery({
    queryKey: ["coffees", search, statusFilter, favoriteOnly, sort],
    queryFn: () =>
      api.listCoffees({
        search: search || undefined,
        status: statusFilter || undefined,
        favorite_only: favoriteOnly || undefined,
        sort,
      }),
  });

  const createMutation = useMutation({
    mutationFn: (payload: Record<string, unknown>) => api.createCoffee(payload),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["coffees"] });
      void queryClient.invalidateQueries({ queryKey: ["dashboard-today"] });
      void queryClient.invalidateQueries({ queryKey: ["budget-dashboard"] });
      void queryClient.invalidateQueries({ queryKey: ["budget-expenses"] });
      void queryClient.invalidateQueries({ queryKey: ["passport-overview"] });
      setModalOpen(false);
      resetForm();
      notify(isFr ? "Café ajouté" : "Coffee added");
    },
    onError: (err) => notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error"),
  });

  const toggleFavoriteMutation = useMutation({
    mutationFn: (coffee: Coffee) => api.updateCoffee(coffee.id, { is_favorite: !coffee.is_favorite }),
    onSuccess: () => void queryClient.invalidateQueries({ queryKey: ["coffees"] }),
  });

  const resetForm = () => {
    setName("");
    setRoaster("");
    setRoasterCountry("");
    setOriginCountry("");
    setRegion("");
    setFarm("");
    setVarietal("");
    setAltitude("");
    setProcess("");
    setRoastLevel("");
    setStatus("active");
    setAdvertisedNotes("");
    setRoasterUrl("");
    setComments("");
    setPhotoId(null);
    setBagWeight("250");
    setBagPrice("");
    setBagCurrency("EUR");
    setBagRoastDate("");
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const notes = advertisedNotes
      .split(",")
      .map((s) => s.trim())
      .filter(Boolean);

    const hasBagInfo = Boolean(bagWeight || bagPrice || bagRoastDate);
    createMutation.mutate({
      name: name.trim(),
      roaster: roaster.trim() || null,
      roaster_country: roasterCountry.trim() || null,
      origin_country: originCountry.trim() || null,
      region: region.trim() || null,
      farm_or_producer: farm.trim() || null,
      varietal: varietal.trim() || null,
      altitude: altitude.trim() || null,
      process: process.trim() || null,
      roast_level: roastLevel || null,
      status,
      advertised_notes: notes,
      roaster_url: roasterUrl.trim() || null,
      comments: comments.trim() || null,
      photo_id: photoId,
      initial_bag: hasBagInfo
        ? {
            initial_weight_g: bagWeight ? parseFloat(bagWeight) : null,
            price: bagPrice ? parseFloat(bagPrice) : null,
            currency: bagCurrency || "EUR",
            roast_date: bagRoastDate || null,
            status: status === "active" ? "active" : "unopened",
          }
        : null,
    });
  };

  const statusTone = (st: string) =>
    st === "active" ? "olive" : st === "in_stock" ? "warm" : "neutral";

  return (
    <div className="flex flex-col gap-5">
      <header className="flex flex-col sm:flex-row sm:items-end justify-between gap-3">
        <div>
          <h1 className="font-editorial text-3xl font-semibold">{t("coffees.title")}</h1>
          <p className="text-sm mt-1" style={{ color: "var(--text-secondary)" }}>
            {t("coffees.subtitle")}
          </p>
        </div>
        <Button onClick={() => setModalOpen(true)}>
          <Plus className="w-4 h-4" />
          {t("coffees.addCoffee")}
        </Button>
      </header>

      {/* Search, filter & view controls */}
      <div className="flex flex-col gap-3">
        <div className="flex flex-col sm:flex-row gap-2.5">
          <div className="relative flex-1">
            <Search
              className="w-4 h-4 absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none"
              style={{ color: "var(--text-muted)" }}
            />
            <Input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder={t("app.search")}
              className="pl-10"
            />
          </div>
          <div className="flex items-center gap-2">
            <Select value={sort} onChange={(e) => setSort(e.target.value)} className="w-44">
              <option value="updated_desc">{t("coffees.sortUpdated")}</option>
              <option value="name_asc">{t("coffees.sortName")}</option>
              <option value="rating_desc">{t("coffees.sortRating")}</option>
              <option value="created_desc">{t("coffees.sortCreated")}</option>
            </Select>
            <div
              className="inline-flex rounded-xl p-1 border"
              style={{ backgroundColor: "var(--bg-surface)", borderColor: "var(--border-subtle)" }}
            >
              <button
                type="button"
                aria-label={t("coffees.gridView")}
                onClick={() => setView("grid")}
                className="min-h-9 min-w-9 grid place-items-center rounded-lg cursor-pointer"
                style={view === "grid" ? { backgroundColor: "var(--bg-subtle)", color: "var(--text-primary)" } : { color: "var(--text-muted)" }}
              >
                <LayoutGrid className="w-4 h-4" />
              </button>
              <button
                type="button"
                aria-label={t("coffees.listView")}
                onClick={() => setView("list")}
                className="min-h-9 min-w-9 grid place-items-center rounded-lg cursor-pointer"
                style={view === "list" ? { backgroundColor: "var(--bg-subtle)", color: "var(--text-primary)" } : { color: "var(--text-muted)" }}
              >
                <List className="w-4 h-4" />
              </button>
            </div>
          </div>
        </div>

        {/* Status pills */}
        <div className="flex flex-wrap items-center gap-2">
          {(["", "active", "in_stock", "finished", "wishlist"] as const).map((st) => {
            const active = statusFilter === st;
            return (
              <button
                key={st || "all"}
                type="button"
                onClick={() => setStatusFilter(st)}
                className="px-3.5 py-1.5 rounded-full text-xs font-medium border cursor-pointer"
                style={{
                  backgroundColor: active ? "var(--accent-primary)" : "var(--bg-surface)",
                  color: active ? "var(--accent-primary-fg)" : "var(--text-secondary)",
                  borderColor: active ? "var(--accent-primary)" : "var(--border-subtle)",
                }}
              >
                {st ? t(`coffees.statuses.${st}`) : t("app.all")}
              </button>
            );
          })}
          <button
            type="button"
            onClick={() => setFavoriteOnly((v) => !v)}
            className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-full text-xs font-medium border cursor-pointer"
            style={{
              backgroundColor: favoriteOnly ? "var(--accent-warm)" : "var(--bg-surface)",
              color: favoriteOnly ? "#FFFFFF" : "var(--text-secondary)",
              borderColor: favoriteOnly ? "var(--accent-warm)" : "var(--border-subtle)",
            }}
          >
            <Heart className={`w-3.5 h-3.5 ${favoriteOnly ? "fill-current" : ""}`} />
            {t("coffees.favoritesOnly")}
          </button>
        </div>
      </div>

      {/* Results */}
      {isLoading ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <Skeleton className="h-44" />
          <Skeleton className="h-44" />
        </div>
      ) : coffees.length === 0 ? (
        <EmptyState
          icon={<CoffeeIcon className="w-6 h-6" />}
          title={t("coffees.empty")}
          description={t("coffees.emptyHint")}
          action={
            <Button onClick={() => setModalOpen(true)}>
              <Plus className="w-4 h-4" />
              {t("coffees.addCoffee")}
            </Button>
          }
        />
      ) : (
        <div className={view === "grid" ? "grid grid-cols-1 sm:grid-cols-2 gap-4" : "flex flex-col gap-3"}>
          {coffees.map((coffee) => {
            const photoUrl = getUploadUrl(coffee.photo_id);
            const pricing = getCoffeePricingSummary(coffee.bags);
            const roastColorMap: Record<string, string> = {
              light: "#D5A158",
              light_medium: "#C47D3E",
              medium: "#98542C",
              medium_dark: "#63361F",
              dark: "#301B12",
            };
            const roastStripe = roastColorMap[coffee.roast_level ?? ""] ?? "#B5612C";
            return (
              <Card
                key={coffee.id}
                onClick={() => navigate(`/coffees/${coffee.id}`)}
                className={
                  view === "list"
                    ? "p-4 flex items-center gap-4 relative overflow-hidden"
                    : "p-0 overflow-hidden flex flex-col relative"
                }
              >
                {/* Artisanal roast-level signature bar */}
                {view === "grid" && (
                  <div className="h-1 w-full shrink-0" style={{ backgroundColor: roastStripe }} />
                )}

                {photoUrl && (
                  <img
                    src={photoUrl}
                    alt={coffee.name}
                    className={
                      view === "list"
                        ? "w-16 h-16 rounded-xl object-cover shrink-0"
                        : "w-full h-40 object-cover"
                    }
                  />
                )}
                <div className={view === "list" ? "flex-1 min-w-0" : "p-5 flex-1 flex flex-col gap-3.5"}>
                  <div className="flex items-start justify-between gap-2">
                    <div className="min-w-0">
                      <div className="flex flex-wrap items-center gap-1.5 mb-2">
                        <Badge tone={statusTone(coffee.status)}>
                          {t(`coffees.statuses.${coffee.status}`)}
                        </Badge>
                        {coffee.roast_level && (
                          <span
                            className="inline-flex items-center gap-1.5 text-[11px] font-medium px-2 py-0.5 rounded-full"
                            style={{ backgroundColor: "var(--bg-subtle)", color: "var(--text-secondary)" }}
                          >
                            <span className="w-2 h-2 rounded-full" style={{ backgroundColor: roastStripe }} />
                            {t(`coffees.roastLevels.${coffee.roast_level}`)}
                          </span>
                        )}
                      </div>
                      <h2 className="font-editorial text-xl font-medium leading-snug tracking-[-0.02em]">
                        {coffee.name}
                      </h2>
                      {(coffee.roaster || coffee.origin_country) && (
                        <p className="text-xs mt-1 truncate" style={{ color: "var(--text-secondary)" }}>
                          {[coffee.roaster, coffee.origin_country, coffee.process].filter(Boolean).join(" · ")}
                        </p>
                      )}
                    </div>
                    <button
                      type="button"
                      aria-label={t("app.favorite")}
                      onClick={(e) => {
                        e.stopPropagation();
                        toggleFavoriteMutation.mutate(coffee);
                      }}
                      className="min-h-9 min-w-9 grid place-items-center rounded-full hover:bg-[var(--bg-subtle)] cursor-pointer shrink-0"
                      style={{ color: coffee.is_favorite ? "var(--accent-warm)" : "var(--text-muted)" }}
                    >
                      <Heart className={`w-4 h-4 ${coffee.is_favorite ? "fill-current" : ""}`} />
                    </button>
                  </div>

                  {coffee.advertised_notes.length > 0 && (
                    <div className="flex flex-wrap gap-1.5">
                      {coffee.advertised_notes.slice(0, 4).map((note) => (
                        <span
                          key={note}
                          className="text-[11px] px-2.5 py-0.5 rounded-full border"
                          style={{
                            backgroundColor: "var(--bg-canvas)",
                            borderColor: "var(--border-subtle)",
                            color: "var(--text-secondary)",
                          }}
                        >
                          {note}
                        </span>
                      ))}
                    </div>
                  )}

                  {/* Per-coffee pricing strip: bag price · €/kg · est. cost/cup */}
                  {pricing && (
                    <div
                      className="rounded-xl px-3 py-2 flex flex-wrap items-center justify-between gap-x-3 gap-y-1 text-xs font-telemetry"
                      style={{ backgroundColor: "var(--bg-subtle)" }}
                    >
                      <div className="flex items-baseline gap-1.5">
                        <span className="font-semibold text-sm" style={{ color: "var(--text-primary)" }}>
                          {formatCurrency(pricing.bagPrice, pricing.currency, locale)}
                        </span>
                        {pricing.bagWeightG && (
                          <span className="text-[11px]" style={{ color: "var(--text-muted)" }}>
                            / {pricing.bagWeightG} g
                          </span>
                        )}
                      </div>
                      <div className="flex items-center gap-2.5 text-[11px]">
                        {pricing.pricePerKg != null && (
                          <span className="font-medium" style={{ color: "var(--accent-warm)" }}>
                            {formatCurrency(pricing.pricePerKg, pricing.currency, locale)}/kg
                          </span>
                        )}
                        {pricing.estCupCost18g != null && (
                          <span className="font-medium" style={{ color: "var(--accent-sage)" }}>
                            ~{formatCurrency(pricing.estCupCost18g, pricing.currency, locale)}/{isFr ? "tasse" : "cup"}
                          </span>
                        )}
                      </div>
                    </div>
                  )}

                  <div
                    className="flex items-center justify-between gap-2 text-xs pt-3 mt-auto border-t font-telemetry"
                    style={{ borderColor: "var(--border-subtle)", color: "var(--text-muted)" }}
                  >
                    <span className="font-medium" style={{ color: "var(--text-primary)" }}>
                      {coffee.total_remaining_g != null ? `${coffee.total_remaining_g} g` : `${coffee.bags.length} lot(s)`}
                    </span>
                    <div className="flex items-center gap-3">
                      <span>{coffee.extraction_count} shots</span>
                      {(coffee.avg_rating ?? coffee.personal_rating) != null && (
                        <span
                          className="inline-flex items-center gap-1 font-semibold"
                          style={{ color: "var(--accent-warm)" }}
                        >
                          <Star className="w-3 h-3 fill-current" />
                          {(coffee.avg_rating ?? coffee.personal_rating)?.toFixed(1)}
                        </span>
                      )}
                    </div>
                  </div>
                </div>
              </Card>
            );
          })}
        </div>
      )}

      {/* Add Coffee Modal */}
      <Modal open={modalOpen} onClose={() => setModalOpen(false)} title={t("coffees.addCoffee")}>
        <form onSubmit={handleSubmit} className="flex flex-col gap-4">
          <div
            className="rounded-xl p-3.5 border flex flex-col gap-2.5"
            style={{ backgroundColor: "var(--bg-subtle)", borderColor: "var(--border-subtle)" }}
          >
            <input
              ref={scanInputRef}
              type="file"
              accept="image/jpeg,image/png,image/webp"
              capture="environment"
              onChange={handleBagScanFile}
              className="hidden"
            />
            <div className="flex flex-wrap items-center justify-between gap-2">
              <Button
                size="sm"
                variant="warm"
                disabled={scanning}
                onClick={() => scanInputRef.current?.click()}
              >
                <ScanLine className="w-4 h-4" />
                {scanning ? t("bagScan.scanning") : t("bagScan.button")}
              </Button>
            </div>
            <label className="inline-flex items-start gap-2 text-[11px] leading-snug cursor-pointer" style={{ color: "var(--text-secondary)" }}>
              <input
                type="checkbox"
                checked={scanConsent}
                onChange={(e) => setScanConsent(e.target.checked)}
                className="mt-0.5 accent-[var(--accent-primary)]"
              />
              <span>{t("bagScan.consent")}</span>
            </label>
            {uncertainFields.length > 0 && (
              <div className="text-xs font-medium" style={{ color: "var(--accent-warm)" }}>
                {t("bagScan.uncertainWarning")}: {uncertainFields.join(", ")}
              </div>
            )}
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
            <Field label={t("coffees.fields.name")}>
              <Input required value={name} onChange={(e) => setName(e.target.value)} placeholder="Ex. Éthiopie Yirgacheffe" />
            </Field>
            <Field label={t("coffees.fields.roaster")}>
              <Input value={roaster} onChange={(e) => setRoaster(e.target.value)} placeholder="Ex. Lomi, Kawa..." />
            </Field>
            <Field label={isFr ? "Pays du torréfacteur" : "Roaster country"} hint={t("app.optional")}>
              <Input value={roasterCountry} onChange={(e) => setRoasterCountry(e.target.value)} placeholder="Ex. France" />
            </Field>
            <Field label={t("coffees.fields.origin")}>
              <Input value={originCountry} onChange={(e) => setOriginCountry(e.target.value)} placeholder="Ex. Éthiopie (ou Brésil, Colombie)" />
            </Field>
            <Field label={t("coffees.fields.region")}>
              <Input value={region} onChange={(e) => setRegion(e.target.value)} placeholder="Ex. Yirgacheffe" />
            </Field>
            <Field label={t("coffees.fields.varietal")}>
              <Input value={varietal} onChange={(e) => setVarietal(e.target.value)} placeholder="Ex. Heirloom, Bourbon" />
            </Field>
            <Field label={t("coffees.fields.process")}>
              <Input value={process} onChange={(e) => setProcess(e.target.value)} placeholder="Lavé, Nature, Honey..." />
            </Field>
            <Field label={t("coffees.fields.farm")}>
              <Input value={farm} onChange={(e) => setFarm(e.target.value)} />
            </Field>
            <Field label={t("coffees.fields.altitude")}>
              <Input value={altitude} onChange={(e) => setAltitude(e.target.value)} placeholder="Ex. 1900–2100 m" />
            </Field>
            <Field label={t("coffees.fields.roastLevel")}>
              <Select value={roastLevel} onChange={(e) => setRoastLevel(e.target.value as RoastLevel | "")}>
                <option value="">—</option>
                <option value="light">{t("coffees.roastLevels.light")}</option>
                <option value="light_medium">{t("coffees.roastLevels.light_medium")}</option>
                <option value="medium">{t("coffees.roastLevels.medium")}</option>
                <option value="medium_dark">{t("coffees.roastLevels.medium_dark")}</option>
                <option value="dark">{t("coffees.roastLevels.dark")}</option>
              </Select>
            </Field>
            <Field label={t("coffees.fields.status")}>
              <Select value={status} onChange={(e) => setStatus(e.target.value as CoffeeStatus)}>
                <option value="active">{t("coffees.statuses.active")}</option>
                <option value="in_stock">{t("coffees.statuses.in_stock")}</option>
                <option value="wishlist">{t("coffees.statuses.wishlist")}</option>
                <option value="finished">{t("coffees.statuses.finished")}</option>
              </Select>
            </Field>
          </div>

          <Field label={t("coffees.fields.advertisedNotes")}>
            <Input
              value={advertisedNotes}
              onChange={(e) => setAdvertisedNotes(e.target.value)}
              placeholder="Bergamote, Citron, Jasmin"
            />
          </Field>

          <Field label={t("coffees.fields.roasterUrl")}>
            <Input type="url" value={roasterUrl} onChange={(e) => setRoasterUrl(e.target.value)} placeholder="https://..." />
          </Field>

          <ImageUpload photoId={photoId} onChange={setPhotoId} label={t("coffees.fields.photo")} />

          {/* Initial bag / lot section */}
          <div className="pt-3 border-t flex flex-col gap-3" style={{ borderColor: "var(--border-subtle)" }}>
            <div className="text-xs font-semibold uppercase tracking-wide" style={{ color: "var(--accent-warm)" }}>
              {t("coffees.initialBagSection")}
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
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
              <Field label={t("coffees.bagFields.price")}>
                <Input
                  type="number"
                  step="0.01"
                  min="0"
                  inputMode="decimal"
                  value={bagPrice}
                  onChange={(e) => setBagPrice(e.target.value)}
                  placeholder="15.50"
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
            </div>
            {(() => {
              const p = bagPrice !== "" ? parseFloat(bagPrice) : null;
              const w = bagWeight !== "" ? parseFloat(bagWeight) : null;
              const perKg = computePricePerKg(p, w);
              const perCup = computeCupCost(18, p, w);
              if (perKg == null) return null;
              return (
                <div
                  className="rounded-xl px-3.5 py-2 text-xs font-telemetry flex flex-wrap items-center justify-between gap-2"
                  style={{ backgroundColor: "var(--accent-warm-soft)", color: "var(--accent-warm)" }}
                >
                  <span>
                    {isFr ? "Équivalent" : "Equivalent"} :{" "}
                    <strong>{formatCurrency(perKg, bagCurrency, locale)}/kg</strong>
                  </span>
                  {perCup != null && (
                    <span>
                      ~<strong>{formatCurrency(perCup, bagCurrency, locale)}</strong> / 18 g
                    </span>
                  )}
                </div>
              );
            })()}
          </div>

          <Field label={t("coffees.fields.comments")}>
            <Textarea value={comments} onChange={(e) => setComments(e.target.value)} />
          </Field>

          <div className="flex justify-end gap-2 pt-2">
            <Button variant="secondary" onClick={() => setModalOpen(false)}>
              {t("app.cancel")}
            </Button>
            <Button type="submit" disabled={createMutation.isPending}>
              {createMutation.isPending ? t("app.saving") : t("app.save")}
            </Button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
