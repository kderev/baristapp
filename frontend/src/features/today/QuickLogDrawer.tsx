import { useEffect, useRef, useState } from "react";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { Minus, Plus, Zap } from "lucide-react";
import { api } from "@/lib/api";
import { formatNumber } from "@/lib/calculations";
import { isPersonalBest } from "@/lib/insights";
import { useI18n } from "@/i18n";
import { useOfflineSync } from "@/app/OfflineSyncProvider";
import { useToast } from "@/components/ui/ToastProvider";
import type { Extraction, DashboardToday } from "@/lib/types";
import { Button, Input, Modal } from "@/components/ui/Primitives";
import { RatingPicker, tapHaptic } from "@/components/tasting/RatingPicker";

const sensoryOptions = {
  sour: { acidity_quality: "unpleasant_sharp" },
  balanced: { acidity_quality: "balanced", bitterness_quality: "balanced" },
  bitter: { bitterness_quality: "excessive_harsh" },
  watery: { mouthfeel: "watery" },
  dry: { mouthfeel: "astringent_dry" },
} as const;
type ExpressTaste = keyof typeof sensoryOptions;

function parsePositiveNumber(raw: string): number | null {
  if (!raw.trim()) return null;
  const n = parseFloat(raw);
  return Number.isFinite(n) && n > 0 ? n : null;
}

