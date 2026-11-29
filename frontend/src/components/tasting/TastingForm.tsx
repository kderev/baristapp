import { useState } from "react";
import { Minus, Plus } from "lucide-react";
import type {
  AcidityQuality,
  BitternessQuality,
  MouthfeelType,
  TastingEvaluation,
} from "@/lib/types";
import { useI18n } from "@/i18n";
import { Field, Select, Textarea } from "@/components/ui/Primitives";
import { AromaWheel } from "./AromaWheel";

export const EMPTY_TASTING: TastingEvaluation = {
  overall_rating: null,
  acidity: null,
  acidity_quality: null,
  bitterness: null,
  bitterness_quality: null,
  sweetness: null,
  body: null,
  mouthfeel: null,
  astringency: null,
  balance: null,
  finish_length: null,
  intensity: null,
  tasting_notes: null,
  aromas: [],
};

function tapHaptic() {
  try {
    if (typeof navigator !== "undefined" && typeof navigator.vibrate === "function") {
      navigator.vibrate(8);
    }
  } catch {
    // Ignore on unsupported platforms
  }
}

function ScalePicker({
  label,
  value,
  onChange,
}: {
  label: string;
  value: number | null;
  onChange: (next: number | null) => void;
}) {
  return (
    <div className="flex flex-col gap-1.5">
      <div className="flex items-center justify-between">
        <span className="eyebrow text-[11px]" style={{ color: "var(--text-secondary)" }}>
          {label}
        </span>
        <span className="font-telemetry text-xs" style={{ color: "var(--text-muted)" }}>
          {value ?? "—"}/5
        </span>
      </div>
      <div className="grid grid-cols-5 gap-1.5">
        {[1, 2, 3, 4, 5].map((n) => {
          const active = value === n;
          return (
            <button
              key={n}
              type="button"
              onClick={() => {
                tapHaptic();
                onChange(active ? null : n);
              }}
              className="min-h-10 rounded-xl text-sm font-telemetry font-medium border cursor-pointer active:scale-95"
              style={{
                backgroundColor: active ? "var(--accent-primary)" : "var(--bg-canvas)",
                color: active ? "var(--accent-primary-fg)" : "var(--text-primary)",
                borderColor: active ? "var(--accent-primary)" : "var(--border-subtle)",
              }}
            >
              {n}
            </button>
          );
        })}
      </div>
    </div>
  );
}

