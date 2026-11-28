import { useState } from "react";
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
        <span className="text-xs font-semibold uppercase tracking-wide" style={{ color: "var(--text-secondary)" }}>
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
              onClick={() => onChange(active ? null : n)}
              className="min-h-10 rounded-xl text-sm font-telemetry font-medium border cursor-pointer"
              style={{
                backgroundColor: active ? "var(--accent-primary)" : "var(--bg-subtle)",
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
  const { t } = useI18n();
  const [advanced, setAdvanced] = useState(false);

  const patch = (partial: Partial<TastingEvaluation>) => onChange({ ...value, ...partial });

  return (
    <div className="surface-card rounded-2xl p-5 flex flex-col gap-5">
      <div className="flex items-center justify-between gap-3">
        <h3 className="font-editorial text-lg font-semibold">{t("tasting.title")}</h3>
        <div
          className="inline-flex rounded-xl p-1 border text-xs font-medium"
          style={{ backgroundColor: "var(--bg-subtle)", borderColor: "var(--border-subtle)" }}
        >
          <button
            type="button"
            onClick={() => setAdvanced(false)}
            className="px-3 py-1 rounded-lg cursor-pointer"
            style={!advanced ? { backgroundColor: "var(--bg-surface)", color: "var(--text-primary)" } : { color: "var(--text-muted)" }}
          >
            {t("tasting.simpleMode")}
          </button>
          <button
            type="button"
            onClick={() => setAdvanced(true)}
            className="px-3 py-1 rounded-lg cursor-pointer"
            style={advanced ? { backgroundColor: "var(--bg-surface)", color: "var(--text-primary)" } : { color: "var(--text-muted)" }}
          >
            {t("tasting.advancedMode")}
          </button>
        </div>
      </div>

      {/* Overall Rating /10 */}
      <div className="flex flex-col gap-2">
        <div className="flex items-baseline justify-between">
          <label className="text-xs font-semibold uppercase tracking-wide" style={{ color: "var(--text-secondary)" }}>
            {t("tasting.overallRating")}
          </label>
          <span className="font-telemetry text-lg font-semibold" style={{ color: "var(--accent-warm)" }}>
            {value.overall_rating !== null ? `${value.overall_rating.toFixed(1)} / 10` : "— / 10"}
          </span>
        </div>
        <input
          type="range"
          min={0}
          max={10}
          step={0.5}
          value={value.overall_rating ?? 0}
          onChange={(e) => patch({ overall_rating: parseFloat(e.target.value) })}
          className="w-full accent-[var(--accent-warm)] h-2 cursor-pointer"
        />
      </div>

      {/* Core Distinctions: Acidity, Bitterness, Sweetness, Body */}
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
