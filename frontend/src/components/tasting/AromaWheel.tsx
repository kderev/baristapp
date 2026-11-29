import { useState } from "react";
import type { AromaCategory, TastingAroma } from "@/lib/types";
import { useI18n } from "@/i18n";

interface AromaFamilyDef {
  category: AromaCategory;
  color: string;
  descriptorsFr: string[];
  descriptorsEn: string[];
}

// Original BaristApp 12-family specialty coffee aroma taxonomy (non-trademarked)
const AROMA_FAMILIES: AromaFamilyDef[] = [
  { category: "citrus", color: "#D48834", descriptorsFr: ["Citron", "Bergamote", "Orange", "Pamplemousse", "Mandarine"], descriptorsEn: ["Lemon", "Bergamot", "Orange", "Grapefruit", "Mandarin"] },
  { category: "red_fruits", color: "#B8474A", descriptorsFr: ["Fraise", "Framboise", "Cerise", "Cassis", "Groseille"], descriptorsEn: ["Strawberry", "Raspberry", "Cherry", "Blackcurrant", "Redcurrant"] },
  { category: "tropical_fruits", color: "#C99A3B", descriptorsFr: ["Mangue", "Fruit de la passion", "Ananas", "Litchi"], descriptorsEn: ["Mango", "Passionfruit", "Pineapple", "Lychee"] },
  { category: "stone_fruits", color: "#CC7452", descriptorsFr: ["Pêche", "Abricot", "Prune", "Nectarine"], descriptorsEn: ["Peach", "Apricot", "Plum", "Nectarine"] },
  { category: "floral", color: "#9C6D8E", descriptorsFr: ["Jasmin", "Fleur d'oranger", "Rose", "Camomille"], descriptorsEn: ["Jasmine", "Orange blossom", "Rose", "Chamomile"] },
  { category: "chocolate", color: "#5E3A28", descriptorsFr: ["Cacao", "Chocolat noir", "Chocolat au lait", "Praliné"], descriptorsEn: ["Cocoa", "Dark chocolate", "Milk chocolate", "Praline"] },
  { category: "nutty", color: "#8F6744", descriptorsFr: ["Noisette", "Amande", "Noix", "Cacahuète"], descriptorsEn: ["Hazelnut", "Almond", "Walnut", "Peanut"] },
  { category: "caramel", color: "#B0723A", descriptorsFr: ["Caramel", "Miel", "Sucre brun", "Sirop d'érable"], descriptorsEn: ["Caramel", "Honey", "Brown sugar", "Maple syrup"] },
  { category: "spices", color: "#9E4F34", descriptorsFr: ["Cannelle", "Cardamome", "Clou de girofle", "Poivre doux"], descriptorsEn: ["Cinnamon", "Cardamom", "Clove", "Sweet pepper"] },
  { category: "fermented", color: "#7D4E6D", descriptorsFr: ["Vineux", "Rhum", "Cidre", "Fruits confits"], descriptorsEn: ["Winey", "Rum", "Cider", "Candied fruit"] },
  { category: "vegetal", color: "#5C7850", descriptorsFr: ["Thé noir", "Thé vert", "Herbacé", "Menthe"], descriptorsEn: ["Black tea", "Green tea", "Herbal", "Mint"] },
  { category: "roasted", color: "#4A3A32", descriptorsFr: ["Grillé", "Fumé", "Pain toasté", "Malt"], descriptorsEn: ["Roasted", "Smoky", "Toasted bread", "Malt"] },
];

function polarToCartesian(cx: number, cy: number, r: number, angleDeg: number) {
  const rad = ((angleDeg - 90) * Math.PI) / 180;
  return { x: cx + r * Math.cos(rad), y: cy + r * Math.sin(rad) };
}

