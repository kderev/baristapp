import { useI18n } from "@/i18n";

export function computeDaysSince(isoDate: string | null | undefined): number | null {
  if (!isoDate) return null;
  const parsed = new Date(`${isoDate}T00:00:00`);
  if (Number.isNaN(parsed.getTime())) return null;
  const diff = Math.floor((Date.now() - parsed.getTime()) / (1000 * 60 * 60 * 24));
  return diff >= 0 ? diff : null;
}

/**
 * Non-dogmatic degassing / freshness indicator based on days since roast.
 * Always informative — never asserts a single universal rule across roast styles.
 */
export function FreshnessBadge({
  days,
  variant = "surface",
}: {
  days: number | null | undefined;
  variant?: "surface" | "hero";
}) {
  const { locale } = useI18n();
  const isFr = locale !== "en";
  if (days == null || days < 0) return null;

  let phase: "fresh" | "peak" | "aged";
  let label: string;
  if (days <= 4) {
    phase = "fresh";
    label = isFr ? `J+${days} · Dégazage actif` : `D+${days} · Active degassing`;
  } else if (days <= 28) {
    phase = "peak";
    label = isFr ? `J+${days} · Fenêtre habituelle` : `D+${days} · Typical window`;
  } else {
    phase = "aged";
    label = isFr ? `J+${days} · Grain maturé` : `D+${days} · Matured roast`;
  }

  if (variant === "hero") {
    const colorMap = {
      fresh: { bg: "rgba(223, 158, 100, 0.22)", fg: "#F5CA9B", dot: "#DF9E64" },
      peak: { bg: "rgba(126, 169, 136, 0.22)", fg: "#B9DFC1", dot: "#7EA988" },
      aged: { bg: "rgba(255, 255, 255, 0.12)", fg: "rgba(247, 242, 234, 0.78)", dot: "#A99B8D" },
    }[phase];
    return (
      <span
        className="inline-flex items-center gap-1.5 font-telemetry text-[11px] px-2.5 py-0.5 rounded-full"
        style={{ backgroundColor: colorMap.bg, color: colorMap.fg }}
      >
        <span className="w-1.5 h-1.5 rounded-full" style={{ backgroundColor: colorMap.dot }} />
        {label}
      </span>
    );
  }

  const surfaceColors = {
    fresh: { bg: "var(--accent-warm-soft)", fg: "var(--accent-warm)" },
    peak: { bg: "var(--accent-sage-soft)", fg: "var(--accent-sage)" },
    aged: { bg: "var(--bg-subtle)", fg: "var(--text-secondary)" },
  }[phase];

  return (
    <span
      className="inline-flex items-center gap-1.5 font-telemetry text-[11px] font-medium px-2.5 py-0.5 rounded-full"
      style={{ backgroundColor: surfaceColors.bg, color: surfaceColors.fg }}
    >
      <span className="w-1.5 h-1.5 rounded-full" style={{ backgroundColor: surfaceColors.fg }} />
      {label}
    </span>
  );
}
