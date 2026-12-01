export function AcademyDiagram({ diagramKey, isFr }: { diagramKey: string; isFr: boolean }) {
  if (diagramKey === "cherry_anatomy") {
    return (
      <div
        className="rounded-2xl p-4 border"
        style={{ backgroundColor: "var(--bg-subtle)", borderColor: "var(--border-subtle)" }}
      >
        <div className="eyebrow mb-2">
          {isFr ? "Schéma — Anatomie de la cerise de café" : "Diagram — Coffee Cherry Anatomy"}
        </div>
        <svg viewBox="0 0 420 180" className="w-full h-auto max-w-md mx-auto block">
          {/* Outer skin */}
          <ellipse cx="145" cy="90" rx="74" ry="64" fill="#B54036" opacity="0.88" />
          {/* Pulp */}
          <ellipse cx="145" cy="90" rx="64" ry="54" fill="#DF9E64" opacity="0.9" />
          {/* Mucilage */}
          <ellipse cx="145" cy="90" rx="53" ry="44" fill="#F4EFE7" />
          {/* Parchment */}
          <ellipse cx="145" cy="90" rx="44" ry="36" fill="#C9A87C" />
          {/* Two flat-sided seeds */}
          <path d="M142 60 C118 60 112 120 142 120 Z" fill="#6D7F5D" />
          <path d="M148 60 C172 60 178 120 148 120 Z" fill="#5C6B4D" />

          {/* Callout lines & labels */}
          <g fontSize="11" fill="var(--text-primary)" fontWeight="500">
            <line x1="214" y1="54" x2="256" y2="30" stroke="var(--text-muted)" strokeWidth="1" />
            <text x="262" y="34">{isFr ? "1. Peau (Exocarpe)" : "1. Skin (Exocarp)"}</text>

            <line x1="205" y1="70" x2="256" y2="58" stroke="var(--text-muted)" strokeWidth="1" />
            <text x="262" y="62">{isFr ? "2. Pulpe (Mésocarpe)" : "2. Pulp (Mesocarp)"}</text>

            <line x1="196" y1="88" x2="256" y2="88" stroke="var(--text-muted)" strokeWidth="1" />
            <text x="262" y="92">{isFr ? "3. Mucilage (sucres)" : "3. Mucilage (sugars)"}</text>

            <line x1="186" y1="108" x2="256" y2="118" stroke="var(--text-muted)" strokeWidth="1" />
            <text x="262" y="122">{isFr ? "4. Parche (Endocarpe)" : "4. Parchment"}</text>

            <line x1="166" y1="112" x2="256" y2="148" stroke="var(--text-muted)" strokeWidth="1" />
            <text x="262" y="152">{isFr ? "5. Graine (grain vert)" : "5. Seed (green bean)"}</text>
          </g>
        </svg>
      </div>
    );
  }

  if (diagramKey === "grind_extraction") {
    return (
      <div
        className="rounded-2xl p-4 border"
        style={{ backgroundColor: "var(--bg-subtle)", borderColor: "var(--border-subtle)" }}
      >
        <div className="eyebrow mb-2">
          {isFr ? "Schéma — Finesse de mouture vs Extraction" : "Diagram — Grind Fineness vs. Extraction"}
        </div>
        <svg viewBox="0 0 420 165" className="w-full h-auto max-w-md mx-auto block">
          <line x1="40" y1="130" x2="395" y2="130" stroke="var(--text-muted)" strokeWidth="1.2" />
          <line x1="40" y1="130" x2="40" y2="20" stroke="var(--text-muted)" strokeWidth="1.2" />
          {/* Curve rising then dropping due to channeling */}
          <path
            d="M55 118 Q165 40 245 35 Q295 33 325 65 T380 112"
            fill="none"
            stroke="var(--accent-warm)"
            strokeWidth="3"
          />
          {/* Sweet spot marker */}
          <circle cx="245" cy="35" r="5" fill="var(--accent-sage)" />
          <text x="245" y="22" textAnchor="middle" fontSize="10" fontWeight="600" fill="var(--accent-sage)">
            {isFr ? "Zone d'équilibre" : "Sweet Spot"}
          </text>
          {/* Channeling drop zone */}
          <text x="345" y="60" textAnchor="middle" fontSize="10" fontWeight="600" fill="var(--danger)">
            {isFr ? "Channeling !" : "Channeling!"}
          </text>
          <text x="70" y="148" fontSize="10" fill="var(--text-secondary)">
            {isFr ? "← Plus grossier" : "← Coarser"}
          </text>
          <text x="360" y="148" textAnchor="end" fontSize="10" fill="var(--text-secondary)">
            {isFr ? "Plus fin →" : "Finer →"}
          </text>
        </svg>
      </div>
    );
  }

  if (diagramKey === "extraction_balance") {
    return (
      <div
        className="rounded-2xl p-4 border"
        style={{ backgroundColor: "var(--bg-subtle)", borderColor: "var(--border-subtle)" }}
      >
        <div className="eyebrow mb-2">
          {isFr ? "Schéma — Spectre d'équilibre gustatif" : "Diagram — Extraction Balance Spectrum"}
        </div>
        <div className="grid grid-cols-3 gap-2 text-center text-xs">
          <div className="rounded-xl p-3 border" style={{ backgroundColor: "var(--bg-surface)", borderColor: "var(--border-subtle)" }}>
            <div className="font-semibold" style={{ color: "var(--accent-warm)" }}>
              {isFr ? "Sous-extrait" : "Under-extracted"}
            </div>
            <div className="text-[11px] mt-1" style={{ color: "var(--text-secondary)" }}>
              {isFr ? "Acide piquant, court, salé" : "Sharp sour, hollow, salty"}
            </div>
          </div>
          <div className="rounded-xl p-3 border" style={{ backgroundColor: "var(--accent-sage-soft)", borderColor: "var(--accent-sage)" }}>
            <div className="font-semibold" style={{ color: "var(--accent-sage)" }}>
              {isFr ? "Équilibré" : "Balanced"}
            </div>
            <div className="text-[11px] mt-1" style={{ color: "var(--text-primary)" }}>
              {isFr ? "Sucré, mûr, finale propre" : "Sweet, ripe, clean finish"}
            </div>
          </div>
          <div className="rounded-xl p-3 border" style={{ backgroundColor: "var(--danger-soft)", borderColor: "var(--danger)" }}>
            <div className="font-semibold" style={{ color: "var(--danger)" }}>
              {isFr ? "Surextrait" : "Over-extracted"}
            </div>
            <div className="text-[11px] mt-1" style={{ color: "var(--text-secondary)" }}>
              {isFr ? "Amer âpre, sec, astringent" : "Harsh bitter, dry, chalky"}
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (diagramKey === "milk_steaming") {
    return (
      <div
        className="rounded-2xl p-4 border"
        style={{ backgroundColor: "var(--bg-subtle)", borderColor: "var(--border-subtle)" }}
      >
        <div className="eyebrow mb-2">
          {isFr ? "Schéma — Températures de texturation du lait" : "Diagram — Milk Steaming Temperature Zones"}
        </div>
        <div className="grid grid-cols-3 gap-2 text-center text-xs font-telemetry">
          <div className="rounded-xl p-3 border" style={{ backgroundColor: "var(--bg-surface)", borderColor: "var(--border-subtle)" }}>
            <div className="font-semibold">4 °C → 37 °C</div>
            <div className="font-sans text-[11px] mt-1" style={{ color: "var(--text-secondary)" }}>
              {isFr ? "Phase 1 : Étirement (air)" : "Phase 1: Stretch (aerate)"}
            </div>
          </div>
          <div className="rounded-xl p-3 border" style={{ backgroundColor: "var(--accent-sage-soft)", borderColor: "var(--accent-sage)" }}>
            <div className="font-semibold" style={{ color: "var(--accent-sage)" }}>
              37 °C → 60 °C
            </div>
            <div className="font-sans text-[11px] mt-1" style={{ color: "var(--text-primary)" }}>
              {isFr ? "Phase 2 : Vortex brillant" : "Phase 2: Glossy vortex"}
            </div>
          </div>
          <div className="rounded-xl p-3 border" style={{ backgroundColor: "var(--danger-soft)", borderColor: "var(--danger)" }}>
            <div className="font-semibold" style={{ color: "var(--danger)" }}>
              &gt; 70 °C
            </div>
            <div className="font-sans text-[11px] mt-1" style={{ color: "var(--text-secondary)" }}>
              {isFr ? "Protéines brûlées" : "Scalded proteins"}
            </div>
          </div>
        </div>
      </div>
    );
  }

  return null;
}
