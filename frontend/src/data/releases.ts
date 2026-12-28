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

export const CURRENT_RELEASE_VERSION = "1.3.0";

export const RELEASES: ReleaseEntry[] = [
  {
    version: "1.3.0",
    date: "2026-12-29",
    headline: { fr: "Des couleurs, de l'élan", en: "More colour, more life" },
    subtitle: {
      fr: "Vos cafés prennent des couleurs, et l'accueil vous dit quand racheter.",
      en: "Your coffees get their own colours, and home tells you when to restock.",
    },
    highlights: [
      {
        icon: "sparkles",
        tone: "warm",
        title: { fr: "Une couverture par café", en: "A cover for every coffee" },
        description: {
          fr: "Sans photo, chaque café reçoit un paysage coloré d'après ses arômes. Une photo ajoutée le remplace.",
          en: "Without a photo, each coffee gets a landscape coloured by its flavour notes. Adding a photo replaces it.",
        },
      },
      {
        icon: "coffee",
        tone: "espresso",
        title: { fr: "Quand racheter du café", en: "When to buy more coffee" },
        description: {
          fr: "L'accueil estime la date de fin du paquet d'après votre rythme des 14 derniers jours, et montre vos tasses de la semaine.",
          en: "Home estimates when the bag runs out from your last 14 days, and shows the week's cups.",
        },
      },
      {
        icon: "zap",
        tone: "warm",
        title: { fr: "Un repère dans le chronomètre", en: "A landmark in the timer" },
        description: {
          fr: "L'anneau se remplit jusqu'à la durée de votre extraction de référence, de la mieux notée ou de la dernière.",
          en: "The ring fills up to the time of your reference shot, your best rated one or your latest.",
        },
      },
      {
        icon: "trending",
        tone: "sage",
        title: { fr: "Un journal où l'on retrouve tout", en: "A journal you can search" },
        description: {
          fr: "Cherchez un café, un arôme ou un commentaire, avec ou sans accents. Les extractions sont classées par jour, anciennes comprises.",
          en: "Search a coffee, an aroma or a note, with or without accents. Shots are grouped by day, older ones included.",
        },
      },
      {
        icon: "shield",
        tone: "espresso",
        title: { fr: "Des heures justes", en: "Correct times" },
        description: {
          fr: "Les extractions s'affichaient en heure universelle. Elles suivent maintenant l'heure de votre appareil.",
          en: "Shots were shown in universal time. They now follow your device's clock.",
        },
      },
    ],
  },
  {
    version: "1.2.4",
    date: "2026-12-24",
    headline: { fr: "Une note suffit", en: "A rating is enough" },
    subtitle: {
      fr: "Notez votre café sur 10 et enregistrez directement.",
      en: "Rate your coffee out of 10 and save straight away.",
    },
    highlights: [
      {
        icon: "coffee",
        tone: "warm",
        title: { fr: "À votre rythme", en: "At your own pace" },
        description: {
          fr: "Dépliez la recette ou les arômes quand vous le souhaitez. Votre ressenti ne remplit plus la note à votre place.",
          en: "Expand the recipe or aromas whenever you like. Taste cues no longer assign a score for you.",
        },
      },
    ],
  },
  {
    version: "1.2.3",
    date: "2026-12-16",
    headline: {
      fr: "Votre journal reste disponible hors connexion",
      en: "Your journal stays available offline",
    },
    subtitle: {
      fr: "Sur un appareil déjà connecté, relancez le chronomètre et notez votre tasse même sans réseau.",
      en: "On a previously signed-in device, reopen the timer and log your cup even without a connection.",
    },
    highlights: [
      {
        icon: "coffee", tone: "warm",
        title: { fr: "Une tasse, une seule entrée", en: "One cup, one entry" },
        description: {
          fr: "La synchronisation conserve l’heure de préparation et évite de déduire deux fois la dose du paquet.",
          en: "Sync keeps the original brewing time and prevents a second deduction from the bag.",
        },
      },
      {
        icon: "shield", tone: "sage",
        title: { fr: "Gardez la main sur vos accès", en: "Manage signed-in devices" },
        description: {
          fr: "Changez votre mot de passe, fermez une session à distance et choisissez les informations partagées avec le fournisseur IA.",
          en: "Change your password, sign out a device remotely and choose what to share with your AI provider.",
        },
      },
      {
        icon: "trending", tone: "espresso",
        title: { fr: "Des totaux dans votre devise", en: "Totals in your currency" },
        description: {
          fr: "Le budget signale les autres devises et respecte les dépenses supprimées du catalogue.",
          en: "Your budget flags other currencies and remembers which catalog expenses you removed.",
        },
      },
    ],
  },
  {
    version: "1.2.2",
    date: "2026-12-15",
    headline: {
      fr: "Du premier ressenti à la prochaine tasse",
      en: "From first impressions to your next cup",
    },
    subtitle: {
      fr: "Notez votre café au demi-point près et voyez quel réglage essayer ensuite.",
      en: "Rate your coffee to the nearest half point and see what to try next.",
    },
    highlights: [
      {
        icon: "zap",
        tone: "warm",
        title: { fr: "Le tirage express de 0 à 10", en: "Express ratings from 0 to 10" },
        description: {
          fr: "Touchez une note ou déplacez le curseur. Vous pouvez aussi signaler une tasse aqueuse ou une finale sèche, puis toucher à nouveau le ressenti pour l’effacer.",
          en: "Tap a score or drag the slider. You can also flag a watery cup or dry finish, then tap the same choice again to clear it.",
        },
      },
      {
        icon: "trending",
        tone: "sage",
        title: { fr: "Un réglage à la fois", en: "One adjustment at a time" },
        description: {
          fr: "Comparez vos essais avec le même café et la même méthode. Le conseil tient compte du paquet, du matériel et de votre recette de référence quand ces données sont disponibles.",
          en: "Compare attempts with the same coffee and method. Advice takes your bag, equipment and reference recipe into account when available.",
        },
      },
      {
        icon: "coffee",
        tone: "espresso",
        title: { fr: "Le conseil en détail sur Aujourd’hui", en: "Brewing details on Today" },
        description: {
          fr: "Repérez les valeurs à conserver, puis ouvrez le détail pour savoir quoi goûter dans la prochaine tasse.",
          en: "See which settings to keep, then open the details to learn what to taste for in your next cup.",
        },
      },
    ],
  },
  {
    version: "1.2.1",
    date: "2026-12-14",
    headline: {
      fr: "Web app plus fluide & prix par café limpides",
      en: "Smoother web app & clearer per-coffee pricing",
    },
    subtitle: {
      fr: "Fiabilité renforcée sur mobile et PWA, navigation instantanée vers tous les modules et affichage détaillé du prix de chaque café.",
      en: "Hardened mobile & PWA stability, 1-tap navigation to every module, and clear per-coffee pricing across the app.",
    },
    highlights: [
      {
        icon: "coffee",
        tone: "warm",
        title: {
          fr: "Prix au paquet, au kilo et à la tasse sur chaque café",
          en: "Bag price, price per kg & cup cost on every coffee",
        },
        description: {
          fr: "Consultez en un coup d'œil le prix du paquet, l'équivalent au kilo (€/kg) et le coût par tasse dans Mes cafés, sur la fiche détaillée (avec édition/suppression de paquet), sur Aujourd'hui et dans un nouveau tableau « Prix & coût par café » dans Coffee Budget.",
          en: "See bag price, price per kg, and cost per cup at a glance in My coffees, coffee detail sheets (with bag editing/deletion), Today, and a dedicated Price & Cost per Coffee ledger in Coffee Budget.",
        },
      },
      {
        icon: "zap",
        tone: "espresso",
        title: {
          fr: "Expérience web app & PWA mobile stabilisée",
          en: "Stabilized mobile web app & PWA experience",
        },
        description: {
          fr: "Suppression du zoom involontaire iOS dans les formulaires, défilement plus fluide sans grain SVG lourd, menu mobile accessible depuis chaque écran, protection contre les écrans blancs et rafraîchissement automatique lors des mises à jour.",
          en: "Eliminated unwanted iOS input auto-zoom, smoother scrolling without heavy SVG filters, 1-tap mobile menu on every screen, crash recovery screen, and seamless update handling.",
        },
      },
      {
        icon: "shield",
        tone: "sage",
        title: {
          fr: "Correctifs généraux, graphiques & exports",
          en: "General fixes, charts & exports",
        },
        description: {
          fr: "Infobulles Recharts lisibles en mode sombre, saisie au centime près (0,01 €), recalcul automatique du coût des extractions lorsqu'un prix de paquet est corrigé, liens d'export CSV/JSON fiabilisés sur Safari/iOS et gestion propre des sessions expirées.",
          en: "Dark-mode readable chart tooltips, cent-accurate price inputs, automatic cup cost recalculation when a bag price is updated, reliable Safari/iOS CSV/JSON downloads, and graceful session-expiry handling.",
        },
      },
    ],
  },
  {
    version: "1.2.0",
    date: "2026-12-01",
    headline: {
      fr: "Coffee Budget, Coffee Passport & Coffee Academy",
      en: "Coffee Budget, Coffee Passport & Coffee Academy",
    },
    subtitle: {
      fr: "Trois nouveaux modules interconnectés pour maîtriser votre budget café, collectionner vos origines du monde et progresser du niveau débutant au home barista avancé.",
      en: "Three deeply connected modules to master your coffee budget, stamp origins around the world, and grow from beginner to advanced home barista.",
    },
    highlights: [
      {
        icon: "trending",
        tone: "warm",
        title: {
          fr: "Coffee Budget : coût par tasse, économies & rentabilité",
          en: "Coffee Budget: cost per cup, savings & gear break-even",
        },
        description: {
          fr: "Suivi complet des dépenses synchronisé automatiquement avec vos paquets et votre matériel, coût direct vs coût complet amorti, comparaison coffee shop, objectifs mensuels/annuels, prévisions et export CSV.",
          en: "Full expense tracking synced automatically with your bags and equipment, direct vs amortized cup cost, coffee shop comparison, monthly/annual goals, end-of-month forecast, and CSV export.",
        },
      },
      {
        icon: "coffee",
        tone: "espresso",
        title: {
          fr: "Coffee Passport : carte du monde & tampons d'origines",
          en: "Coffee Passport: world coffee-belt map & origin stamps",
        },
        description: {
          fr: "Carte interactive de 25 pays producteurs avec fiches documentées, carnet de tampons débloqués par vos vraies dégustations, 11 succès, distinction pays producteur / torréfacteur et recommandations ciblées.",
          en: "Interactive map of 25 producing countries with documented guides, stamp book unlocked only by real tastings, 11 achievements, producing vs roasting stats, and tailored origin recommendations.",
        },
      },
      {
        icon: "sparkles",
        tone: "sage",
        title: {
          fr: "Coffee Academy : 6 niveaux, 40 leçons & ateliers connectés",
          en: "Coffee Academy: 6 levels, 40 lessons & connected labs",
        },
        description: {
          fr: "Parcours complet (Fondamentaux, Espresso, Lait, Méthodes douces, Science, Avancé) avec schémas, quiz variés, examens, répétition espacée, ateliers pratiques reliés à votre journal et tuteur adapté à votre matériel.",
          en: "Complete curriculum (Fundamentals, Espresso, Milk Drinks, Filter, Science, Advanced) with technical diagrams, varied quizzes, level exams, spaced repetition, journal-linked labs, and gear-aware tutoring.",
        },
      },
    ],
  },
  {
    version: "1.1.1",
    date: "2026-11-30",
    headline: {
      fr: "Plus sûre, plus fiable et affûtée pour le filtre",
      en: "Safer, faster, and tuned for filter brewing",
    },
    subtitle: {
      fr: "Un audit complet de sécurité, de fiabilité quotidienne, de performances et d'exploitation Docker.",
      en: "A comprehensive security, daily reliability, performance, and self-hosting hardening update.",
    },
    highlights: [
      {
        icon: "shield",
        tone: "sage",
        title: {
          fr: "Sécurité & isolement multi-utilisateurs renforcés",
          en: "Hardened security & multi-user isolation",
        },
        description: {
          fr: "Passkeys / Face ID avec vérification biométrique obligatoire, sauvegardes Docker fiabilisées, protection SSRF durcie, webhooks signés HMAC et séparation stricte du cache et de la file hors ligne par compte.",
          en: "Enforced biometric verification for Passkeys / Face ID, reliable Docker backups, hardened SSRF protection, HMAC-signed webhooks, and strict per-account cache and offline queue isolation.",
        },
      },
      {
        icon: "coffee",
        tone: "warm",
        title: {
          fr: "Conseils barista dédiés aux méthodes douces",
          en: "Tailored guidance for filter & immersion brews",
        },
        description: {
          fr: "Le moteur déterministe distingue désormais V60, Chemex, AeroPress et piston de l'espresso pour proposer des ajustements pertinents (versement, homogénéité du lit et ratios d'eau adaptés).",
          en: "The deterministic brew engine now adapts advice for V60, Chemex, AeroPress, and French press — focusing on pouring, bed uniformity, and proportional water ratios instead of espresso assumptions.",
        },
      },
      {
        icon: "zap",
        tone: "warm",
        title: {
          fr: "Fiabilité du quotidien, chronomètre & hors-ligne",
          en: "Everyday reliability, stopwatch & offline sync",
        },
        description: {
          fr: "Tirage express et transition de moulin corrigés, modales et chronomètre plein écran fluides sur mobile, synchronisation hors ligne automatique avec suivi des erreurs, et quotas IA décomptés uniquement en cas de succès.",
          en: "Fixed Express Shot prefill and grinder transition, rock-solid fullscreen stopwatch and modals on mobile, automatic offline queue sync with error recovery, and AI quotas counted only on successful replies.",
        },
      },
      {
        icon: "trending",
        tone: "espresso",
        title: {
          fr: "Chargements plus rapides & exploitation NAS durcie",
          en: "Faster lists & hardened NAS / Docker operations",
        },
        description: {
          fr: "Requêtes groupées sur les cafés, sessions Dial-in et conversations Coach, image Docker en lecture seule hors /app/data et publication GHCR protégée par la suite de tests.",
          en: "Batched database queries across coffees, Dial-in sessions, and Coach threads, read-only container layers outside /app/data, and test-gated GHCR image publishing.",
        },
      },
    ],
  },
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