export function TastingForm({
  value,
  onChange,
}: {
  value: TastingEvaluation;
  onChange: (next: TastingEvaluation) => void;
}) {
  const { locale, t } = useI18n();
  const isFr = locale !== "en";
  const [advanced, setAdvanced] = useState(false);

  const patch = (partial: Partial<TastingEvaluation>) => onChange({ ...value, ...partial });

  const activePreset =
    value.acidity_quality === "unpleasant_sharp"
      ? "sour"
      : value.bitterness_quality === "excessive_harsh"
        ? "bitter"
        : value.acidity_quality === "balanced" && value.bitterness_quality === "balanced"
          ? "balanced"
          : null;

  const applyExpressPreset = (preset: "sour" | "balanced" | "bitter") => {
    tapHaptic();
    if (preset === "sour") {
      patch({
        acidity: 5,
        acidity_quality: "unpleasant_sharp",
        bitterness: 2,
        bitterness_quality: "balanced",
        balance: 2,
        overall_rating: value.overall_rating ?? 6.5,
      });
    } else if (preset === "bitter") {
      patch({
        bitterness: 5,
        bitterness_quality: "excessive_harsh",
        acidity: 2,
        acidity_quality: "balanced",
        balance: 2,
        overall_rating: value.overall_rating ?? 6.5,
      });
    } else {
      patch({
        acidity: 3,
        acidity_quality: "balanced",
        bitterness: 3,
        bitterness_quality: "balanced",
        sweetness: 4,
        balance: 5,
        overall_rating: value.overall_rating ?? 8.5,
      });
    }
  };

  const adjustRating = (delta: number) => {
    tapHaptic();
    const base = value.overall_rating ?? 7.5;
    const next = Math.max(0, Math.min(10, Math.round((base + delta) * 2) / 2));
    patch({ overall_rating: next });
  };

  return (
    <div className="surface-card rounded-2xl p-5 sm:p-6 flex flex-col gap-5">
      <div className="flex items-center justify-between gap-3">
        <h3 className="font-editorial text-xl font-medium">{t("tasting.title")}</h3>
        <div
          className="inline-flex rounded-full p-1 border text-xs font-medium"
          style={{ backgroundColor: "var(--bg-canvas)", borderColor: "var(--border-subtle)" }}
        >
          <button
            type="button"
            onClick={() => setAdvanced(false)}
            className="px-3 py-1 rounded-full cursor-pointer"
            style={
              !advanced
                ? { backgroundColor: "var(--accent-primary)", color: "var(--accent-primary-fg)" }
                : { color: "var(--text-muted)" }
            }
          >
            {t("tasting.simpleMode")}
          </button>
          <button
            type="button"
            onClick={() => setAdvanced(true)}
            className="px-3 py-1 rounded-full cursor-pointer"
            style={
              advanced
                ? { backgroundColor: "var(--accent-primary)", color: "var(--accent-primary-fg)" }
                : { color: "var(--text-muted)" }
            }
          >
            {t("tasting.advancedMode")}
          </button>
        </div>
      </div>

      {/* Express 3-button taste diagnosis */}
      <div className="flex flex-col gap-2">
        <span className="eyebrow text-[10px]">
          {isFr ? "Diagnostic express (pré-remplit le conseil barista)" : "Express taste check"}
        </span>
        <div className="grid grid-cols-3 gap-2">
          {(
            [
              ["sour", isFr ? "Trop acide" : "Too sour", "var(--accent-warm)"],
              ["balanced", isFr ? "Équilibré" : "Balanced", "var(--accent-sage)"],
              ["bitter", isFr ? "Trop amer" : "Too bitter", "var(--danger)"],
            ] as const
          ).map(([key, label, activeBg]) => {
            const active = activePreset === key;
            return (
              <button
                key={key}
                type="button"
                onClick={() => applyExpressPreset(key)}
                className="min-h-10 rounded-full text-xs font-medium border cursor-pointer active:scale-[0.97]"
                style={
                  active
                    ? { backgroundColor: activeBg, color: "#FFFFFF", borderColor: "transparent" }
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

      {/* Tactile Interactive Rating Picker /10 */}
      <div className="flex flex-col gap-2.5">
        <div className="flex items-center justify-between gap-2">
          <label className="eyebrow text-[11px]" style={{ color: "var(--text-secondary)" }}>
            {t("tasting.overallRating")}
          </label>
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => adjustRating(-0.5)}
              aria-label="-0.5"
              className="w-7 h-7 rounded-full grid place-items-center border cursor-pointer hover:bg-[var(--bg-subtle)]"
              style={{ borderColor: "var(--border-subtle)", color: "var(--text-secondary)" }}
            >
              <Minus className="w-3.5 h-3.5" />
            </button>
            <span className="font-telemetry text-lg font-semibold min-w-20 text-center" style={{ color: "var(--accent-warm)" }}>
              {value.overall_rating !== null ? `${value.overall_rating.toFixed(1)} / 10` : "— / 10"}
            </span>
            <button
              type="button"
              onClick={() => adjustRating(0.5)}
              aria-label="+0.5"
              className="w-7 h-7 rounded-full grid place-items-center border cursor-pointer hover:bg-[var(--bg-subtle)]"
              style={{ borderColor: "var(--border-subtle)", color: "var(--text-secondary)" }}
            >
              <Plus className="w-3.5 h-3.5" />
            </button>
          </div>
        </div>

        <div className="grid grid-cols-5 sm:grid-cols-10 gap-1.5">
          {[1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map((n) => {
            const active = value.overall_rating != null && Math.floor(value.overall_rating) === n;
            const filled = value.overall_rating != null && n <= value.overall_rating;
            return (
              <button
                key={n}
                type="button"
                onClick={() => {
                  tapHaptic();
                  patch({ overall_rating: n });
                }}
                className="min-h-9 rounded-xl text-xs font-telemetry font-semibold border cursor-pointer active:scale-95"
                style={{
                  backgroundColor: active
                    ? "var(--accent-warm)"
                    : filled
                      ? "var(--accent-warm-soft)"
                      : "var(--bg-canvas)",
                  color: active ? "#FFFFFF" : filled ? "var(--accent-warm)" : "var(--text-muted)",
                  borderColor: active ? "var(--accent-warm)" : "var(--border-subtle)",
                }}
              >
                {n}
              </button>
            );
          })}
        </div>

        <input
          type="range"
          min={0}
          max={10}
          step={0.5}
          aria-label={t("tasting.overallRating")}
          value={value.overall_rating ?? 0}
          onChange={(e) => patch({ overall_rating: parseFloat(e.target.value) })}
          className="w-full accent-[var(--accent-warm)] h-1.5 cursor-pointer opacity-75"
        />
      </div>

      {/* Core Distinctions: Acidity, Bitterness, Sweetness, Balance */}
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <div className="flex flex-col gap-2">
          <ScalePicker label={t("tasting.acidity")} value={value.acidity} onChange={(v) => patch({ acidity: v })} />
          <Select
            aria-label={t("tasting.acidity")}
            value={value.acidity_quality ?? ""}
            onChange={(e) => patch({ acidity_quality: (e.target.value || null) as AcidityQuality | null })}
          >
            <option value="">{t("app.optional")}</option>
            <option value="pleasant_fruity">{t("tasting.acidityQualities.pleasant_fruity")}</option>
            <option value="balanced">{t("tasting.acidityQualities.balanced")}</option>
            <option value="unpleasant_sharp">{t("tasting.acidityQualities.unpleasant_sharp")}</option>
          </Select>
        </div>

        <div className="flex flex-col gap-2">
          <ScalePicker label={t("tasting.bitterness")} value={value.bitterness} onChange={(v) => patch({ bitterness: v })} />
          <Select
            aria-label={t("tasting.bitterness")}
            value={value.bitterness_quality ?? ""}
            onChange={(e) => patch({ bitterness_quality: (e.target.value || null) as BitternessQuality | null })}
          >
            <option value="">{t("app.optional")}</option>
            <option value="pleasant_cocoa">{t("tasting.bitternessQualities.pleasant_cocoa")}</option>
            <option value="balanced">{t("tasting.bitternessQualities.balanced")}</option>
            <option value="excessive_harsh">{t("tasting.bitternessQualities.excessive_harsh")}</option>
          </Select>
        </div>

        <ScalePicker label={t("tasting.sweetness")} value={value.sweetness} onChange={(v) => patch({ sweetness: v })} />
        <ScalePicker label={t("tasting.balance")} value={value.balance} onChange={(v) => patch({ balance: v })} />
      </div>

      {advanced && (
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 pt-3 border-t" style={{ borderColor: "var(--border-subtle)" }}>
          <div className="flex flex-col gap-2">
            <ScalePicker label={t("tasting.body")} value={value.body} onChange={(v) => patch({ body: v })} />
            <Select
              aria-label={t("tasting.mouthfeel")}
              value={value.mouthfeel ?? ""}
              onChange={(e) => patch({ mouthfeel: (e.target.value || null) as MouthfeelType | null })}
            >
              <option value="">{t("tasting.mouthfeel")}</option>
              <option value="watery">{t("tasting.mouthfeelTypes.watery")}</option>
              <option value="silky">{t("tasting.mouthfeelTypes.silky")}</option>
              <option value="creamy">{t("tasting.mouthfeelTypes.creamy")}</option>
              <option value="syrupy">{t("tasting.mouthfeelTypes.syrupy")}</option>
              <option value="astringent_dry">{t("tasting.mouthfeelTypes.astringent_dry")}</option>
            </Select>
          </div>
          <ScalePicker label={t("tasting.astringency")} value={value.astringency} onChange={(v) => patch({ astringency: v })} />
          <ScalePicker label={t("tasting.finishLength")} value={value.finish_length} onChange={(v) => patch({ finish_length: v })} />
          <ScalePicker label={t("tasting.intensity")} value={value.intensity} onChange={(v) => patch({ intensity: v })} />
        </div>
      )}

      {/* Interactive Aroma Wheel */}
      <div className="pt-3 border-t" style={{ borderColor: "var(--border-subtle)" }}>
        <AromaWheel value={value.aromas} onChange={(aromas) => patch({ aromas })} />
      </div>

      <Field label={t("tasting.notes")}>
        <Textarea
          value={value.tasting_notes ?? ""}
          onChange={(e) => patch({ tasting_notes: e.target.value || null })}
          placeholder="Ex. Notes de bergamote, finale douce..."
        />
      </Field>
    </div>
  );
}
