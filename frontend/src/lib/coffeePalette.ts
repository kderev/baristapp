/**
 * One colour family per coffee, chosen from its first recognised flavour note.
 * Without a recognised note, the coffee id picks a stable family, so a coffee never changes colour.
 */

export interface CoffeePalette {
  /** Dark enough to carry cream text. */
  base: string;
  mid: string;
  light: string;
  glow: string;
}

export type FlavourFamily = "floral" | "berry" | "citrus" | "tropical" | "herbal" | "nutty" | "cocoa";

export const PALETTES: Record<FlavourFamily, CoffeePalette> = {
  floral: { base: "#35234a", mid: "#64457f", light: "#a581b8", glow: "#f5d3df" },
  berry: { base: "#4c1524", mid: "#872a3d", light: "#c8505d", glow: "#f6b8a2" },
  citrus: { base: "#5c2a08", mid: "#a95512", light: "#e09a37", glow: "#ffdf96" },
  tropical: { base: "#5e2213", mid: "#b04a27", light: "#ea8a58", glow: "#ffd6a6" },
  herbal: { base: "#1b3428", mid: "#345b44", light: "#749a75", glow: "#e4e6b4" },
  nutty: { base: "#40260f", mid: "#75491f", light: "#b9823f", glow: "#f5d7a2" },
  cocoa: { base: "#2b1810", mid: "#57301e", light: "#94543a", glow: "#e9b288" },
};

const KEYWORDS: [FlavourFamily, string[]][] = [
  ["floral", ["jasmin", "floral", "fleur", "flower", "rose", "lavande", "lavender", "hibiscus", "violet"]],
  ["berry", ["fraise", "framboise", "myrtille", "cerise", "cassis", "mure", "fruits rouges", "raisin", "prune", "berry", "cherry", "currant", "grape", "plum"]],
  ["citrus", ["bergamot", "citron", "orange", "agrume", "pamplemousse", "mandarine", "clementine", "yuzu", "lemon", "lime", "citrus", "grapefruit", "tangerine"]],
  ["tropical", ["peche", "abricot", "mangue", "ananas", "passion", "papaye", "litchi", "tropical", "peach", "apricot", "mango", "pineapple", "papaya", "lychee"]],
  ["herbal", ["the vert", "the noir", "herb", "menthe", "pomme", "epice", "cannelle", "green tea", "black tea", "mint", "apple", "spice", "cinnamon"]],
  ["cocoa", ["chocolat", "cacao", "cocoa", "chocolate"]],
  ["nutty", ["noisette", "amande", "noix", "caramel", "miel", "praline", "vanille", "nut", "almond", "honey", "toffee", "vanilla", "sugar", "sucre"]],
];

const FALLBACK: FlavourFamily[] = ["cocoa", "nutty", "herbal", "tropical"];

function normalise(text: string): string {
  return text.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
}

export function hashSeed(text: string): number {
  let h = 2166136261;
  for (let i = 0; i < text.length; i += 1) {
    h = Math.imul(h ^ text.charCodeAt(i), 16777619);
  }
  return h >>> 0;
}

export function flavourFamily(seed: string, notes: string[] | null | undefined): FlavourFamily {
  for (const note of notes ?? []) {
    const clean = normalise(note);
    const match = KEYWORDS.find(([, words]) => words.some((word) => clean.includes(word)));
    if (match) return match[0];
  }
  return FALLBACK[hashSeed(seed) % FALLBACK.length];
}

export function coffeePalette(seed: string, notes: string[] | null | undefined): CoffeePalette {
  return PALETTES[flavourFamily(seed, notes)];
}
