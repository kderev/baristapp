import { useId, useState } from "react";
import { CheckCircle2, ChevronDown, Compass, Info, Lock, Sliders } from "lucide-react";
import type { BaristaRecommendation } from "@/lib/types";
import { useI18n } from "@/i18n";
import { Badge, Card } from "@/components/ui/Primitives";

export function RecommendationCard({
  recommendation,
  title,
  compact = false,
}: {
  recommendation: BaristaRecommendation;
  title?: string;
  compact?: boolean;
}) {
  const { t } = useI18n();
  const [expanded, setExpanded] = useState(false);
  const detailsId = useId();
  const { action, next_target: target } = recommendation;
  const targetIndex = target ? action.indexOf(target) : -1;

  const tone =
    recommendation.variable_to_change === "keep_recipe"
      ? "olive"
      : recommendation.variable_to_change === "log_tasting"
        ? "neutral"
        : "warm";

  const accentColor = tone === "olive" ? "var(--accent-sage)" : "var(--accent-warm)";

  return (
    <Card className="flex min-w-0 flex-col gap-4 [overflow-wrap:anywhere]">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          {recommendation.variable_to_change === "keep_recipe" ? (
            <CheckCircle2 className="w-4 h-4 shrink-0" style={{ color: accentColor }} />
          ) : (
            <Sliders className="w-4 h-4 shrink-0" style={{ color: accentColor }} />
          )}
          <span className="eyebrow" style={{ color: accentColor }}>
            {title ?? t("recommendations.title")}
          </span>
          <span className="text-[11px] hidden sm:inline" style={{ color: "var(--text-muted)" }}>
            · {t("recommendations.engineDeterministic")}
          </span>
        </div>

        <div className="flex flex-wrap items-center gap-1.5">
          <Badge tone={tone}>{t(`recommendations.variables.${recommendation.variable_to_change}`)}</Badge>
          <Badge tone="neutral">
            {t(`recommendations.confidence.${recommendation.confidence}`)}
          </Badge>
        </div>
      </div>

      {/* Editorial left-ruled actionable guidance (no nested inner box!) */}
      <blockquote
        className="pl-4 py-0.5 text-[15px] sm:text-base font-medium leading-relaxed"
        style={{
          borderLeft: `2.5px solid ${accentColor}`,
          color: "var(--text-primary)",
        }}
      >
        {target && (
          <div className="eyebrow text-[10px] mb-1" style={{ color: "var(--text-secondary)" }}>
            {t("recommendations.target")}
          </div>
        )}
        {target && targetIndex >= 0 ? (
          <>
            {action.slice(0, targetIndex)}
            <strong className="font-telemetry">{target}</strong>
            {action.slice(targetIndex + target.length)}
          </>
        ) : (
          <>
            {target && <strong className="block font-telemetry">{target}</strong>}
            {action}
          </>
        )}
      </blockquote>

      {recommendation.context_note && (
        <p className="text-sm leading-relaxed" style={{ color: "var(--text-secondary)" }}>
          {recommendation.context_note}
        </p>
      )}

      {/* Structured explanation */}
      <div
        className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs leading-relaxed pt-1"
      >
        <div>
          <div className="eyebrow text-[10px] mb-1">{t("recommendations.observed")}</div>
          <p style={{ color: "var(--text-secondary)" }}>{recommendation.observed}</p>
        </div>
        <div>
          <div className="eyebrow text-[10px] mb-1">{t("recommendations.why")}</div>
          <p style={{ color: "var(--text-secondary)" }}>{recommendation.why}</p>
        </div>
      </div>

      {compact && (
        <button
          type="button"
          className="inline-flex min-h-10 items-center gap-1.5 self-start text-sm font-medium cursor-pointer hover:underline"
          style={{ color: "var(--accent-primary)" }}
          aria-expanded={expanded}
          aria-controls={detailsId}
          onClick={() => setExpanded((open) => !open)}
        >
          {t(expanded ? "recommendations.hideDetails" : "recommendations.showDetails")}
          <ChevronDown aria-hidden className={expanded ? "size-4 rotate-180" : "size-4"} />
        </button>
      )}
      <div id={detailsId} hidden={compact && !expanded}>
        {(!compact || expanded) && (
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs leading-relaxed">
            <div>
              <div className="eyebrow text-[10px] mb-1 flex items-center gap-1">
                <Compass className="w-3 h-3" />
                {t("recommendations.expectedResult")}
              </div>
              <p style={{ color: "var(--text-secondary)" }}>{recommendation.expected_result}</p>
            </div>
            <div>
              <div className="eyebrow text-[10px] mb-1">{t("recommendations.howToEvaluate")}</div>
              <p style={{ color: "var(--text-secondary)" }}>{recommendation.how_to_evaluate}</p>
            </div>
          </div>
        )}
      </div>

      {/* Keep constant strip */}
      {recommendation.keep_constant.length > 0 && (
        <div
          className="flex flex-wrap items-center gap-1.5 pt-3 border-t"
          style={{ borderColor: "var(--border-subtle)" }}
        >
          <span
            className="inline-flex items-center gap-1 text-[11px] font-medium mr-1"
            style={{ color: "var(--text-muted)" }}
          >
            <Lock className="w-3 h-3" />
            {t("recommendations.keepConstant")}:
          </span>
          {recommendation.keep_constant.map((item) => (
            <Badge key={item} tone="neutral">
              {item}
            </Badge>
          ))}
        </div>
      )}

      {recommendation.missing_info.length > 0 && (
        <div className="flex items-start gap-1.5 text-[11px]" style={{ color: "var(--text-muted)" }}>
          <Info className="w-3.5 h-3.5 shrink-0 mt-0.5" />
          <span>
            {t("recommendations.missingInfo")}: {recommendation.missing_info.join(", ")}
          </span>
        </div>
      )}
    </Card>
  );
}
