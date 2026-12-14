import { useEffect, useRef, useState } from "react";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { Minus, Plus, Zap } from "lucide-react";
import { api } from "@/lib/api";
import { useI18n } from "@/i18n";
import { useOfflineSync } from "@/app/OfflineSyncProvider";
import { useToast } from "@/components/ui/ToastProvider";
import type { Extraction, DashboardToday } from "@/lib/types";
import { Button, Input, Modal } from "@/components/ui/Primitives";

type ExpressTaste = "sour" | "balanced" | "bitter" | null;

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
  const { locale } = useI18n();
  const isFr = locale !== "en";
  const { online, queueExtraction } = useOfflineSync();
  const { notify } = useToast();
  const queryClient = useQueryClient();

  const template: Extraction | null =
    dashboard.reference_extraction_for_active_coffee ?? dashboard.last_extraction ?? null;

  const [doseG, setDoseG] = useState("");
  const [yieldG, setYieldG] = useState("");
  const [durationS, setDurationS] = useState("");
  const [grindSetting, setGrindSetting] = useState("");
  const [rating, setRating] = useState<number>(8);
  const [taste, setTaste] = useState<ExpressTaste>("balanced");
  const wasOpenRef = useRef(false);

  useEffect(() => {
    const justOpened = open && !wasOpenRef.current;
    wasOpenRef.current = open;
    if (!justOpened) return;
    if (template) {
      setDoseG(template.dose_g != null ? String(template.dose_g) : "");
      setYieldG(template.yield_g != null ? String(template.yield_g) : "");
      setDurationS(template.duration_s != null ? String(template.duration_s) : "");
      setGrindSetting(template.grind_setting ?? "");
      setRating(template.tasting?.overall_rating ?? 8);
      setTaste("balanced");
    } else {
      setDoseG("");
      setYieldG("");
      setDurationS("");
      setGrindSetting("");
      setRating(8);
      setTaste("balanced");
    }
  }, [open, template]);

  const saveMutation = useMutation({
    mutationFn: (payload: Record<string, unknown>) => api.createExtraction(payload),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["dashboard-today"] });
      void queryClient.invalidateQueries({ queryKey: ["extractions"] });
      void queryClient.invalidateQueries({ queryKey: ["coffees"] });
      void queryClient.invalidateQueries({ queryKey: ["budget-dashboard"] });
      void queryClient.invalidateQueries({ queryKey: ["passport-overview"] });
      notify(isFr ? "Extraction express enregistrée !" : "Express shot logged!");
      onClose();
    },
    onError: (err) => notify(err instanceof Error ? err.message : "Error", "error"),
  });

  const adjustDuration = (delta: number) => {
    const parsed = parseFloat(durationS);
    const current = Number.isFinite(parsed) && parsed > 0 ? parsed : 25;
    setDurationS(String(Math.max(1, Math.round((current + delta) * 10) / 10)));
  };

  const handleSave = async () => {
    const tastingPayload: Record<string, unknown> = {
      overall_rating: rating,
      aromas: [],
    };
    if (taste === "sour") {
      tastingPayload.acidity = 5;
      tastingPayload.acidity_quality = "unpleasant_sharp";
      tastingPayload.bitterness = 2;
      tastingPayload.balance = 2;
    } else if (taste === "bitter") {
      tastingPayload.bitterness = 5;
      tastingPayload.bitterness_quality = "excessive_harsh";
      tastingPayload.acidity = 2;
      tastingPayload.balance = 2;
    } else if (taste === "balanced") {
      tastingPayload.acidity = 3;
      tastingPayload.acidity_quality = "balanced";
      tastingPayload.bitterness = 3;
      tastingPayload.bitterness_quality = "balanced";
      tastingPayload.sweetness = 4;
      tastingPayload.balance = 5;
    }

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
      await queueExtraction(payload);
      notify(isFr ? "Enregistré hors connexion !" : "Saved offline!");
      onClose();
      return;
    }

    saveMutation.mutate(payload);
  };

  const quickRatings = [6, 7, 7.5, 8, 8.5, 9, 9.5];

  return (
    <Modal
      open={open}
      onClose={onClose}
      title={isFr ? "Tirage express" : "Express shot"}
    >
      <div className="flex flex-col gap-5">
        {dashboard.active_coffee && (
          <div className="flex items-center justify-between gap-2 text-xs pb-3 border-b" style={{ borderColor: "var(--border-subtle)" }}>
            <span className="font-medium text-sm">{dashboard.active_coffee.name}</span>
            {template?.grinder_name_snapshot && (
              <span style={{ color: "var(--text-muted)" }}>{template.grinder_name_snapshot}</span>
            )}
          </div>
        )}

        {/* Dose / Yield / Grind quick row */}
        <div className="grid grid-cols-3 gap-2.5">
          <div>
            <label className="eyebrow text-[10px] block mb-1">{isFr ? "Dose (g)" : "Dose (g)"}</label>
            <Input
              type="number"
              min="0"
              step="0.1"
              inputMode="decimal"
              className="font-telemetry text-base sm:text-sm"
              value={doseG}
              onChange={(e) => setDoseG(e.target.value)}
            />
          </div>
          <div>
            <label className="eyebrow text-[10px] block mb-1">{isFr ? "Tasse (g)" : "Yield (g)"}</label>
            <Input
              type="number"
              min="0"
              step="0.1"
              inputMode="decimal"
              className="font-telemetry text-base sm:text-sm"
              value={yieldG}
              onChange={(e) => setYieldG(e.target.value)}
            />
          </div>
          <div>
            <label className="eyebrow text-[10px] block mb-1">{isFr ? "Mouture" : "Grind"}</label>
            <Input
              className="font-telemetry text-base sm:text-sm"
              value={grindSetting}
              onChange={(e) => setGrindSetting(e.target.value)}
              placeholder="Ex. 42"
            />
          </div>
        </div>

        {/* Duration with -1s / +1s tactile steppers */}
        <div className="flex flex-col gap-1.5">
          <span className="eyebrow text-[10px]">{isFr ? "Durée d'extraction (s)" : "Brew time (s)"}</span>
          <div className="flex items-center gap-2">
            <Button variant="secondary" size="sm" onClick={() => adjustDuration(-1)} aria-label="-1s">
              <Minus className="w-4 h-4" />
            </Button>
            <Input
              type="number"
              min="0"
              step="0.5"
              inputMode="decimal"
              className="font-telemetry text-center text-lg font-semibold"
              value={durationS}
              onChange={(e) => setDurationS(e.target.value)}
            />
            <Button variant="secondary" size="sm" onClick={() => adjustDuration(1)} aria-label="+1s">
              <Plus className="w-4 h-4" />
            </Button>
          </div>
        </div>

        {/* 3-button express taste diagnosis */}
        <div className="flex flex-col gap-2">
          <span className="eyebrow text-[10px]">{isFr ? "Ressenti rapide" : "Quick taste"}</span>
          <div className="grid grid-cols-3 gap-2">
            {(
              [
                ["sour", isFr ? "Trop acide" : "Too sour"],
                ["balanced", isFr ? "Équilibré" : "Balanced"],
                ["bitter", isFr ? "Trop amer" : "Too bitter"],
              ] as const
            ).map(([key, label]) => {
              const active = taste === key;
              return (
                <button
                  key={key}
                  type="button"
                  onClick={() => setTaste(key)}
                  className="min-h-10 rounded-full text-xs font-medium border cursor-pointer"
                  style={
                    active
                      ? {
                          backgroundColor: key === "balanced" ? "var(--accent-sage)" : "var(--accent-warm)",
                          color: "#FFFFFF",
                          borderColor: "transparent",
                        }
                      : {
                          backgroundColor: "var(--bg-canvas)",
                          color: "var(--text-secondary)",
                          borderColor: "var(--border-subtle)",
                        }
                  }
                >
                  {label}
                </button>
              );
            })}
          </div>
        </div>

        {/* Tactile rating pills */}
        <div className="flex flex-col gap-2">
          <div className="flex items-center justify-between">
            <span className="eyebrow text-[10px]">{isFr ? "Note" : "Rating"}</span>
            <span className="font-telemetry text-sm font-semibold" style={{ color: "var(--accent-warm)" }}>
              {rating.toFixed(1)} / 10
            </span>
          </div>
          <div className="grid grid-cols-7 gap-1.5">
            {quickRatings.map((r) => {
              const active = rating === r;
              return (
                <button
                  key={r}
                  type="button"
                  onClick={() => setRating(r)}
                  className="min-h-10 rounded-xl text-xs font-telemetry font-medium border cursor-pointer"
                  style={
                    active
                      ? {
                          backgroundColor: "var(--accent-primary)",
                          color: "var(--accent-primary-fg)",
                          borderColor: "var(--accent-primary)",
                        }
                      : {
                          backgroundColor: "var(--bg-canvas)",
                          color: "var(--text-secondary)",
                          borderColor: "var(--border-subtle)",
                        }
                  }
                >
                  {r}
                </button>
              );
            })}
          </div>
        </div>

        <Button
          size="lg"
          variant="warm"
          disabled={saveMutation.isPending}
          onClick={() => void handleSave()}
          className="w-full"
        >
          <Zap className="w-4 h-4" />
          {saveMutation.isPending
            ? isFr
              ? "Enregistrement..."
              : "Saving..."
            : isFr
              ? "Enregistrer en 1 clic"
              : "Save express shot"}
        </Button>
      </div>
    </Modal>
  );
}
