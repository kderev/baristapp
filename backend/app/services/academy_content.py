"""Barista Academy — rigorous, scientifically nuanced bilingual curriculum & defect-to-lesson matcher."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.extraction import Extraction

ACADEMY_LESSONS: list[dict[str, Any]] = [
    # --- BEGINNER ---
    {
        "slug": "specialty-coffee-basics",
        "track": "beginner",
        "order": 1,
        "duration_min": 5,
        "defect_tags": [],
        "fr": {
            "title": "Comprendre le café de spécialité",
            "summary": "Origines, traçabilité, fraîcheur de torréfaction et ce qui distingue un café de spécialité.",
            "sections": [
                {
                    "heading": "Au-delà de la simple boisson caféinée",
                    "body": "Le café de spécialité désigne des lots d'Arabica récoltés à maturité, tracés jusqu'à une région, une coopérative ou une ferme précise, puis notés ≥ 80/100 par des dégustateurs certifiés (protocole SCA). Le terroir (altitude, climat, variété botanique) et le traitement post-récolte façonnent autant le goût que la torréfaction.",
                },
                {
                    "heading": "Fraîcheur et dégazage",
                    "body": "Juste après la torréfaction, le grain libère beaucoup de CO₂. En espresso, un café torréfié la veille peut mousser excessivement et donner une extraction instable : laisser reposer 5 à 14 jours selon la clarté de la torréfaction aide souvent à stabiliser la tasse.",
                },
            ],
            "example": "Un Éthiopie Yirgacheffe lavé cultivé à 2 000 m révèle fréquemment des notes de bergamote, citron et jasmin, très différentes d'un Brésil nature plus porté sur la noisette et le chocolat.",
            "exercise": "Observez l'étiquette de votre paquet actuel : identifiez la date de torréfaction, l'origine, le procédé de traitement et notez 2 arômes annoncés avant votre prochaine dégustation.",
            "sources": [
                "Specialty Coffee Association (SCA) — Coffee Standards",
                "James Hoffmann — The World Atlas of Coffee",
            ],
            "quiz": [
                {
                    "question": "Pourquoi attend-on souvent quelques jours après la date de torréfaction avant d'extraire un espresso ?",
                    "options": [
                        "Pour que le café perde toute sa caféine",
                        "Pour laisser l'excès de CO₂ dégazer et stabiliser l'écoulement",
                        "Parce que le grain est encore humide à la sortie du torréfacteur",
                    ],
                    "answer_index": 1,
                    "explanation": "L'excès de CO₂ crée de la résistance instable et de la mousse dans la galette ; quelques jours de repos rendent le dial-in plus reproductible.",
                }
            ],
        },
        "en": {
            "title": "Understanding Specialty Coffee",
            "summary": "Traceability, terroir, roast freshness, and what makes specialty coffee distinct.",
            "sections": [
                {
                    "heading": "Terroir, processing, and traceability",
                    "body": "Specialty coffee refers to carefully harvested Arabica lots traced to specific regions, washing stations, or farms, scoring 80+ points under SCA cupping protocols. Altitude, varietal, post-harvest processing, and roast profile all shape what lands in your cup.",
                },
                {
                    "heading": "Freshness and degassing",
                    "body": "Freshly roasted beans release significant CO₂. For espresso, beans roasted yesterday can channel or foam erratically; resting 5–14 days (often longer for light roasts) typically stabilizes extraction.",
                },
            ],
            "example": "A washed Ethiopian Yirgacheffe grown at 2,000 m often highlights bergamot and jasmine, whereas a natural Brazilian lot leans toward hazelnut and cocoa.",
            "exercise": "Inspect your current bag label and log its roast date, process, and 2 advertised notes in BaristApp.",
            "sources": [
                "Specialty Coffee Association (SCA) — Coffee Standards",
                "James Hoffmann — The World Atlas of Coffee",
            ],
            "quiz": [
                {
                    "question": "Why is resting espresso beans several days after roast often helpful?",
                    "options": [
                        "To remove caffeine",
                        "To let excess CO₂ degas so extraction flows more predictably",
                        "Because roasted beans are still wet",
                    ],
                    "answer_index": 1,
                    "explanation": "Excess CO₂ disrupts puck stability and crema; resting makes shots noticeably more repeatable.",
                }
            ],
        },
    },
    {
        "slug": "ratio-and-scale",
        "track": "beginner",
        "order": 2,
        "duration_min": 6,
        "defect_tags": ["watery", "unpleasant_sharp"],
        "fr": {
            "title": "Comprendre le ratio et utiliser une balance",
            "summary": "Pourquoi peser en grammes (dose et boisson en tasse) transforme immédiatement votre régularité.",
            "sections": [
                {
                    "heading": "Volume vs Poids",
                    "body": "La crema d'un espresso frais contient beaucoup de gaz : 40 ml en volume peuvent peser 25 g un jour et 38 g un autre. Peser la dose de café sec et le poids liquide en tasse à 0,1 g près élimine cette incertitude.",
                },
                {
                    "heading": "Le ratio est un levier créatif, pas une loi",
                    "body": "Le ratio (poids en tasse ÷ dose) détermine à la fois la concentration et le niveau d'extraction. Un 1:2 est un repère pédagogique pratique, mais de nombreux cafés clairs et fruités s'expriment mieux vers 1:2,3–1:3, tandis que des torréfactions plus foncées brillent parfois en 1:1,5–1:1,8.",
                },
            ],
            "example": "Avec 18 g de café : 36 g en tasse = ratio 1:2 ; 45 g en tasse = ratio 1:2,5 (souvent plus clair et fruité, moins sirupeux).",
            "exercise": "Préparez deux espressos avec exactement la même dose et la même mouture : arrêtez le premier à 1:1,8 et le second à 1:2,4, puis comparez douceur, acidité et texture.",
            "sources": [
                "Jonathan Gagné — The Physics of Filter Coffee",
                "Scott Rao — Espresso Extraction",
            ],
            "quiz": [
                {
                    "question": "Est-ce que le ratio 1:2 est une règle absolue pour tout espresso ?",
                    "options": [
                        "Oui, tout espresso hors 1:2 est raté",
                        "Non, c'est un point de départ ; le meilleur ratio dépend du café, de la torréfaction et de vos goûts",
                        "Uniquement pour les cafés filtres",
                    ],
                    "answer_index": 1,
                    "explanation": "Le ratio optimal varie fortement selon la solubilité du grain (torréfaction claire vs foncée) et le profil recherché.",
                }
            ],
        },
        "en": {
            "title": "Brew Ratio & Using a Scale",
            "summary": "Why weighing dose and beverage yield transforms consistency — and why 1:2 is a starting point, not a law.",
            "sections": [
                {
                    "heading": "Weight beats volume",
                    "body": "Crema contains varying amounts of gas, so volumetric shot glasses can swing wildly in real mass. Weighing dry dose and liquid yield to 0.1 g gives immediate repeatability.",
                },
                {
                    "heading": "Ratio as a taste lever",
                    "body": "Brew ratio (yield ÷ dose) steers both strength and extraction. While 1:2 is a handy starting benchmark, light fruity coffees often sing at 1:2.3–1:3, whereas darker roasts may shine at 1:1.5–1:1.8.",
                },
            ],
            "example": "From an 18 g dose: 36 g out is 1:2; 45 g out is 1:2.5 (typically brighter, sweeter, and slightly lighter in body).",
            "exercise": "Pull two shots with identical dose and grind: stop one at 1:1.8 and one at 1:2.4, then compare sweetness, acidity, and body.",
            "sources": ["Scott Rao — Espresso Extraction", "Barista Hustle — Espresso Recipes"],
            "quiz": [
                {
                    "question": "Is a 1:2 brew ratio a strict universal rule for espresso?",
                    "options": [
                        "Yes, every espresso outside 1:2 is wrong",
                        "No, it is a starting point; ideal ratio depends on roast, bean, and taste preference",
                        "Only for filter coffee",
                    ],
                    "answer_index": 1,
                    "explanation": "Different roast levels and coffees extract at different rates; always let taste decide.",
                }
            ],
        },
    },
    {
        "slug": "grind-and-puck-prep",
        "track": "beginner",
        "order": 3,
        "duration_min": 6,
        "defect_tags": ["unpleasant_sharp", "excessive_harsh", "puck_prep"],
        "fr": {
            "title": "Mouture, préparation de la galette et équilibre acidité / amertume",
            "summary": "Comprendre l'impact de la finesse de mouture, distinguer l'acidité agréable de l'acidité agressive et préparer une galette homogène.",
            "sections": [
                {
                    "heading": "Pourquoi la mouture est si sensible",
                    "body": "Affiner la mouture augmente la surface de contact et la résistance hydraulique : l'eau passe plus lentement et extrait davantage… jusqu'au seuil où une mouture trop fine provoque des fissures préférentielles (channeling) qui font chuter l'extraction et ajoutent de l'astringence.",
                },
                {
                    "heading": "Distinguer les sensations en bouche",
                    "body": "Une acidité fruitée et vive (agrumes, fruits rouges) est souvent une qualité recherchée dans les cafés de spécialité ! À l'inverse, une acidité piquante, courte et déséquilibrée signale souvent un besoin d'extraire davantage ou d'allonger le ratio. De même, une pointe d'amertume cacao peut être agréable, alors qu'une sécheresse râpeuse en fin de bouche indique une astringence indésirable.",
                },
                {
                    "heading": "Préparer une galette régulière",
                    "body": "Répartissez la mouture sans grumeaux (un outil WDT à fines aiguilles aide beaucoup), tapotez une fois si besoin et tassez bien droit jusqu'à sentir une résistance ferme. La force extrême compte moins que le niveau parfaitement horizontal.",
                },
            ],
            "example": "Un réglage « 42 clics » sur un Kingrinder K2 n'a aucun rapport numérique avec un « 15 » sur un DF54 : chaque moulin possède sa propre géométrie de meules et son propre pas.",
            "exercise": "Lors de vos deux prochaines extractions, gardez dose, poids en tasse et préparation identiques, et ne modifiez que 2 crans de mouture pour ressentir l'effet exact sur votre moulin.",
            "sources": [
                "Barista Hustle — The Espresso Compass",
                "Lance Hedrick — Puck Prep Fundamentals",
            ],
            "quiz": [
                {
                    "question": "Peut-on appliquer directement le chiffre de réglage d'un moulin (ex. 42) sur un autre modèle de moulin ?",
                    "options": [
                        "Oui, les chiffres sont normalisés entre tous les fabricants",
                        "Non, chaque moulin a ses propres meules, pas de filetage et point zéro",
                        "Seulement pour les moulins électriques",
                    ],
                    "answer_index": 1,
                    "explanation": "Les graduations ne sont jamais comparables d'un modèle de moulin à un autre.",
                }
            ],
        },
        "en": {
            "title": "Grind Size, Puck Prep & Acidity vs. Bitterness",
            "summary": "How grind controls flow and extraction, telling pleasant acidity apart from sourness, and building an even puck.",
            "sections": [
                {
                    "heading": "How grind affects extraction",
                    "body": "Grinding finer increases surface area and hydraulic resistance — up to a point where overly fine beds fracture and channel, simultaneously creating sourness and dry astringency.",
                },
                {
                    "heading": "Pleasant vs. distracting sensory notes",
                    "body": "Bright citrus or berry acidity is often desirable in specialty coffee, whereas sharp, hollow sourness usually asks for slightly higher extraction or a longer yield. Pleasant dark-chocolate bitterness is distinct from dry, chalky astringency.",
                },
                {
                    "heading": "Even puck preparation",
                    "body": "Break up clumps evenly (fine-needle WDT helps), settle the bed, and tamp completely level. Levelness matters far more than excessive force.",
                },
            ],
            "example": "Setting '42 clicks' on a Kingrinder K2 cannot be translated numerically to '15' on a DF54 — every grinder has its own burr geometry and thread pitch.",
            "exercise": "Keep dose, yield, and puck prep identical across two shots and change only grind by a small increment to taste its direct effect.",
            "sources": [
                "Barista Hustle — The Espresso Compass",
                "James Hoffmann — Understanding Espresso",
            ],
            "quiz": [
                {
                    "question": "Can a numeric grind setting from one grinder be copied directly onto a different grinder model?",
                    "options": [
                        "Yes, grind scales are standardized",
                        "No, each grinder has its own burr geometry, step size, and zero point",
                        "Only between electric grinders",
                    ],
                    "answer_index": 1,
                    "explanation": "Grind numbers are specific to an individual grinder and calibration.",
                }
            ],
        },
    },
    # --- INTERMEDIATE ---
    {
        "slug": "dial-in-methodology",
        "track": "intermediate",
        "order": 4,
        "duration_min": 7,
        "defect_tags": ["unpleasant_sharp", "excessive_harsh"],
        "fr": {
            "title": "Méthodologie de Dial-in : une variable à la fois",
            "summary": "Régler un nouveau paquet en 3 à 4 tasses sans gaspiller de café ni se perdre dans les variables.",
            "sections": [
                {
                    "heading": "Isoler les variables",
                    "body": "Si vous changez la dose, la mouture et le poids en tasse en même temps, vous ne saurez jamais quel ajustement a amélioré ou dégradé la tasse. Fixez d'abord une dose adaptée à votre panier, choisissez un ratio de départ cohérent avec la torréfaction, puis réglez d'abord la mouture, ensuite le ratio.",
                },
                {
                    "heading": "Pourquoi le chronomètre est un indicateur, pas un juge",
                    "body": "Deux moulins (meules coniques vs plates) ou deux origines (Éthiopie dense vs Brésil tendre) ne s'écoulent pas au même rythme. Un tirage de 21 s ou 35 s peut être délicieux : notez le temps comme repère de reproductibilité, mais validez toujours à la dégustation.",
                },
            ],
            "example": "Session Dial-in type : Essai 1 (18 g → 36 g, 21 s, acidité agressive) → Essai 2 (mouture -2 clics, 18 g → 36 g, 27 s, plus doux) → Essai 3 (même mouture, 18 g → 42 g, notes d'agrumes nettes et sucrées : validé en référence !).",
            "exercise": "Lancez une session dans le module Dial-in de BaristApp sur votre prochain paquet et verrouillez votre recette de référence en changeant une seule variable par étape.",
            "sources": [
                "Barista Hustle — Dialing In",
                "Scott Rao — Professional Barista's Handbook",
            ],
            "quiz": [
                {
                    "question": "Lors d'un dial-in, quelle est la meilleure pratique entre deux essais ?",
                    "options": [
                        "Modifier la dose, la mouture et la température ensemble pour aller plus vite",
                        "Modifier une seule variable à la fois et garder les autres constantes",
                        "Ignorer le goût tant que le temps n'est pas exactement 27 secondes",
                    ],
                    "answer_index": 1,
                    "explanation": "Isoler une seule variable à la fois permet d'observer clairement son effet gustatif et d'apprendre votre matériel.",
                }
            ],
        },
        "en": {
            "title": "Dial-In Methodology: One Variable at a Time",
            "summary": "Dial in a new coffee bag cleanly in 3–4 shots without chasing your tail.",
            "sections": [
                {
                    "heading": "Isolate variables",
                    "body": "Changing dose, grind, and yield together hides cause and effect. Lock a dose that fits your basket, pick a roast-appropriate starting yield, dial grind first, then refine yield ratio by taste.",
                },
                {
                    "heading": "The timer is a diagnostic, not a judge",
                    "body": "Conical vs. flat burrs and dense high-altitude beans vs. softer lots flow at different rates. A 21 s or 35 s shot can be extraordinary — use time to repeat what tastes great.",
                },
            ],
            "example": "Shot 1 (18 g → 36 g, 21 s, sharp) → Shot 2 (finer grind, 18 g → 36 g, 27 s, sweeter) → Shot 3 (same grind, 18 g → 42 g, vivid citrus sweetness: saved as reference!).",
            "exercise": "Open BaristApp's Dial-in module on your next bag and lock in a reference shot changing one variable per step.",
            "sources": [
                "Barista Hustle — Dialing In",
                "Scott Rao — Professional Barista's Handbook",
            ],
            "quiz": [
                {
                    "question": "What is the most reliable way to dial in between two consecutive shots?",
                    "options": [
                        "Change dose, grind, and yield all at once",
                        "Change a single variable while holding all others constant",
                        "Ignore taste until shot time hits exactly 27 seconds",
                    ],
                    "answer_index": 1,
                    "explanation": "Single-variable changes reveal clear sensory feedback and prevent wasted beans.",
                }
            ],
        },
    },
    {
        "slug": "channeling-and-preinfusion",
        "track": "intermediate",
        "order": 5,
        "duration_min": 7,
        "defect_tags": ["puck_prep", "astringent_dry", "excessive_harsh"],
        "fr": {
            "title": "Channeling, préinfusion et qualité de l'eau",
            "summary": "Reconnaître le channeling au goût, comprendre le rôle de la préinfusion et l'impact massif de l'eau.",
            "sections": [
                {
                    "heading": "Le paradoxe acide + amer du channeling",
                    "body": "Lorsqu'un passage préférentiel s'ouvre dans la galette, l'eau s'y engouffre : cette petite zone est sur-extraite (astringence, amertume sèche) tandis que le reste de la galette reste sous-extrait (acidité vive). C'est pourquoi moudre toujours plus fin finit par empirer le problème !",
                },
                {
                    "heading": "Préinfusion & eau filtrée",
                    "body": "Une préinfusion douce à basse pression humidifie uniformément la galette avant la pleine pression. Par ailleurs, un espresso contient ~90 % d'eau (et un filtre ~98,5 %) : une eau trop calcaire étouffe les notes d'agrumes et entartre la machine, tandis qu'une eau trop pauvre en minéraux rend la tasse plate ou agressive.",
                },
            ],
            "example": "Si une tasse présente à la fois une attaque piquante et une finale sèche/râpeuse, suspectez d'abord la distribution ou une mouture trop fine plutôt qu'un manque de finesse.",
            "exercise": "Notez la qualité de votre eau (filtrée, en bouteille ou réseau) et vérifiez si une mouture légèrement moins fine associée à un WDT soigné rend vos tasses plus douces.",
            "sources": [
                "Maxwell Colonna-Dashwood & Christopher Hendon — Water for Coffee",
                "Jonathan Gagné — Coffee Ad Astra",
            ],
            "quiz": [
                {
                    "question": "Quel symptôme gustatif évoque typiquement un phénomène de channeling ?",
                    "options": [
                        "Une douceur intense sans aucune acidité",
                        "La présence simultanée d'acidité agressive et d'astringence sèche/amère",
                        "Une température trop froide en tasse",
                    ],
                    "answer_index": 1,
                    "explanation": "Le channeling crée une extraction très inégale : des zones sous-extraites (acides) et des zones sur-extraites (astringentes).",
                }
            ],
        },
        "en": {
            "title": "Channeling, Pre-infusion & Water Quality",
            "summary": "Recognizing channeling by taste, how pre-infusion helps puck integrity, and why water chemistry matters.",
            "sections": [
                {
                    "heading": "The sour + astringent channeling paradox",
                    "body": "When water carves a fast channel through the puck, the channel over-extracts (dry astringency) while surrounding grounds under-extract (sharp sourness). Grinding even finer often makes channeling worse.",
                },
                {
                    "heading": "Pre-infusion & water",
                    "body": "Gentle low-pressure pre-infusion wets the bed evenly before full pressure. Meanwhile, water makes up ~90% of espresso and ~98.5% of filter coffee: excessive bicarbonate buffers away lively citrus notes and scales boilers.",
                },
            ],
            "example": "If a shot tastes both sharply sour and dry/chalky at the finish, inspect puck prep or try grinding slightly coarser rather than finer.",
            "exercise": "Log your water source and test whether careful WDT with a slightly coarser grind cleans up the aftertaste.",
            "sources": [
                "Colonna-Dashwood & Hendon — Water for Coffee",
                "Jonathan Gagné — Coffee Ad Astra",
            ],
            "quiz": [
                {
                    "question": "Which flavor combination commonly signals channeling?",
                    "options": [
                        "Pure syrupy sweetness",
                        "Simultaneous sharp sourness and dry astringency",
                        "Low serving temperature",
                    ],
                    "answer_index": 1,
                    "explanation": "Uneven flow leaves parts of the bed under-extracted while over-extracting the channel.",
                }
            ],
        },
    },
    # --- ADVANCED ---
    {
        "slug": "extraction-science-and-limits",
        "track": "advanced",
        "order": 6,
        "duration_min": 8,
        "defect_tags": [],
        "fr": {
            "title": "Distribution des particules, TDS, EY% et limites des indicateurs",
            "summary": "Comprendre ce que mesure réellement un réfractomètre, l'impact de la bimodalité de mouture et pourquoi aucun chiffre ne remplace le palais.",
            "sections": [
                {
                    "heading": "Distribution granulométrique (PSD)",
                    "body": "Aucun moulin ne produit une taille de particule unique : il génère un pic principal et une proportion de « fines ». Les meules coniques traditionnelles tendent souvent vers une distribution plus large (corps rond, texture), tandis que certaines meules plates modernes produisent un pic plus étroit favorisant la clarté aromatique — avec de nombreuses exceptions selon la géométrie exacte.",
                },
                {
                    "heading": "TDS et rendement d'extraction (EY%)",
                    "body": "Le TDS (% de solides dissous) se mesure avec un réfractomètre calibré ; sans mesure TDS réelle, il est impossible de connaître l'EY% exact (EY% ≈ Poids boisson × TDS ÷ Dose). Même avec un réfractomètre, deux tasses au même EY% de 21 % peuvent avoir des goûts radicalement différents selon l'homogénéité d'extraction et le profil de torréfaction.",
                },
                {
                    "heading": "Profilage de pression et de débit",
                    "body": "Réduire la pression en fin d'extraction (décroissance de pression) ou utiliser un débit maîtrisé peut limiter la migration des fines et l'astringence sur les cafés clairs — mais la reproductibilité de base (eau, moulin, préparation) reste toujours prioritaire.",
                },
            ],
            "example": "Un « turbo shot » à 6 bars et mouture plus grossière peut atteindre un rendement élevé avec moins de channeling qu'un tirage bloqué à 9 bars sur une mouture trop fine.",
            "exercise": "Comparez deux extractions du même café dans BaristApp (fonction Comparer du journal) en ne faisant varier qu'un seul paramètre et notez la différence sur la roue aromatique.",
            "sources": [
                "Cameron et al. (2020), Matter — Systematically Improving Espresso",
                "Jonathan Gagné — The Physics of Filter Coffee",
            ],
            "quiz": [
                {
                    "question": "Peut-on calculer précisément le rendement d'extraction (EY%) d'un espresso uniquement à partir de la dose, du poids en tasse et de la durée ?",
                    "options": [
                        "Oui, avec une formule exacte universelle",
                        "Non, le calcul de l'EY% nécessite une mesure réelle du TDS (réfractomètre)",
                        "Oui, si la durée est de 28 secondes",
                    ],
                    "answer_index": 1,
                    "explanation": "Sans mesure TDS réelle, un EY% affiché ne serait qu'une invention — c'est pourquoi BaristApp ne fabrique jamais d'EY% fictif.",
                }
            ],
        },
        "en": {
            "title": "Particle Size Distribution, TDS, EY% & Limits of Metrics",
            "summary": "What refractometry truly measures, how burr distributions shape flavor, and why metrics never replace tasting.",
            "sections": [
                {
                    "heading": "Particle Size Distribution (PSD)",
                    "body": "Every grinder produces a distribution of main-peak grounds plus fines. Different burr geometries shift that distribution, trading off body and texture against high-clarity flavor separation.",
                },
                {
                    "heading": "TDS and Extraction Yield (EY%)",
                    "body": "EY% requires an actual TDS measurement from a calibrated refractometer (EY% ≈ Yield × TDS ÷ Dose). Without a real TDS reading, EY% cannot be known — and even identical EY% cups can taste completely different depending on extraction evenness.",
                },
                {
                    "heading": "Pressure and flow profiling",
                    "body": "Declining pressure or controlled flow can reduce astringency on high-density light roasts, yet clean water, consistent burr alignment, and puck prep remain foundational.",
                },
            ],
            "example": "Research (Cameron et al., 2020) showed coarser, lower-pressure shots can achieve higher, more repeatable extraction than overly fine choked shots.",
            "exercise": "Use BaristApp's Journal comparison tool on two single-variable shots and compare their aroma wheel intensity profiles.",
            "sources": [
                "Cameron et al. (2020), Matter — Systematically Improving Espresso",
                "Jonathan Gagné — The Physics of Filter Coffee",
            ],
            "quiz": [
                {
                    "question": "Can you calculate exact Extraction Yield (EY%) solely from dose, beverage weight, and time?",
                    "options": [
                        "Yes, via an exact universal formula",
                        "No, calculating EY% requires an actual TDS measurement (refractometer)",
                        "Yes, as long as shot time is 28 seconds",
                    ],
                    "answer_index": 1,
                    "explanation": "BaristApp never fabricates EY% without a real TDS measurement.",
                }
            ],
        },
    },
]


def get_recommended_lesson_slugs_for_user(db: Session, user_id: str) -> list[dict[str, str]]:
    """Inspect the user's last 10 extractions and link recurring logged defects to relevant lessons."""
    recent = list(
        db.scalars(
            select(Extraction)
            .options(selectinload(Extraction.tasting))
            .where(Extraction.user_id == user_id)
            .order_by(Extraction.extracted_at.desc())
            .limit(10)
        )
    )
    if not recent:
        return []

    defect_counts: dict[str, int] = {}
    for e in recent:
        if e.puck_prep_quality == "poor":
            defect_counts["puck_prep"] = defect_counts.get("puck_prep", 0) + 1
        if e.tasting:
            if e.tasting.acidity_quality == "unpleasant_sharp":
                defect_counts["unpleasant_sharp"] = defect_counts.get("unpleasant_sharp", 0) + 1
            if e.tasting.bitterness_quality == "excessive_harsh":
                defect_counts["excessive_harsh"] = defect_counts.get("excessive_harsh", 0) + 1
            if e.tasting.mouthfeel in ("watery", "astringent_dry"):
                defect_counts[e.tasting.mouthfeel] = defect_counts.get(e.tasting.mouthfeel, 0) + 1

    if not defect_counts:
        return []

    matched: list[dict[str, str]] = []
    for lesson in ACADEMY_LESSONS:
        hits = [tag for tag in lesson["defect_tags"] if tag in defect_counts]
        if hits:
            matched.append({"slug": lesson["slug"], "reason_defect": hits[0]})
    return matched[:3]
