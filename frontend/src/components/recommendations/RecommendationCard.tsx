import { useId, useState } from "react";
import { CheckCircle2, ChevronDown, Sliders } from "lucide-react";
import type { BaristaRecommendation } from "@/lib/types";
import { useI18n } from "@/i18n";
import { Card } from "@/components/ui/Primitives";

export function RecommendationCard({
  recommendation,
  title,
  compact = false,
}: {
  recommendation: BaristaRecommendation;
  title?: string;
  compact?: boolean;
}) {
  const { locale, t } = useI18n();
  const [expanded, setExpanded] = useState(false);
  const detailsId = useId();
  // The engine writes figures with a dot; French readers expect a comma.
  const localise = (text: string) => (locale === "en" ? text : text.replace(/(\d)\.(\d)/g, "$1,$2"));
  const action = localise(recommendation.action);
  const target = recommendation.next_target ? localise(recommendation.next_target) : recommendation.next_target;
  const targetIndex = target ? action.indexOf(target) : -1;

  const accentColor =
    recommendation.variable_to_change === "keep_recipe" ? "var(--accent-sage)" : "var(--accent-warm)";

  return (
    <Card className="flex min-w-0 flex-col gap-4 [overflow-wrap:anywhere]">
      <div className="flex items-center gap-2 text-sm font-semibold" style={{ color: accentColor }}>
        {recommendation.variable_to_change === "keep_recipe" ? (
          <CheckCircle2 className="w-4 h-4 shrink-0" />
        ) : (
          <Sliders className="w-4 h-4 shrink-0" />
        )}
        <h2>{title ?? t("recommendations.title")}</h2>
      </div>

      {/* The advice itself is the only prominent text of the card */}
      <div className="text-lg font-medium leading-relaxed max-w-prose">
        {target && (
          <div className="eyebrow mb-0.5">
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
      </div>

      {recommendation.context_note && (
        <p className="text-sm leading-relaxed" style={{ color: "var(--text-secondary)" }}>
          {recommendation.context_note}
        </p>
      )}

      <p className="text-sm max-w-prose" style={{ color: "var(--text-secondary)" }}>
        {recommendation.why}
      </p>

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
          <dl className="grid grid-cols-1 sm:grid-cols-2 gap-x-8 gap-y-4 text-sm pt-4 border-t border-[var(--border-subtle)]">
            {[
              { label: t("recommendations.observed"), value: recommendation.observed },
              { label: t("recommendations.expectedResult"), value: recommendation.expected_result },
              { label: t("recommendations.howToEvaluate"), value: recommendation.how_to_evaluate },
            ].map((row) => (
              <div key={row.label}>
                <dt className="eyebrow mb-0.5">{row.label}</dt>
                <dd>{row.value}</dd>
              </div>
            ))}
            {recommendation.keep_constant.length > 0 && (
              <div>
                <dt className="eyebrow mb-0.5">{t("recommendations.keepConstant")}</dt>
                <dd>
                  <ul>
                    {recommendation.keep_constant.map((item) => (
                      <li key={item}>{item}</li>
                    ))}
                  </ul>
                </dd>
              </div>
            )}
            {recommendation.missing_info.length > 0 && (
              <div>
                <dt className="eyebrow mb-0.5">{t("recommendations.missingInfo")}</dt>
                <dd>{recommendation.missing_info.join(", ")}</dd>
              </div>
            )}
            <div>
              <dt className="eyebrow mb-0.5">{t("recommendations.engineDeterministic")}</dt>
              <dd>{t(`recommendations.confidence.${recommendation.confidence}`)}</dd>
            </div>
          </dl>
        )}
      </div>
    </Card>
  );
}