function wedgePath(cx: number, cy: number, innerR: number, outerR: number, startAngle: number, endAngle: number) {
  const startOuter = polarToCartesian(cx, cy, outerR, endAngle);
  const endOuter = polarToCartesian(cx, cy, outerR, startAngle);
  const startInner = polarToCartesian(cx, cy, innerR, endAngle);
  const endInner = polarToCartesian(cx, cy, innerR, startAngle);
  const largeArc = endAngle - startAngle <= 180 ? "0" : "1";
  return [
    `M ${startOuter.x} ${startOuter.y}`,
    `A ${outerR} ${outerR} 0 ${largeArc} 0 ${endOuter.x} ${endOuter.y}`,
    `L ${endInner.x} ${endInner.y}`,
    `A ${innerR} ${innerR} 0 ${largeArc} 1 ${startInner.x} ${startInner.y}`,
    "Z",
  ].join(" ");
}

export function AromaWheel({
  value,
  onChange,
}: {
  value: TastingAroma[];
  onChange: (next: TastingAroma[]) => void;
}) {
  const { locale, t } = useI18n();
  const [selectedFamily, setSelectedFamily] = useState<AromaCategory>("citrus");

  const activeDef = AROMA_FAMILIES.find((f) => f.category === selectedFamily) ?? AROMA_FAMILIES[0];
  const descriptors = locale === "en" ? activeDef.descriptorsEn : activeDef.descriptorsFr;

  const findSelected = (category: AromaCategory, descriptor: string) =>
    value.find((item) => item.category === category && item.descriptor === descriptor);

  const toggleDescriptor = (category: AromaCategory, descriptor: string) => {
    const existing = findSelected(category, descriptor);
    if (existing) {
      onChange(value.filter((item) => !(item.category === category && item.descriptor === descriptor)));
    } else {
      onChange([...value, { category, descriptor, intensity: 2 }]);
    }
  };

  const setIntensity = (category: AromaCategory, descriptor: string, intensity: number) => {
    onChange(
      value.map((item) =>
        item.category === category && item.descriptor === descriptor ? { ...item, intensity } : item
      )
    );
  };

  const sliceAngle = 360 / AROMA_FAMILIES.length;

  return (
    <div className="flex flex-col gap-4">
      <div>
        <div className="text-xs font-semibold uppercase tracking-wide" style={{ color: "var(--text-secondary)" }}>
          {t("tasting.aromaWheel")}
        </div>
        <p className="text-xs mt-0.5" style={{ color: "var(--text-muted)" }}>
          {t("tasting.aromaHint")}
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-[220px_1fr] gap-5 items-center">
        {/* Interactive Original Radial Wheel SVG */}
        <div className="flex justify-center">
          <svg viewBox="0 0 240 240" className="w-52 h-52 select-none" role="img" aria-label={t("tasting.aromaWheel")}>
            {AROMA_FAMILIES.map((fam, idx) => {
              const start = idx * sliceAngle + 1.2;
              const end = (idx + 1) * sliceAngle - 1.2;
              const isSelected = fam.category === selectedFamily;
              const countInFamily = value.filter((a) => a.category === fam.category).length;
              const outerR = isSelected ? 112 : 104;
              const midPos = polarToCartesian(120, 120, 76, (start + end) / 2);

              return (
                <g
                  key={fam.category}
                  onClick={() => setSelectedFamily(fam.category)}
                  className="cursor-pointer"
                  role="button"
                  tabIndex={0}
                  aria-label={t(`tasting.aromaCategories.${fam.category}`)}
                  onKeyDown={(e) => {
                    if (e.key === "Enter" || e.key === " ") {
                      e.preventDefault();
                      setSelectedFamily(fam.category);
                    }
                  }}
                >
                  <path
                    d={wedgePath(120, 120, 44, outerR, start, end)}
                    fill={fam.color}
                    fillOpacity={isSelected ? 0.96 : countInFamily > 0 ? 0.82 : 0.48}
                    stroke="var(--bg-surface)"
                    strokeWidth="2.2"
                    style={{ transition: "all 180ms cubic-bezier(0.22, 1, 0.36, 1)" }}
                  />
                  {countInFamily > 0 && (
                    <circle cx={midPos.x} cy={midPos.y} r="9.5" fill="#FFFFFF" fillOpacity="0.94" />
                  )}
                  {countInFamily > 0 && (
                    <text
                      x={midPos.x}
                      y={midPos.y + 3.5}
                      textAnchor="middle"
                      fontSize="10"
                      fontWeight="700"
                      fill="#1A130F"
                    >
                      {countInFamily}
                    </text>
                  )}
                </g>
              );
            })}
            <circle cx="120" cy="120" r="40" fill="var(--bg-surface)" />
            <text
              x="120"
              y="117"
              textAnchor="middle"
              fontSize="10"
              fontWeight="600"
              fill="var(--text-primary)"
            >
              {t(`tasting.aromaCategories.${selectedFamily}`)}
            </text>
            <text
              x="120"
              y="132"
              textAnchor="middle"
              fontSize="9"
              fill="var(--text-muted)"
            >
              {value.length} sel.
            </text>
          </svg>
        </div>

        {/* Descriptors for selected family + intensity selector */}
        <div className="flex flex-col gap-3">
          <div className="flex flex-wrap gap-1.5">
            {AROMA_FAMILIES.map((fam) => {
              const active = fam.category === selectedFamily;
              return (
                <button
                  key={fam.category}
                  type="button"
                  onClick={() => setSelectedFamily(fam.category)}
                  className="min-h-8 px-3 py-1 rounded-full text-xs font-medium border cursor-pointer active:scale-95"
                  style={{
                    backgroundColor: active ? fam.color : "var(--bg-canvas)",
                    color: active ? "#FFFFFF" : "var(--text-secondary)",
                    borderColor: active ? fam.color : "var(--border-subtle)",
                  }}
                >
                  {t(`tasting.aromaCategories.${fam.category}`)}
                </button>
              );
            })}
          </div>

          <div className="flex flex-wrap gap-2 pt-1">
            {descriptors.map((desc) => {
              const selected = findSelected(selectedFamily, desc);
              return (
                <div
                  key={desc}
                  className="inline-flex items-center rounded-full border overflow-hidden"
                  style={{
                    borderColor: selected ? activeDef.color : "var(--border-subtle)",
                    backgroundColor: selected ? "var(--bg-surface)" : "var(--bg-canvas)",
                  }}
                >
                  <button
                    type="button"
                    onClick={() => toggleDescriptor(selectedFamily, desc)}
                    className="min-h-9 px-3.5 py-1.5 text-xs font-medium cursor-pointer active:scale-95"
                    style={{ color: selected ? "var(--text-primary)" : "var(--text-secondary)" }}
                  >
                    {desc}
                  </button>
                  {selected && (
                    <div className="flex items-center gap-0.5 pr-2 pl-1 border-l" style={{ borderColor: "var(--border-subtle)" }}>
                      {[1, 2, 3].map((lvl) => (
                        <button
                          key={lvl}
                          type="button"
                          onClick={() => setIntensity(selectedFamily, desc, lvl)}
                          aria-label={`${desc} intensity ${lvl}`}
                          className="w-4 h-4 rounded-full cursor-pointer grid place-items-center"
                        >
                          <span
                            className="w-2 h-2 rounded-full"
                            style={{
                              backgroundColor: lvl <= selected.intensity ? activeDef.color : "var(--border-strong)",
                            }}
                          />
                        </button>
                      ))}
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      </div>

      {/* Summary pills of all selected aromas */}
      {value.length > 0 && (
        <div className="flex flex-wrap gap-1.5 pt-2 border-t" style={{ borderColor: "var(--border-subtle)" }}>
          {value.map((item) => (
            <button
              key={`${item.category}-${item.descriptor}`}
              type="button"
              onClick={() => toggleDescriptor(item.category, item.descriptor)}
              className="inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs border cursor-pointer"
              style={{
                backgroundColor: "var(--bg-subtle)",
                borderColor: "var(--border-strong)",
                color: "var(--text-primary)",
              }}
            >
              <span>{item.descriptor}</span>
              <span className="font-telemetry text-[10px]" style={{ color: "var(--text-muted)" }}>
                {"●".repeat(item.intensity)}
              </span>
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
