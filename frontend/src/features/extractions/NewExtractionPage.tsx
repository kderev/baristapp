import React, { useEffect, useRef, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useNavigate, useSearchParams } from "react-router-dom";
import { Save } from "lucide-react";
import { api } from "@/lib/api";
import {
  computeAvgFlowRate,
  computeBrewRatio,
  computeCupCost,
  formatBrewRatio,
  formatCurrency,
  formatNumber,
} from "@/lib/calculations";
import { isPersonalBest, pickTimerTarget } from "@/lib/insights";
import { useI18n } from "@/i18n";
import { useOfflineSync } from "@/app/OfflineSyncProvider";
import { useToast } from "@/components/ui/ToastProvider";
import type { BrewMethod, PuckPrepQuality, TastingEvaluation, TimerConvention } from "@/lib/types";
import { Button, Card, Field, Input, Select, Textarea } from "@/components/ui/Primitives";
import { ImageUpload } from "@/components/ui/ImageUpload";
import { ExtractionTimer } from "@/components/timer/ExtractionTimer";
import { EMPTY_TASTING, TastingForm } from "@/components/tasting/TastingForm";

export function NewExtractionPage({ localDraft = false }: { localDraft?: boolean }) {
  const { locale, t } = useI18n();
  const isFr = locale !== "en";
  const { notify } = useToast();
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [searchParams] = useSearchParams();

  const initialCoffeeId = searchParams.get("coffee") || "";
  const reproduceFromId = searchParams.get("from") || "";
  const startInTimerMode = searchParams.get("timer") === "1";
  const academyExerciseId = searchParams.get("exercise") || "";
  const initialMethodParam = (searchParams.get("method") as BrewMethod | null) || null;

  const [advancedMode, setAdvancedMode] = useState(false);

  // Form state
  const [coffeeId, setCoffeeId] = useState(initialCoffeeId);
  const [coffeeBagId, setCoffeeBagId] = useState("");
  const [machineId, setMachineId] = useState("");
  const [grinderId, setGrinderId] = useState("");
  const [method, setMethod] = useState<BrewMethod>(initialMethodParam || "espresso");
  const [grindSetting, setGrindSetting] = useState("");
  const [doseG, setDoseG] = useState("");
  const [yieldG, setYieldG] = useState("");
  const [durationS, setDurationS] = useState("");
  const [timerConvention, setTimerConvention] = useState<TimerConvention>("pump_start");
  const [preinfusionS, setPreinfusionS] = useState("");
  const [temperatureLabel, setTemperatureLabel] = useState("");
  const [pressureBar, setPressureBar] = useState("");
  const [basketType, setBasketType] = useState("");
  const [waterType, setWaterType] = useState("");
  const [drinkType, setDrinkType] = useState("");
  const [extraIngredientsCost, setExtraIngredientsCost] = useState("");
  const [consumablesCost, setConsumablesCost] = useState("");
  const [puckPrep, setPuckPrep] = useState<PuckPrepQuality | "">("");
  const [accessoryIds, setAccessoryIds] = useState<string[]>([]);
  const [notes, setNotes] = useState("");
  const [photoId, setPhotoId] = useState<string | null>(null);
  const [isReference, setIsReference] = useState(false);
  const [tasting, setTasting] = useState<TastingEvaluation>(EMPTY_TASTING);
  const [prefillBanner, setPrefillBanner] = useState<string | null>(null);
  const appliedSourceIdRef = useRef<string | null>(null);
  const appliedPrefillKeyRef = useRef<string | null>(null);

  const { online, queueExtraction } = useOfflineSync();
  const { data: coffees = [] } = useQuery({
    queryKey: ["coffees", "all"],
    enabled: online,
    queryFn: () => api.listCoffees(),
  });
  const { data: machines = [] } = useQuery({
    queryKey: ["machines", false],
    enabled: online,
    queryFn: () => api.listMachines(false),
  });
  const { data: grinders = [] } = useQuery({
    queryKey: ["grinders", false],
    enabled: online,
    queryFn: () => api.listGrinders(false),
  });
  const { data: accessories = [] } = useQuery({
    queryKey: ["accessories", false],
    enabled: online,
    queryFn: () => api.listAccessories(false),
  });

  // The user's own shots of this coffee give the stopwatch its landmark.
  const { data: coffeeShots = [] } = useQuery({
    queryKey: ["extractions", "timer-target", coffeeId],
    enabled: online && Boolean(coffeeId),
    queryFn: () => api.listExtractions({ coffee_id: coffeeId, limit: 200 }),
  });
  const timerTarget = coffeeId ? pickTimerTarget(coffeeShots, method, timerConvention) : null;

  // Reproduce mode
  const { data: sourceExtraction } = useQuery({
    queryKey: ["extraction", reproduceFromId],
    queryFn: () => api.getExtraction(reproduceFromId),
    enabled: online && !localDraft && Boolean(reproduceFromId),
  });

  // Prefill from last extraction when NOT reproducing a specific shot
  const { data: prefill } = useQuery({
    queryKey: ["extraction-prefill", coffeeId],
    queryFn: () => api.getExtractionPrefill(coffeeId || undefined),
    enabled: online && !localDraft && !reproduceFromId,
  });

  useEffect(() => {
    if (sourceExtraction && appliedSourceIdRef.current !== sourceExtraction.id) {
      appliedSourceIdRef.current = sourceExtraction.id;
      setCoffeeId(sourceExtraction.coffee_id || "");
      setCoffeeBagId(sourceExtraction.coffee_bag_id || "");
      setMachineId(sourceExtraction.machine_id || "");
      setGrinderId(sourceExtraction.grinder_id || "");
      setMethod(sourceExtraction.method);
      setGrindSetting(sourceExtraction.grind_setting || "");
      setDoseG(sourceExtraction.dose_g != null ? String(sourceExtraction.dose_g) : "");
      setYieldG(sourceExtraction.yield_g != null ? String(sourceExtraction.yield_g) : "");
      setTimerConvention(sourceExtraction.timer_convention);
      setTemperatureLabel(sourceExtraction.temperature_label || "");
      setBasketType(sourceExtraction.basket_type || "");
      setWaterType(sourceExtraction.water_type || "");
      setAccessoryIds(
        sourceExtraction.accessories
          .map((a) => a.accessory_id)
          .filter((id): id is string => Boolean(id))
      );
      setPrefillBanner(t("extractions.reproduceBanner"));
    }
  }, [sourceExtraction, t]);

  useEffect(() => {
    if (reproduceFromId || !prefill) return;
    const prefillKey = `${coffeeId || "default"}:${prefill.source}:${prefill.coffee_id ?? ""}`;
    if (appliedPrefillKeyRef.current === prefillKey) return;
    appliedPrefillKeyRef.current = prefillKey;
    if (prefill.coffee_id && !coffeeId) setCoffeeId(prefill.coffee_id);
    if (prefill.coffee_bag_id) setCoffeeBagId(prefill.coffee_bag_id);
    if (prefill.machine_id) setMachineId(prefill.machine_id);
    if (prefill.grinder_id) setGrinderId(prefill.grinder_id);
    setGrindSetting(prefill.grind_setting ?? "");
    if (prefill.dose_g != null) setDoseG(String(prefill.dose_g));
    if (prefill.yield_g != null) setYieldG(String(prefill.yield_g));
    setMethod(prefill.method);
    setTemperatureLabel(prefill.temperature_label ?? "");
    setBasketType(prefill.basket_type ?? "");
    setWaterType(prefill.water_type ?? "");
    setTimerConvention(prefill.timer_convention);
    setAccessoryIds(prefill.accessory_ids);
    if (prefill.source === "last_coffee_extraction") {
      setPrefillBanner(t("extractions.prefillBanner"));
    }
  }, [prefill, reproduceFromId, coffeeId, t]);

  const selectedCoffee = coffees.find((c) => c.id === coffeeId);
  const availableBags = selectedCoffee?.bags.filter((b) => b.status !== "finished") ?? [];
  const selectedBag = selectedCoffee?.bags.find((b) => b.id === coffeeBagId) ?? availableBags[0];
  const selectedGrinder = grinders.find((g) => g.id === grinderId);

  // Auto-select active bag when user changes coffee
  useEffect(() => {
    if (!selectedCoffee) {
      setCoffeeBagId("");
      return;
    }
    const stillValid = selectedCoffee.bags.some((b) => b.id === coffeeBagId);
    if (!stillValid) {
      const active = selectedCoffee.bags.find((b) => b.status === "active") ?? selectedCoffee.bags[0];
      setCoffeeBagId(active?.id ?? "");
    }
  }, [coffeeId, selectedCoffee, coffeeBagId]);

  const parsedDose = doseG !== "" ? parseFloat(doseG) : null;
  const parsedYield = yieldG !== "" ? parseFloat(yieldG) : null;
  const parsedDuration = durationS !== "" ? parseFloat(durationS) : null;
  const parsedExtra = extraIngredientsCost !== "" ? parseFloat(extraIngredientsCost) : 0;
  const parsedConsumables = consumablesCost !== "" ? parseFloat(consumablesCost) : 0;

  const liveRatio = computeBrewRatio(parsedDose, parsedYield);
  const liveFlow = computeAvgFlowRate(parsedYield, parsedDuration);
  const liveBeanCost = computeCupCost(parsedDose, selectedBag?.price, selectedBag?.initial_weight_g);
  const liveCost =
    liveBeanCost != null || parsedExtra > 0 || parsedConsumables > 0
      ? Math.round(((liveBeanCost ?? 0) + (Number.isFinite(parsedExtra) ? parsedExtra : 0) + (Number.isFinite(parsedConsumables) ? parsedConsumables : 0)) * 100) / 100
      : null;

  const hasTastingData =
    tasting.overall_rating !== null ||
    tasting.acidity !== null ||
    tasting.acidity_quality !== null ||
    tasting.bitterness !== null ||
    tasting.bitterness_quality !== null ||
    tasting.sweetness !== null ||
    tasting.body !== null ||
    tasting.mouthfeel !== null ||
    tasting.astringency !== null ||
    tasting.balance !== null ||
    tasting.finish_length !== null ||
    tasting.intensity !== null ||
    Boolean(tasting.tasting_notes?.trim()) ||
    tasting.aromas.length > 0;


  const saveMutation = useMutation({
    mutationFn: (payload: Record<string, unknown>) => api.createExtraction(payload),
    onSuccess: () => {
      const record = isPersonalBest(tasting.overall_rating, selectedCoffee?.best_rating);
      void queryClient.invalidateQueries({ queryKey: ["extractions"] });
      void queryClient.invalidateQueries({ queryKey: ["dashboard-today"] });
      void queryClient.invalidateQueries({ queryKey: ["coffees"] });
      void queryClient.invalidateQueries({ queryKey: ["budget-dashboard"] });
      void queryClient.invalidateQueries({ queryKey: ["passport-overview"] });
      void queryClient.invalidateQueries({ queryKey: ["academy-overview"] });
      if (record && tasting.overall_rating != null) {
        notify(
          t("extractions.newRecord", {
            coffee: selectedCoffee?.name ?? "",
            rating: formatNumber(tasting.overall_rating, locale),
          }),
          "record"
        );
      } else {
        notify(t("extractions.saved"));
      }
      navigate(academyExerciseId ? "/academy" : "/");
    },
    onError: (err) => notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error"),
  });

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const payload: Record<string, unknown> = {
      coffee_id: coffeeId || null,
      coffee_bag_id: coffeeBagId || null,
      machine_id: machineId || null,
      grinder_id: grinderId || null,
      method,
      grind_setting: grindSetting.trim() || null,
      dose_g: parsedDose,
      yield_g: parsedYield,
      duration_s: parsedDuration,
      timer_convention: timerConvention,
      preinfusion_s: preinfusionS !== "" ? parseFloat(preinfusionS) : null,
      temperature_label: temperatureLabel.trim() || null,
      pressure_bar: pressureBar !== "" ? parseFloat(pressureBar) : null,
      basket_type: basketType.trim() || null,
      water_type: waterType.trim() || null,
      drink_type: drinkType || null,
      extra_ingredients_cost:
        extraIngredientsCost !== "" ? parseFloat(extraIngredientsCost) : null,
      consumables_cost: consumablesCost !== "" ? parseFloat(consumablesCost) : null,
      academy_exercise_id: academyExerciseId || null,
      puck_prep_quality: puckPrep || null,
      notes: notes.trim() || null,
      photo_id: photoId,
      is_reference: isReference,
      accessory_ids: accessoryIds,
      tasting: hasTastingData ? tasting : null,
    };

    if (!online) {
      try {
        await queueExtraction({ ...payload, extracted_at: new Date().toISOString() });
      } catch {
        notify(t("app.offlineStorageError"), "error");
        return;
      }
      notify(
        isFr
          ? "Enregistré hors connexion (synchronisation automatique au retour du réseau)."
          : "Saved offline (will sync automatically when back online)."
      );
      navigate("/");
      return;
    }

    saveMutation.mutate(payload);
  };

  const toggleAccessory = (id: string) => {
    setAccessoryIds((prev) => (prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]));
  };

  return (
    <div className="flex flex-col gap-5">
      <header className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="font-editorial text-[2rem] sm:text-4xl leading-tight font-medium">{t("extractions.newTitle")}</h1>
        </div>
        <div
          className="inline-flex rounded-full p-1 border text-xs font-medium"
          style={{ backgroundColor: "var(--bg-surface)", borderColor: "var(--border-subtle)" }}
        >
          <button
            type="button"
            onClick={() => setAdvancedMode(false)}
            className="px-3.5 py-1.5 rounded-full cursor-pointer"
            style={
              !advancedMode
                ? { backgroundColor: "var(--accent-primary)", color: "var(--accent-primary-fg)" }
                : { color: "var(--text-secondary)" }
            }
          >
            {t("extractions.quickMode")}
          </button>
          <button
            type="button"
            onClick={() => setAdvancedMode(true)}
            className="px-3.5 py-1.5 rounded-full cursor-pointer"
            style={
              advancedMode
                ? { backgroundColor: "var(--accent-primary)", color: "var(--accent-primary-fg)" }
                : { color: "var(--text-secondary)" }
            }
          >
            {t("extractions.advancedMode")}
          </button>
        </div>
      </header>

      {academyExerciseId && (
        <div
          className="rounded-xl px-4 py-3 text-xs font-medium border"
          style={{
            backgroundColor: "var(--accent-sage-soft)",
            borderColor: "var(--accent-sage)",
            color: "var(--accent-sage)",
          }}
        >
          Coffee Academy Lab — {academyExerciseId}
        </div>
      )}

      {prefillBanner && (
        <p className="text-sm" style={{ color: "var(--text-secondary)" }}>
          {prefillBanner}
        </p>
      )}

      {/* Integrated Extraction Stopwatch */}
      <details open={startInTimerMode || localDraft || advancedMode}>
        <summary className="disclosure">{t("tasting.timerLabel")}</summary>
        <ExtractionTimer
          convention={timerConvention}
          onConventionChange={setTimerConvention}
          onApplyDuration={(sec) => setDurationS(String(sec))}
          onApplyFirstDrop={(sec) => setPreinfusionS(String(sec))}
          initialFullscreen={startInTimerMode}
          target={timerTarget}
        />
      </details>

      <form onSubmit={handleSubmit} className="flex flex-col gap-5">
        {/* Core parameters */}
        <Card className="flex flex-col gap-4">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
            <Field label={t("extractions.fields.coffee")}>
              <Select
                value={coffeeId}
                onChange={(e) => setCoffeeId(e.target.value)}
              >
                <option value="">— {t("app.none")} —</option>
                {coffees.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.name}{c.roaster ? ` (${c.roaster})` : ""}
                  </option>
                ))}
              </Select>
            </Field>

            {selectedCoffee && selectedCoffee.bags.length > 0 && (
              <Field label={t("extractions.fields.bag")}>
                <Select value={coffeeBagId} onChange={(e) => setCoffeeBagId(e.target.value)}>
                  <option value="">—</option>
                  {selectedCoffee.bags.map((b) => (
                    <option key={b.id} value={b.id}>
                      {b.roast_date
                        ? `${isFr ? "Torréfié le" : "Roasted"} ${new Date(`${b.roast_date}T00:00:00`).toLocaleDateString(isFr ? "fr-FR" : "en-US", { day: "numeric", month: "long" })}`
                        : t(`coffees.bagStatuses.${b.status}`)}
                      {b.remaining_weight_g != null ? ` · ${formatNumber(b.remaining_weight_g, locale)} g` : ""}
                      {b.price != null ? ` · ${formatCurrency(b.price, b.currency, locale)}` : ""}
                    </option>
                  ))}
                </Select>
              </Field>
            )}

            <Field label={t("extractions.fields.method")}>
              <Select value={method} onChange={(e) => setMethod(e.target.value as BrewMethod)}>
                {(["espresso", "ristretto", "lungo", "americano", "v60", "aeropress", "chemex", "french_press", "moka", "cold_brew", "other"] as BrewMethod[]).map((m) => (
                  <option key={m} value={m}>
                    {t(`extractions.methods.${m}`)}
                  </option>
                ))}
              </Select>
            </Field>

          </div>

          <details open={advancedMode || localDraft || Boolean(reproduceFromId || academyExerciseId)}>
            <summary className="disclosure">
              {t("tasting.recipe")}
              <span className="text-sm font-normal text-[var(--text-secondary)]">
                {[doseG && doseG + " g", yieldG && "→ " + yieldG + " g", durationS && durationS + " s"].filter(Boolean).join(" ")}
              </span>
            </summary>
            <div className="flex flex-col gap-4 pt-3">
              <div>
                <Field label={t("extractions.fields.grinder")}>
                  <Select
                    value={grinderId}
                    onChange={(e) => {
                      const next = e.target.value;
                      if (next !== grinderId) {
                        // Never carry grind setting automatically across different grinders
                        setGrindSetting("");
                      }
                      setGrinderId(next);
                    }}
                  >
                    <option value="">— {t("app.none")} —</option>
                    {grinders.map((g) => (
                      <option key={g.id} value={g.id}>
                        {g.brand} {g.model}
                      </option>
                    ))}
                  </Select>
                </Field>
              </div>

              {/* Primary numeric brew telemetry */}
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                <Field label={t("extractions.fields.dose")}>
                  <Input
                    type="number"
                    step="0.1"
                    min="0"
                    inputMode="decimal"
                    className="font-telemetry"
                    value={doseG}
                    onChange={(e) => setDoseG(e.target.value)}
                    placeholder="18.0"
                  />
                </Field>
                <Field label={t("extractions.fields.yield")}>
                  <Input
                    type="number"
                    step="0.1"
                    min="0"
                    inputMode="decimal"
                    className="font-telemetry"
                    value={yieldG}
                    onChange={(e) => setYieldG(e.target.value)}
                    placeholder="36.0"
                  />
                </Field>
                <Field label={t("extractions.fields.duration")}>
                  <Input
                    type="number"
                    step="0.1"
                    min="0"
                    inputMode="decimal"
                    className="font-telemetry"
                    value={durationS}
                    onChange={(e) => setDurationS(e.target.value)}
                    placeholder="27.0"
                  />
                </Field>
                <Field
                  label={t("extractions.fields.grindSetting")}
                  hint={selectedGrinder?.adjustment_unit ?? undefined}
                >
                  <Input
                    className="font-telemetry"
                    value={grindSetting}
                    onChange={(e) => setGrindSetting(e.target.value)}
                    placeholder="Ex. 42"
                  />
                </Field>
              </div>

              {/* Live computed metrics bar */}
              <div
                className="grid grid-cols-3 gap-4 rounded-xl p-4"
                style={{ backgroundColor: "var(--bg-subtle)" }}
              >
                <div className="flex flex-col-reverse justify-end">
                  <div className="font-telemetry text-lg font-semibold" data-testid="live-ratio">
                    {formatBrewRatio(liveRatio, locale)}
                  </div>
                  <div className="stat-label">{t("extractions.computed.ratio")}</div>
                </div>
                <div className="flex flex-col-reverse justify-end">
                  <div className="font-telemetry text-lg font-semibold">
                    {liveFlow != null ? `${formatNumber(liveFlow, locale)} g/s` : "—"}
                  </div>
                  <div className="stat-label">{t("extractions.computed.flow")}</div>
                </div>
                <div className="flex flex-col-reverse justify-end">
                  <div className="font-telemetry text-lg font-semibold">
                    {liveCost != null ? formatCurrency(liveCost, selectedBag?.currency ?? "EUR", locale) : "—"}
                  </div>
                  <div className="stat-label">{t("extractions.computed.cost")}</div>
                </div>
              </div>

              {/* Advanced fields */}
              {advancedMode && (
                <div className="pt-3 border-t flex flex-col gap-3.5" style={{ borderColor: "var(--border-subtle)" }}>
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
                    <Field label={t("extractions.fields.machine")}>
                      <Select value={machineId} onChange={(e) => setMachineId(e.target.value)}>
                        <option value="">— {t("app.none")} —</option>
                        {machines.map((m) => (
                          <option key={m.id} value={m.id}>
                            {m.brand} {m.model}
                          </option>
                        ))}
                      </Select>
                    </Field>
                    <Field label={t("extractions.fields.temperature")}>
                      <Input
                        value={temperatureLabel}
                        onChange={(e) => setTemperatureLabel(e.target.value)}
                        placeholder="Ex. 93°C ou Niveau 2"
                      />
                    </Field>
                    <Field label={t("extractions.fields.preinfusion")}>
                      <Input
                        type="number"
                        step="0.5"
                        min="0"
                        inputMode="decimal"
                        value={preinfusionS}
                        onChange={(e) => setPreinfusionS(e.target.value)}
                      />
                    </Field>
                    <Field label={t("extractions.fields.pressure")} hint={t("app.optional")}>
                      <Input
                        type="number"
                        step="0.1"
                        min="0"
                        max="20"
                        inputMode="decimal"
                        value={pressureBar}
                        onChange={(e) => setPressureBar(e.target.value)}
                        placeholder={isFr ? "Si mesurée" : "If measured"}
                      />
                    </Field>
                    <Field label={t("extractions.fields.basket")}>
                      <Input value={basketType} onChange={(e) => setBasketType(e.target.value)} placeholder="Double 51mm non-pressurisé" />
                    </Field>
                    <Field label={t("extractions.fields.puckPrep")}>
                      <Select value={puckPrep} onChange={(e) => setPuckPrep(e.target.value as PuckPrepQuality | "")}>
                        <option value="">—</option>
                        <option value="poor">{t("extractions.puckQualities.poor")}</option>
                        <option value="average">{t("extractions.puckQualities.average")}</option>
                        <option value="good">{t("extractions.puckQualities.good")}</option>
                        <option value="excellent">{t("extractions.puckQualities.excellent")}</option>
                      </Select>
                    </Field>
                  </div>

                  {/* Water profile tracking */}
                  <div className="flex flex-col gap-2">
                    <Field label={isFr ? "Eau utilisée" : "Water used"} hint={t("app.optional")}>
                      <Input
                        value={waterType}
                        onChange={(e) => setWaterType(e.target.value)}
                        placeholder="Ex. Filtrée (Brita / BWT), Volvic, Mont Roucous..."
                      />
                    </Field>
                    <div className="flex flex-wrap gap-1.5">
                      {["Filtrée (Brita / BWT)", "Volvic", "Mont Roucous", "Eau du robinet", "Reminéralisée"].map(
                        (preset) => {
                          const active = waterType === preset;
                          return (
                            <button
                              key={preset}
                              type="button"
                              onClick={() => setWaterType(active ? "" : preset)}
                              className="px-2.5 py-1 rounded-full text-xs font-medium border cursor-pointer"
                              style={{
                                backgroundColor: active ? "var(--accent-warm)" : "var(--bg-canvas)",
                                color: active ? "var(--accent-warm-fg)" : "var(--text-secondary)",
                                borderColor: active ? "var(--accent-warm)" : "var(--border-subtle)",
                              }}
                            >
                              {preset}
                            </button>
                          );
                        }
                      )}
                    </div>
                  </div>

                  {/* Coffee Budget: drink type & extra ingredients / consumables */}
                  <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                    <Field label={isFr ? "Boisson" : "Drink"} hint={t("app.optional")}>
                      <Select value={drinkType} onChange={(e) => setDrinkType(e.target.value)}>
                        <option value="">Auto</option>
                        <option value="espresso">Espresso</option>
                        <option value="double_espresso">Double espresso</option>
                        <option value="cappuccino">Cappuccino</option>
                        <option value="latte">Latte</option>
                        <option value="flat_white">Flat white</option>
                        <option value="americano">Americano</option>
                        <option value="filter">{isFr ? "Filtre" : "Filter"}</option>
                        <option value="cold_brew">Cold Brew</option>
                      </Select>
                    </Field>
                    <Field label={isFr ? "Lait / Extra" : "Milk / Extra"} hint={t("app.optional")}>
                      <Input
                        type="number"
                        step="0.01"
                        min="0"
                        inputMode="decimal"
                        placeholder="0.20"
                        value={extraIngredientsCost}
                        onChange={(e) => setExtraIngredientsCost(e.target.value)}
                      />
                    </Field>
                    <Field label={isFr ? "Consommables" : "Consumables"} hint={t("app.optional")}>
                      <Input
                        type="number"
                        step="0.01"
                        min="0"
                        inputMode="decimal"
                        placeholder="0.05"
                        value={consumablesCost}
                        onChange={(e) => setConsumablesCost(e.target.value)}
                      />
                    </Field>
                  </div>

                  {accessories.length > 0 && (
                    <div className="flex flex-col gap-1.5">
                      <span className="text-xs font-semibold" style={{ color: "var(--text-secondary)" }}>
                        {t("extractions.fields.accessories")}
                      </span>
                      <div className="flex flex-wrap gap-2">
                        {accessories.map((acc) => {
                          const active = accessoryIds.includes(acc.id);
                          return (
                            <button
                              key={acc.id}
                              type="button"
                              onClick={() => toggleAccessory(acc.id)}
                              className="px-3 py-1.5 rounded-xl text-xs font-medium border cursor-pointer"
                              style={{
                                backgroundColor: active ? "var(--accent-primary)" : "var(--bg-subtle)",
                                color: active ? "var(--accent-primary-fg)" : "var(--text-primary)",
                                borderColor: active ? "var(--accent-primary)" : "var(--border-subtle)",
                              }}
                            >
                              {acc.name}
                            </button>
                          );
                        })}
                      </div>
                    </div>
                  )}

                  {online && <ImageUpload photoId={photoId} onChange={setPhotoId} label={t("extractions.fields.photo")} />}
                </div>
              )}

              <Field label={t("extractions.fields.notes")}>
                <Textarea value={notes} onChange={(e) => setNotes(e.target.value)} />
              </Field>

              <label className="inline-flex items-center gap-2 text-xs font-medium cursor-pointer" style={{ color: "var(--text-secondary)" }}>
                <input
                  type="checkbox"
                  checked={isReference}
                  onChange={(e) => setIsReference(e.target.checked)}
                  className="accent-[var(--accent-primary)]"
                />
                {t("extractions.markReference")}
              </label>
            </div>
          </details>
        </Card>

        {/* Tasting evaluation & Aroma Wheel */}
        <TastingForm value={tasting} onChange={setTasting} />

        <Button type="submit" size="lg" disabled={saveMutation.isPending} className="w-full">
          <Save className="w-4 h-4" />
          {saveMutation.isPending ? t("app.saving") : t("extractions.saveExtraction")}
        </Button>
      </form>
    </div>
  );
}
