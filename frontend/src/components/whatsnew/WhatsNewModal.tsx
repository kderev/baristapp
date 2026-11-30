import { useEffect, useState } from "react";
import { createPortal } from "react-dom";
import {
  ChevronDown,
  ChevronUp,
  Coffee,
  Droplet,
  Fingerprint,
  ShieldCheck,
  Sparkles,
  TrendingUp,
  X,
  Zap,
} from "lucide-react";
import {
  RELEASES,
  type ReleaseEntry,
  type ReleaseIconKey,
  type ReleaseTone,
} from "@/data/releases";
import { useI18n } from "@/i18n";
import { Button } from "@/components/ui/Primitives";

function ReleaseIcon({ name }: { name: ReleaseIconKey }) {
  const cls = "w-4 h-4";
  switch (name) {
    case "zap":
      return <Zap className={cls} />;
    case "fingerprint":
      return <Fingerprint className={cls} />;
    case "droplet":
      return <Droplet className={cls} />;
    case "trending":
      return <TrendingUp className={cls} />;
    case "shield":
      return <ShieldCheck className={cls} />;
    case "coffee":
      return <Coffee className={cls} />;
    default:
      return <Sparkles className={cls} />;
  }
}

function toneStyles(tone: ReleaseTone): { bg: string; color: string } {
  if (tone === "sage") {
    return { bg: "var(--accent-sage-soft)", color: "var(--accent-sage)" };
  }
  if (tone === "espresso") {
    return { bg: "var(--accent-primary-soft)", color: "var(--accent-primary)" };
  }
  return { bg: "var(--accent-warm-soft)", color: "var(--accent-warm)" };
}

function formatReleaseDate(isoDate: string, locale: "fr" | "en"): string {
  const d = new Date(`${isoDate}T12:00:00`);
  if (Number.isNaN(d.getTime())) return isoDate;
  return new Intl.DateTimeFormat(locale === "en" ? "en-US" : "fr-FR", {
    day: "numeric",
    month: "long",
    year: "numeric",
  }).format(d);
}

