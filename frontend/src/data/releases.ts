/**
 * Curated bilingual release notes shown once per version in the "What's New" editorial sheet.
 * Every future BaristApp update MUST add a new entry at the top of RELEASES and bump CURRENT_RELEASE_VERSION.
 */

export type ReleaseIconKey =
  | "sparkles"
  | "zap"
  | "fingerprint"
  | "droplet"
  | "trending"
  | "shield"
  | "coffee";

export type ReleaseTone = "warm" | "sage" | "espresso";

export interface ReleaseHighlight {
  icon: ReleaseIconKey;
  tone: ReleaseTone;
  title: { fr: string; en: string };
  description: { fr: string; en: string };
}

export interface ReleaseEntry {
  version: string;
  date: string; // ISO YYYY-MM-DD
  headline: { fr: string; en: string };
  subtitle: { fr: string; en: string };
  highlights: ReleaseHighlight[];
}

export const CURRENT_RELEASE_VERSION = "1.1.0";

export const RELEASES: ReleaseEntry[] = [
  {
    version: "1.1.0",
    date: "2026-11-29",
    headline: {
      fr: "Un rituel du matin encore plus fluide",
      en: "An even smoother morning ritual",
    },
    subtitle: {
      fr: "Nouvelle direction artistique, tirage express sur iPhone, Face ID et outils de dial-in avancés.",
      en: "A refined artisanal design, 1-tap express logging on iPhone, Face ID, and deeper dial-in tools.",
    },
    highlights: [
      {
        icon: "sparkles",
        tone: "warm",
        title: {
          fr: "Design café de spécialité retravaillé",
          en: "Refined specialty-coffee design",
        },
        description: {
          fr: "Papier coton texturé, carte héro espresso avec jauge de stock, chronomètre façon instrument de précision, navigation groupée et dock iPhone translucide.",
          en: "Textured parchment canvas, roasted-espresso hero card with stock gauge, precision stopwatch instrument, grouped sidebar, and frosted iPhone dock.",
        },
      },
      {
        icon: "zap",
        tone: "warm",
        title: {
          fr: "Tirage express & chronomètre 1re goutte",
          en: "Express shot & two-tap first drop timer",
        },
        description: {
          fr: "Enregistrez votre espresso en 3 secondes depuis Aujourd'hui, et capturez le temps de première goutte d'un simple tap pendant l'extraction.",
          en: "Log your morning espresso in 3 seconds right from Today, and mark first-drop time with a single tap while pulling your shot.",
        },
      },
      {
        icon: "fingerprint",
        tone: "espresso",
        title: {
          fr: "Connexion Face ID / Passkey & auto-remplissage iOS",
          en: "Face ID / Passkey sign-in & iOS AutoFill",
        },
        description: {
          fr: "Activez Face ID ou Touch ID dans Paramètres, affichez le mot de passe au besoin et profitez d'un auto-remplissage iOS fiable.",
          en: "Enable Face ID or Touch ID in Settings, toggle password visibility, and enjoy seamless iOS Password Manager pairing.",
        },
      },
      {
        icon: "droplet",
        tone: "sage",
        title: {
          fr: "Eau, fraîcheur, courbe de dial-in & changement de moulin",
          en: "Water tracking, freshness window & dial-in curve",
        },
        description: {
          fr: "Suivez l'eau utilisée, visualisez la fenêtre de dégazage (J+N) et l'évolution de vos réglages par café, ou changez de moulin sans perdre votre historique.",
          en: "Track brew water, see non-dogmatic roast freshness windows, plot dial-in curves per coffee, and switch grinders cleanly without losing history.",
        },
      },
      {
        icon: "shield",
        tone: "sage",
        title: {
          fr: "Sauvegardes automatiques & mises à jour 1 clic",
          en: "Automated backups & 1-click Dockge updates",
        },
        description: {
          fr: "Sauvegarde quotidienne automatique SQLite WAL téléchargeable depuis Paramètres, et images Docker ARM64/AMD64 publiées sur GHCR.",
          en: "Automatic daily online SQLite WAL backups downloadable from Settings, plus pre-built ARM64/AMD64 GHCR images.",
        },
      },
    ],
  },
  {
    version: "1.0.0",
    date: "2026-11-28",
    headline: {
      fr: "Première version stable de BaristApp",
      en: "BaristApp 1.0 — First stable release",
    },
    subtitle: {
      fr: "Votre compagnon café auto-hébergé complet, sans abonnement ni clé API obligatoire.",
      en: "Your complete self-hosted specialty coffee companion, free of subscriptions or required API keys.",
    },
    highlights: [
      {
        icon: "coffee",
        tone: "warm",
        title: {
          fr: "Journal, bibliothèque de lots & roue aromatique",
          en: "Brew journal, coffee bags & aroma wheel",
        },
        description: {
          fr: "Suivi des cafés et paquets séparés, matériel avec snapshots historiques, roue aromatique SVG à 12 familles et mode hors connexion iOS.",
          en: "Separate coffee & bag tracking, equipment history snapshots, original 12-family SVG aroma wheel, and offline IndexedDB sync.",
        },
      },
      {
        icon: "trending",
        tone: "sage",
        title: {
          fr: "Dial-in guidé, Coach, Statistiques & Barista Academy",
          en: "Guided Dial-in, Coach, Stats & Barista Academy",
        },
        description: {
          fr: "Moteur de recommandations déterministe 100 % sans IA, Coach optionnel (Ollama/cloud), Wrapped annuel, 15 recettes guidées, entretien matériel et intégration Home Assistant.",
          en: "100% AI-free deterministic guidance, optional AI Coach (Ollama/cloud), annual Wrapped, 15 guided recipes, maintenance log, and Home Assistant sensor.",
        },
      },
    ],
  },
];
