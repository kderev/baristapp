import {
  CartesianGrid,
  ComposedChart,
  Line,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { Extraction } from "@/lib/types";
import { useI18n } from "@/i18n";
import { Card } from "@/components/ui/Primitives";

export function CoffeeEvolutionChart({ extractions }: { extractions: Extraction[] }) {
  const { locale } = useI18n();
  const isFr = locale !== "en";

  const chronological = [...extractions]
    .reverse()
    .filter((e) => e.duration_s != null || e.tasting?.overall_rating != null)
    .slice(-16)
    .map((e, idx) => ({
      shot: `#${idx + 1}`,
      date: new Date(e.extracted_at).toLocaleDateString(isFr ? "fr-FR" : "en-US", {
        day: "2-digit",
        month: "2-digit",
      }),
      duration: e.duration_s,
      rating: e.tasting?.overall_rating ?? null,
      grind: e.grind_setting
        ? `${e.grind_setting}${e.grinder_unit_snapshot ? ` ${e.grinder_unit_snapshot}` : ""}`
        : "—",
    }));

  if (chronological.length < 2) return null;

  return (
    <Card className="flex flex-col gap-3">
      <div className="flex flex-wrap items-baseline justify-between gap-2">
        <div>
          <h2 className="font-editorial text-xl font-medium">
            {isFr ? "Évolution du dial-in" : "Dial-in evolution"}
          </h2>
          <p className="text-xs mt-0.5" style={{ color: "var(--text-muted)" }}>
            {isFr
              ? "Durée d'extraction (s) et note gustative (/10) au fil des tasses."
              : "Brew time (s) and taste rating (/10) across chronological shots."}
          </p>
        </div>
        <div className="flex items-center gap-3 text-[11px]" style={{ color: "var(--text-secondary)" }}>
          <span className="inline-flex items-center gap-1.5">
            <span className="w-2.5 h-0.5 rounded-full" style={{ backgroundColor: "var(--accent-warm)" }} />
            {isFr ? "Note /10" : "Rating /10"}
          </span>
          <span className="inline-flex items-center gap-1.5">
            <span className="w-2.5 h-0.5 rounded-full" style={{ backgroundColor: "var(--accent-sage)" }} />
            {isFr ? "Durée (s)" : "Time (s)"}
          </span>
        </div>
      </div>

      <div className="h-52 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <ComposedChart data={chronological} margin={{ top: 8, right: 8, left: -16, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="var(--border-subtle)" vertical={false} />
            <XAxis
              dataKey="shot"
              tick={{ fontSize: 11, fill: "var(--text-muted)" }}
              axisLine={false}
              tickLine={false}
            />
            <YAxis
              yAxisId="rating"
              domain={[0, 10]}
              tick={{ fontSize: 11, fill: "var(--text-muted)" }}
              axisLine={false}
              tickLine={false}
            />
            <YAxis
              yAxisId="duration"
              orientation="right"
              tick={{ fontSize: 11, fill: "var(--text-muted)" }}
              axisLine={false}
              tickLine={false}
            />
            <Tooltip
              contentStyle={{
                backgroundColor: "var(--bg-surface)",
                borderColor: "var(--border-strong)",
                color: "var(--text-primary)",
                borderRadius: "12px",
                fontSize: "12px",
              }}
              labelStyle={{ color: "var(--text-secondary)" }}
              itemStyle={{ color: "var(--text-primary)" }}
              formatter={(value: unknown, name: unknown, item: any) => {
                if (name === "rating")
                  return [
                    `${value}/10 (${isFr ? "mouture" : "grind"} ${item?.payload?.grind ?? "—"})`,
                    isFr ? "Note" : "Rating",
                  ];
                return [`${value} s`, isFr ? "Durée" : "Time"];
              }}
            />
            <Line
              yAxisId="rating"
              type="monotone"
              dataKey="rating"
              stroke="var(--accent-warm)"
              strokeWidth={2.5}
              dot={{ r: 3.5, fill: "var(--accent-warm)" }}
              connectNulls
            />
            <Line
              yAxisId="duration"
              type="monotone"
              dataKey="duration"
              stroke="var(--accent-sage)"
              strokeWidth={2}
              strokeDasharray="4 4"
              dot={{ r: 3, fill: "var(--accent-sage)" }}
              connectNulls
            />
          </ComposedChart>
        </ResponsiveContainer>
      </div>
    </Card>
  );
}