export function WhatsNewModal({
  open,
  onClose,
}: {
  open: boolean;
  onClose: () => void;
}) {
  const { locale } = useI18n();
  const lang: "fr" | "en" = locale === "en" ? "en" : "fr";
  const [showPrevious, setShowPrevious] = useState(false);

  useEffect(() => {
    if (!open) return;
    const prevOverflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onKeyDown);
    return () => {
      document.body.style.overflow = prevOverflow;
      window.removeEventListener("keydown", onKeyDown);
    };
  }, [open, onClose]);

  if (!open) return null;

  const latest: ReleaseEntry = RELEASES[0];
  const previous = RELEASES.slice(1);

  const modal = (
    <div
      role="dialog"
      aria-modal="true"
      aria-label={lang === "fr" ? `Nouveautés BaristApp v${latest.version}` : `What's new in BaristApp v${latest.version}`}
      className="fixed inset-0 z-[70] flex items-end sm:items-center justify-center p-0 sm:p-4 backdrop-blur-sm"
      style={{ backgroundColor: "rgba(18, 13, 10, 0.62)" }}
      onClick={onClose}
    >
      <div
        className="animate-enter w-full sm:max-w-lg max-h-[92dvh] flex flex-col rounded-t-3xl sm:rounded-3xl overflow-hidden border"
        style={{
          backgroundColor: "var(--bg-surface)",
          borderColor: "var(--border-subtle)",
          boxShadow: "var(--shadow-md)",
        }}
        onClick={(e) => e.stopPropagation()}
      >
        {/* Signature Roasted Espresso Editorial Header */}
        <div className="surface-hero px-6 pt-6 pb-6 relative overflow-hidden shrink-0">
          <svg
            aria-hidden="true"
            viewBox="0 0 220 220"
            className="pointer-events-none absolute -right-12 -top-12 w-52 h-52 opacity-[0.1]"
          >
            <circle cx="110" cy="110" r="88" fill="none" stroke="#DF9E64" strokeWidth="1.5" />
            <circle cx="110" cy="110" r="62" fill="none" stroke="#DF9E64" strokeWidth="1" strokeDasharray="4 6" />
          </svg>

          <div className="flex items-center justify-between gap-3 relative">
            <div className="flex flex-wrap items-center gap-2">
              <span
                className="inline-flex items-center gap-1.5 text-[11px] font-semibold px-2.5 py-0.5 rounded-full"
                style={{ backgroundColor: "rgba(223, 158, 100, 0.2)", color: "#F5CA9B" }}
              >
                <Sparkles className="w-3 h-3" />
                <span>{lang === "fr" ? "Nouveautés" : "What's new"}</span>
                <span className="opacity-60">·</span>
                <span className="font-telemetry">v{latest.version}</span>
              </span>
              <span className="text-[11px] text-[#FAF5EE]/65">
                {formatReleaseDate(latest.date, lang)}
              </span>
            </div>

            <button
              type="button"
              onClick={onClose}
              aria-label={lang === "fr" ? "Fermer" : "Close"}
              className="min-h-8 min-w-8 grid place-items-center rounded-full bg-white/10 hover:bg-white/20 text-[#FAF5EE] cursor-pointer"
            >
              <X className="w-4 h-4" />
            </button>
          </div>

          <h2 className="font-editorial text-2xl sm:text-[1.75rem] font-medium mt-3.5 leading-tight tracking-[-0.025em] relative">
            {latest.headline[lang]}
          </h2>
          <p className="text-xs sm:text-sm mt-2 leading-relaxed text-[#FAF5EE]/72 relative">
            {latest.subtitle[lang]}
          </p>
        </div>

        {/* Scrollable Highlights Body */}
        <div className="overflow-y-auto px-6 py-5 flex flex-col gap-4">
          <div className="flex flex-col gap-4">
            {latest.highlights.map((item) => {
              const colors = toneStyles(item.tone);
              return (
                <div key={item.title.en} className="flex items-start gap-3.5">
                  <div
                    className="w-9 h-9 rounded-2xl grid place-items-center shrink-0 mt-0.5"
                    style={{ backgroundColor: colors.bg, color: colors.color }}
                  >
                    <ReleaseIcon name={item.icon} />
                  </div>
                  <div className="min-w-0">
                    <div className="text-sm font-semibold leading-snug" style={{ color: "var(--text-primary)" }}>
                      {item.title[lang]}
                    </div>
                    <p className="text-xs mt-1 leading-relaxed" style={{ color: "var(--text-secondary)" }}>
                      {item.description[lang]}
                    </p>
                  </div>
                </div>
              );
            })}
          </div>

          {/* Collapsible previous releases */}
          {previous.length > 0 && (
            <div className="pt-3 border-t" style={{ borderColor: "var(--border-subtle)" }}>
              <button
                type="button"
                onClick={() => setShowPrevious((v) => !v)}
                className="w-full flex items-center justify-between py-1 text-xs font-medium cursor-pointer"
                style={{ color: "var(--text-muted)" }}
              >
                <span>
                  {lang === "fr" ? "Versions précédentes" : "Previous releases"}
                </span>
                {showPrevious ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
              </button>

              {showPrevious && (
                <div className="mt-3 flex flex-col gap-4">
                  {previous.map((rel) => (
                    <div
                      key={rel.version}
                      className="rounded-2xl p-4 border flex flex-col gap-2.5"
                      style={{ backgroundColor: "var(--bg-canvas)", borderColor: "var(--border-subtle)" }}
                    >
                      <div className="flex items-center justify-between gap-2">
                        <span className="font-telemetry text-xs font-semibold" style={{ color: "var(--accent-warm)" }}>
                          v{rel.version}
                        </span>
                        <span className="text-[11px]" style={{ color: "var(--text-muted)" }}>
                          {formatReleaseDate(rel.date, lang)}
                        </span>
                      </div>
                      <div className="font-editorial text-base font-medium">{rel.headline[lang]}</div>
                      <ul className="flex flex-col gap-1.5 text-xs" style={{ color: "var(--text-secondary)" }}>
                        {rel.highlights.map((h) => (
                          <li key={h.title.en} className="leading-relaxed">
                            <strong className="font-semibold" style={{ color: "var(--text-primary)" }}>
                              {h.title[lang]}
                            </strong>{" "}
                            — {h.description[lang]}
                          </li>
                        ))}
                      </ul>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>

        {/* Footer CTA */}
        <div
          className="px-6 py-4 border-t safe-bottom shrink-0"
          style={{ borderColor: "var(--border-subtle)", backgroundColor: "var(--bg-surface)" }}
        >
          <Button size="lg" variant="primary" onClick={onClose} className="w-full">
            {lang === "fr" ? "C'est parti" : "Continue"}
          </Button>
        </div>
      </div>
    </div>
  );

  return createPortal(modal, document.body);
}
