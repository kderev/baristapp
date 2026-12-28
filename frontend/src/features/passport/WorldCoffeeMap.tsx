import { countLabel } from "@/lib/plural";
import { useState } from "react";
import { Star } from "lucide-react";

export interface MapCountryPoint {
  code: string;
  name: string;
  flag: string;
  continent: "africa" | "latin_america" | "asia_pacific";
  continent_label: string;
  lat: number;
  lon: number;
  status: "tasted" | "undiscovered";
  extraction_count: number;
  coffees_count: number;
  avg_rating: number | null;
  avg_cup_cost: number | null;
  first_tasted_at: string | null;
}

const VIEWBOXES: Record<string, string> = {
  all: "0 60 1000 410",
  latin_america: "145 145 280 250",
  africa: "460 145 220 220",
  asia_pacific: "640 130 330 230",
};

function project(lon: number, lat: number): { x: number; y: number } {
  const x = ((lon + 180) / 360) * 1000;
  const y = ((90 - lat) / 180) * 500;
  return { x, y };
}

export function WorldCoffeeMap({
  countries,
  isFr,
  onSelectCountry,
}: {
  countries: MapCountryPoint[];
  isFr: boolean;
  onSelectCountry: (code: string) => void;
}) {
  const [region, setRegion] = useState<"all" | "latin_america" | "africa" | "asia_pacific">("all");
  const [hovered, setHovered] = useState<MapCountryPoint | null>(null);

  const visibleCountries =
    region === "all" ? countries : countries.filter((c) => c.continent === region);

  const cancerY = project(0, 23.4).y;
  const equatorY = project(0, 0).y;
  const capricornY = project(0, -23.4).y;

  const pinScale = region === "all" ? 1 : 0.65;

  return (
    <div className="surface-card rounded-3xl overflow-hidden flex flex-col">
      {/* Region Zoom Controls + Legend */}
      <div
        className="px-4 sm:px-6 py-3.5 border-b flex flex-wrap items-center justify-between gap-3"
        style={{ borderColor: "var(--border-subtle)" }}
      >
        <div className="flex flex-wrap gap-1.5">
          {(
            [
              ["all", isFr ? "Monde" : "World"],
              ["latin_america", isFr ? "Amérique latine" : "Latin America"],
              ["africa", isFr ? "Afrique & Yémen" : "Africa & Yemen"],
              ["asia_pacific", isFr ? "Asie & Pacifique" : "Asia & Pacific"],
            ] as const
          ).map(([key, label]) => (
            <button
              key={key}
              type="button"
              onClick={() => setRegion(key)}
              className="px-3 py-1 rounded-full text-xs font-medium border cursor-pointer"
              style={{
                backgroundColor: region === key ? "var(--accent-primary)" : "var(--bg-subtle)",
                color: region === key ? "var(--accent-primary-fg)" : "var(--text-secondary)",
                borderColor: region === key ? "var(--accent-primary)" : "var(--border-subtle)",
              }}
            >
              {label}
            </button>
          ))}
        </div>

        <div className="flex items-center gap-4 text-xs" style={{ color: "var(--text-secondary)" }}>
          <span className="inline-flex items-center gap-1.5">
            <span className="w-3 h-3 rounded-full" style={{ backgroundColor: "var(--accent-warm)" }} />
            {isFr ? "Dégusté" : "Tasted"}
          </span>
          <span className="inline-flex items-center gap-1.5">
            <span
              className="w-3 h-3 rounded-full border-2"
              style={{ borderColor: "var(--accent-sage)", backgroundColor: "var(--bg-surface)" }}
            />
            {isFr ? "À découvrir" : "To discover"}
          </span>
        </div>
      </div>

      {/* Interactive SVG World Coffee Belt Map */}
      <div
        className="relative w-full overflow-hidden"
        style={{ backgroundColor: "var(--bg-subtle)" }}
      >
        <svg
          viewBox={VIEWBOXES[region]}
          className="w-full h-auto block select-none"
          role="img"
          aria-label={isFr ? "Carte interactive des pays producteurs de café" : "Interactive world coffee origins map"}
        >
          {/* Coffee Belt Subtle Highlight Band (23.4°N to 23.4°S) */}
          <rect
            x="0"
            y={cancerY}
            width="1000"
            height={capricornY - cancerY}
            fill="var(--accent-warm)"
            opacity="0.065"
          />
          <line
            x1="0"
            y1={cancerY}
            x2="1000"
            y2={cancerY}
            stroke="var(--accent-warm)"
            strokeWidth="0.6"
            strokeDasharray="4 5"
            opacity="0.35"
          />
          <line
            x1="0"
            y1={equatorY}
            x2="1000"
            y2={equatorY}
            stroke="var(--text-muted)"
            strokeWidth="0.5"
            strokeDasharray="2 6"
            opacity="0.3"
          />
          <line
            x1="0"
            y1={capricornY}
            x2="1000"
            y2={capricornY}
            stroke="var(--accent-warm)"
            strokeWidth="0.6"
            strokeDasharray="4 5"
            opacity="0.35"
          />

          {/* Stylized World Continents Silhouette Paths (Equirectangular 1000x500) */}
          <g fill="var(--bg-surface)" stroke="var(--border-strong)" strokeWidth="0.8">
            {/* North & Central America */}
            <path d="M85,90 L165,80 L250,95 L295,125 L265,160 L235,180 L215,195 L240,218 L262,226 L276,232 L265,238 L244,225 L210,206 L185,182 L152,152 L115,135 Z" />
            {/* Caribbean Islands */}
            <path d="M266,192 L292,194 L298,202 L274,202 Z" />
            {/* South America */}
            <path d="M276,232 L308,236 L345,256 L388,274 L392,304 L368,342 L338,386 L318,415 L302,402 L295,355 L278,312 L268,268 Z" />
            {/* Europe */}
            <path d="M465,105 L505,92 L560,92 L585,112 L565,142 L532,148 L508,154 L478,152 L462,132 Z" />
            {/* Africa */}
            <path d="M458,166 L508,158 L558,165 L592,190 L618,225 L605,275 L584,322 L556,356 L532,346 L518,302 L500,262 L464,242 L448,205 Z" />
            {/* Arabian Peninsula & Middle East */}
            <path d="M585,165 L635,165 L654,194 L628,216 L598,205 Z" />
            {/* Asia Mainland */}
            <path d="M585,95 L720,88 L850,104 L882,142 L852,182 L818,208 L792,228 L774,216 L755,196 L732,208 L715,232 L695,212 L674,192 L640,175 L590,152 Z" />
            {/* Maritime SE Asia (Indonesia / PNG) */}
            <path d="M768,242 L802,258 L835,264 L872,262 L912,266 L916,278 L882,276 L838,274 L795,268 L762,252 Z" />
            {/* Australia */}
            <path d="M812,302 L875,296 L918,322 L912,366 L872,374 L824,358 L804,330 Z" />
          </g>

          {/* Producing Country Interactive Pins */}
          {visibleCountries.map((c) => {
            const { x, y } = project(c.lon, c.lat);
            const isTasted = c.status === "tasted";
            const isHover = hovered?.code === c.code;
            const r = (isTasted ? 7.5 : 5.5) * pinScale * (isHover ? 1.25 : 1);

            return (
              <g
                key={c.code}
                transform={`translate(${x}, ${y})`}
                className="cursor-pointer"
                onClick={() => onSelectCountry(c.code)}
                onMouseEnter={() => setHovered(c)}
                onMouseLeave={() => setHovered(null)}
                role="button"
                tabIndex={0}
                aria-label={`${c.name} (${isTasted ? (isFr ? "dégusté" : "tasted") : isFr ? "à découvrir" : "undiscovered"})`}
                onKeyDown={(e) => {
                  if (e.key === "Enter" || e.key === " ") {
                    e.preventDefault();
                    onSelectCountry(c.code);
                  }
                }}
              >
                {isTasted && (
                  <circle
                    r={r * 1.75}
                    fill="var(--accent-warm)"
                    opacity="0.24"
                  />
                )}
                <circle
                  r={r}
                  fill={isTasted ? "var(--accent-warm)" : "var(--bg-surface)"}
                  stroke={isTasted ? "#FAF5EE" : "var(--accent-sage)"}
                  strokeWidth={1.6 * pinScale}
                />
                {region !== "all" && (
                  <text
                    y={r + 8 * pinScale}
                    textAnchor="middle"
                    fontSize={7.5 * pinScale}
                    fontWeight="600"
                    fill="var(--text-primary)"
                  >
                    {c.name}
                  </text>
                )}
              </g>
            );
          })}
        </svg>

        {/* Floating Info Bar (hovered or default hint) */}
        <div
          className="px-4 sm:px-6 py-2.5 border-t flex flex-wrap items-center justify-between gap-2 text-xs"
          style={{
            backgroundColor: "var(--bg-surface)",
            borderColor: "var(--border-subtle)",
          }}
        >
          {hovered ? (
            <>
              <div className="flex items-center gap-2 font-medium">
                <span className="text-base">{hovered.flag}</span>
                <span>{hovered.name}</span>
                <span style={{ color: "var(--text-muted)" }}>· {hovered.continent_label}</span>
              </div>
              <div className="flex items-center gap-3 font-telemetry">
                <span>
                  {countLabel(isFr, hovered.extraction_count, ["dégustation", "dégustations"], ["tasting", "tastings"])}
                </span>
                {hovered.avg_rating != null && (
                  <span className="inline-flex items-center gap-1" style={{ color: "var(--accent-warm)" }}>
                    <Star className="w-3 h-3 fill-current" />
                    {hovered.avg_rating}/10
                  </span>
                )}
              </div>
            </>
          ) : (
            <span style={{ color: "var(--text-muted)" }}>
              {isFr
                ? "Touchez ou cliquez sur un pays producteur de la ceinture du café pour ouvrir sa fiche complète."
                : "Tap or click any producing country along the coffee belt to inspect its full origin guide."}
            </span>
          )}
        </div>
      </div>
    </div>
  );
}
