import { Minus, Plus } from "lucide-react";
import { useI18n } from "@/i18n";

export function tapHaptic() {
  try {
    navigator.vibrate?.(8);
  } catch {
    // Haptics may be disabled by the browser.
  }
}

export function RatingPicker({
  value,
  onChange,
}: {
  value: number | null;
  onChange: (next: number) => void;
}) {
  const { t } = useI18n();
  const adjust = (delta: number) => {
    tapHaptic();
    onChange(Math.max(0, Math.min(10, Math.round(((value ?? 7.5) + delta) * 2) / 2)));
  };
  const stepClass = "size-10 rounded-full grid place-items-center border border-[var(--border-subtle)] cursor-pointer active:scale-95 disabled:opacity-40 disabled:cursor-default";

  return (
    <div className="flex flex-col gap-2">
      <div className="flex items-center justify-between gap-2">
        <span className="eyebrow text-[11px]">{t("tasting.overallRating")}</span>
        <div className="flex items-center gap-1">
          <button type="button" onClick={() => adjust(-0.5)} aria-label={t("tasting.decreaseRating")}
            disabled={value === 0} className={stepClass}>
            <Minus className="size-4" />
          </button>
          <output className="font-telemetry text-base font-semibold min-w-22 text-center" aria-live="polite">
            {value === null ? "—" : value.toFixed(1)} / 10
          </output>
          <button type="button" onClick={() => adjust(0.5)} aria-label={t("tasting.increaseRating")}
            disabled={value === 10} className={stepClass}>
            <Plus className="size-4" />
          </button>
        </div>
      </div>
      <div className="grid grid-cols-5 sm:grid-cols-10 gap-1.5">
        {[1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map((n) => {
          const active = value === n;
          const filled = value !== null && n <= value;
          return (
            <button
              key={n}
              type="button"
              aria-pressed={active}
              onClick={() => {
                tapHaptic();
                onChange(n);
              }}
              className="min-h-10 rounded-xl text-sm font-telemetry font-semibold border cursor-pointer active:scale-95"
              style={{
                backgroundColor: active ? "var(--accent-primary)" : filled ? "var(--accent-warm-soft)" : "var(--bg-canvas)",
                color: active ? "var(--accent-primary-fg)" : "var(--text-primary)",
                borderColor: active ? "var(--accent-primary)" : "var(--border-subtle)",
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
        aria-valuetext={value === null ? t("tasting.unrated") : undefined}
        value={value ?? 0}
        // An untouched slider already sits at zero, so tapping it there emits no change.
        onClick={(event) => {
          if (value === null) onChange(event.currentTarget.valueAsNumber);
        }}
        onKeyDown={(event) => {
          if (event.key === "Home" && value === null) onChange(0);
        }}
        onChange={(e) => onChange(e.target.valueAsNumber)}
        className="w-full accent-[var(--accent-warm)] h-6 cursor-pointer"
      />
    </div>
  );
}