export function QuickLogDrawer({
  open,
  onClose,
  dashboard,
}: {
  open: boolean;
  onClose: () => void;
  dashboard: DashboardToday;
}) {
  const { locale, t } = useI18n();
  const { online, queueExtraction } = useOfflineSync();
  const { notify } = useToast();
  const queryClient = useQueryClient();

  const template: Extraction | null =
    dashboard.reference_extraction_for_active_coffee ?? dashboard.last_extraction ?? null;

  const [doseG, setDoseG] = useState("");
  const [yieldG, setYieldG] = useState("");
  const [durationS, setDurationS] = useState("");
  const [grindSetting, setGrindSetting] = useState("");
  const [rating, setRating] = useState<number | null>(null);
  const [taste, setTaste] = useState<ExpressTaste | null>(null);
  const wasOpenRef = useRef(false);

  useEffect(() => {
    const justOpened = open && !wasOpenRef.current;
    wasOpenRef.current = open;
    if (!justOpened) return;
    setDoseG(template?.dose_g != null ? String(template.dose_g) : "");
    setYieldG(template?.yield_g != null ? String(template.yield_g) : "");
    setDurationS(template?.duration_s != null ? String(template.duration_s) : "");
    setGrindSetting(template?.grind_setting ?? "");
    setRating(null);
    setTaste(null);
  }, [open, template]);

  const saveMutation = useMutation({
    mutationFn: (payload: Record<string, unknown>) => api.createExtraction(payload),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["dashboard-today"] });
      void queryClient.invalidateQueries({ queryKey: ["extractions"] });
      void queryClient.invalidateQueries({ queryKey: ["coffees"] });
      void queryClient.invalidateQueries({ queryKey: ["budget-dashboard"] });
      void queryClient.invalidateQueries({ queryKey: ["passport-overview"] });
      const previousBest = dashboard.best_extraction_for_active_coffee?.tasting?.overall_rating;
      if (dashboard.active_coffee && rating !== null && isPersonalBest(rating, previousBest)) {
        notify(
          t("extractions.newRecord", {
            coffee: dashboard.active_coffee.name,
            rating: formatNumber(rating, locale),
          }),
          "record"
        );
      } else {
        notify(t("quickLog.saved"));
      }
      onClose();
    },
    onError: (err) => notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error"),
  });

  const adjustDuration = (delta: number) => {
    const parsed = parseFloat(durationS);
    const current = Number.isFinite(parsed) && parsed > 0 ? parsed : 25;
    setDurationS(String(Math.max(1, Math.round((current + delta) * 10) / 10)));
  };

  const handleSave = async () => {
    const tastingPayload = rating === null && taste === null ? null : {
      overall_rating: rating,
      ...(taste ? sensoryOptions[taste] : {}),
      aromas: [],
    };

    const resolvedCoffeeId = dashboard.active_coffee?.coffee_id ?? template?.coffee_id ?? null;
    const resolvedBagId = dashboard.active_coffee
      ? dashboard.active_coffee.active_bag_id ??
        (template?.coffee_id === dashboard.active_coffee.coffee_id ? template.coffee_bag_id : null)
      : template?.coffee_bag_id ?? null;

    const payload: Record<string, unknown> = {
      coffee_id: resolvedCoffeeId,
      coffee_bag_id: resolvedBagId,
      machine_id: template?.machine_id ?? null,
      grinder_id: template?.grinder_id ?? null,
      method: template?.method ?? "espresso",
      dose_g: parsePositiveNumber(doseG),
      yield_g: parsePositiveNumber(yieldG),
      duration_s: parsePositiveNumber(durationS),
      grind_setting: grindSetting.trim() || null,
      timer_convention: template?.timer_convention ?? "pump_start",
      accessory_ids: [],
      tasting: tastingPayload,
    };

    if (!online) {
      try {
        await queueExtraction({ ...payload, extracted_at: new Date().toISOString() });
      } catch {
        notify(t("app.offlineStorageError"), "error");
        return;
      }
      notify(t("quickLog.offline"));
      onClose();
      return;
    }

    saveMutation.mutate(payload);
  };

  return (
    <Modal
      open={open}
      onClose={onClose}
      title={t("quickLog.title")}
    >
      <div className="flex flex-col gap-4 pb-5 sm:pb-7 [overflow-wrap:anywhere]">
        {dashboard.active_coffee && (
          <div className="flex items-center justify-between gap-2 text-xs pb-3 border-b" style={{ borderColor: "var(--border-subtle)" }}>
            <span className="font-medium text-sm">{dashboard.active_coffee.name}</span>
            {template?.grinder_name_snapshot && (
              <span style={{ color: "var(--text-muted)" }}>{template.grinder_name_snapshot}</span>
            )}
          </div>
        )}

        <RatingPicker value={rating} onChange={setRating} />

        <details>
          <summary className="disclosure">
            {t("tasting.recipe")}
            <span className="ml-2 text-xs font-normal text-[var(--text-secondary)]">
              {[doseG && doseG + " g", yieldG && "→ " + yieldG + " g", durationS && durationS + " s"].filter(Boolean).join(" · ")}
            </span>
          </summary>
          <div className="flex flex-col gap-4 pt-3">
            {/* Dose / Yield / Grind quick row */}
            <div className="grid grid-cols-3 gap-2.5">
              <div>
                <label htmlFor="quick-doseG" className="eyebrow block mb-1">{t("extractions.fields.dose")}</label>
                <Input
                  type="number"
                  min="0"
                  step="0.1"
                  inputMode="decimal"
                  className="font-telemetry text-base sm:text-sm"
                  id="quick-doseG"
                  value={doseG}
                  onChange={(e) => setDoseG(e.target.value)}
                />
              </div>
              <div>
                <label htmlFor="quick-yieldG" className="eyebrow block mb-1">{t("quickLog.yield")}</label>
                <Input
                  type="number"
                  min="0"
                  step="0.1"
                  inputMode="decimal"
                  className="font-telemetry text-base sm:text-sm"
                  id="quick-yieldG"
                  value={yieldG}
                  onChange={(e) => setYieldG(e.target.value)}
                />
              </div>
              <div>
                <label htmlFor="quick-grindSetting" className="eyebrow block mb-1">{t("quickLog.grind")}</label>
                <Input
                  className="font-telemetry text-base sm:text-sm"
                  id="quick-grindSetting"
                  value={grindSetting}
                  onChange={(e) => setGrindSetting(e.target.value)}
                  placeholder={t("quickLog.settingExample")}
                />
              </div>
            </div>

            {/* Duration with -1s / +1s tactile steppers */}
            <div className="flex flex-col gap-1.5">
              <label htmlFor="quick-durationS" className="eyebrow">{t("extractions.fields.duration")}</label>
              <div className="flex items-center gap-2">
                <Button variant="secondary" size="sm" onClick={() => adjustDuration(-1)} aria-label={t("quickLog.minusSecond")}>
                  <Minus className="w-4 h-4" />
                </Button>
                <Input
                  type="number"
                  min="0"
                  step="0.5"
                  inputMode="decimal"
                  className="font-telemetry text-center text-lg font-semibold"
                  id="quick-durationS"
                  value={durationS}
                  onChange={(e) => setDurationS(e.target.value)}
                />
                <Button variant="secondary" size="sm" onClick={() => adjustDuration(1)} aria-label={t("quickLog.plusSecond")}>
                  <Plus className="w-4 h-4" />
                </Button>
              </div>
            </div>
          </div>
        </details>
        <fieldset className="min-w-0">
          <legend className="eyebrow mb-2">{t("quickLog.taste")}</legend>
          <div className="grid grid-cols-6 gap-1.5">
            {(Object.keys(sensoryOptions) as ExpressTaste[]).map((key) => {
              const active = taste === key;
              return (
                <button
                  key={key}
                  type="button"
                  aria-pressed={active}
                  onClick={() => {
                    tapHaptic();
                    setTaste(active ? null : key);
                  }}
                  className="col-span-2 min-h-10 rounded-full text-xs font-medium border cursor-pointer active:scale-95 nth-[n+4]:col-span-3"
                  style={{
                    backgroundColor: active ? "var(--accent-primary)" : "var(--bg-canvas)",
                    color: active ? "var(--accent-primary-fg)" : "var(--text-secondary)",
                    borderColor: active ? "var(--accent-primary)" : "var(--border-subtle)",
                  }}
                >
                  {t(`quickLog.${key}`)}
                </button>
              );
            })}
          </div>
        </fieldset>

        <Button
          size="lg"
          disabled={saveMutation.isPending}
          onClick={() => void handleSave()}
          className="w-full"
        >
          <Zap className="w-4 h-4" />
          {saveMutation.isPending ? t("app.saving") : t("quickLog.save")}
        </Button>
      </div>
    </Modal>
  );
}
