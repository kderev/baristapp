"""Coffee Academy Curriculum — Levels 4 to 6 (Filter Methods, Coffee Science, Advanced Home Barista),
plus 6 Level Final Exams and 6 Connected Hands-On Lab Missions linked to BaristApp's extraction journal.
"""

from __future__ import annotations

from typing import Any

LEVELS_4_TO_6_LESSONS: list[dict[str, Any]] = [
    # =========================================================================
    # LEVEL 4 — LES MÉTHODES DOUCES / FILTER & IMMERSION (6 lessons)
    # =========================================================================
    {
        "slug": "l4-v60-chemex",
        "level": 4,
        "track": "intermediate",
        "order": 23,
        "duration_min": 7,
        "defect_tags": ["watery", "unpleasant_sharp"],
        "diagram_key": None,
        "suggested_origin_code": "ET",
        "fr": {
            "title": "V60 et Chemex : maîtriser la percolation douce",
            "objective": "Maîtriser la pré-infusion (bloom), le versement régulier et les différences entre filtre fin (V60) et filtre épais (Chemex).",
            "summary": "Percolation par gravité, rinçage du papier, bloom de 30–45 s et construction d'un lit de café plat.",
            "sections": [
                {
                    "heading": "La percolation : un flux d'eau fraîche constant",
                    "body": "En V60 comme en Chemex, l'eau traverse le lit de café par gravité. Contrairement à l'immersion, l'eau fraîche qui arrive continuellement reste pauvre en solides dissous, ce qui maintient un fort pouvoir d'extraction et produit des tasses très lisibles, propres et aromatiques.",
                },
                {
                    "heading": "V60 vs Chemex : le papier fait la différence",
                    "body": "Le V60 (cône à 60° avec spirales et filtre papier fin) offre un débit vif, une grande réactivité et une tasse brillante. La Chemex utilise un filtre papier nettement plus épais qui retient quasiment tous les lipides et micro-fines : le résultat est cristallin, presque théiforme, demandant généralement une mouture un peu plus grossière pour éviter le colmatage.",
                },
                {
                    "heading": "Le geste clé : rinçage, bloom et lit plat",
                    "body": "Rincez toujours le filtre papier à l'eau chaude (élimine le goût de papier et préchauffe la carafe). Versez ensuite 2 à 3 fois le poids de café en eau pour le « bloom » (30–45 s) afin de laisser le CO₂ s'échapper, puis complétez par versements doux en cercles concentriques sans creuser les bords.",
                },
            ],
            "example": "Base V60 : 15 g de café pour 250 g d'eau (ratio 1:16,7), bloom 45 g pendant 40 s, puis deux versements doux jusqu'à 250 g pour un écoulement total autour de 2 min 30 – 3 min 15.",
            "common_mistakes": [
                "Oublier de rincer un filtre Chemex (goût cartonné marqué).",
                "Verser directement sur la paroi papier au lieu du lit de café (bypass excessif donnant une tasse aqueuse).",
            ],
            "exercise": "Préparez un V60 ou Chemex en notant exactement la dose, le poids total d'eau, le temps d'écoulement et la clarté en bouche dans BaristApp.",
            "takeaways": [
                "Rincez toujours le filtre papier et préchauffez la carafe.",
                "Un bloom de 30–45 s (2–3× la dose) libère le CO₂ et rend l'extraction homogène.",
                "V60 = expressif et dynamique ; Chemex = ultra-propre et soyeux grâce au filtre épais.",
            ],
            "sources": [
                "Jonathan Gagné — The Physics of Filter Coffee",
                "James Hoffmann — Ultimate V60 Technique",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "filter_bloom",
                    "question": "Quel est le rôle principal de l'étape de « bloom » (pré-infusion de 30–45 s) en V60 ou Chemex ?",
                    "options": [
                        "Refroidir l'eau avant le versement principal",
                        "Humidifier tout le lit et évacuer l'excès de CO₂ qui repousserait l'eau",
                        "Multiplier par deux la caféine",
                    ],
                    "answer_index": 1,
                    "explanation": "Le CO₂ piégé forme des bulles qui empêchent l'eau de pénétrer uniformément dans le café moulu ; le bloom l'évacue proprement.",
                },
                {
                    "type": "mcq",
                    "concept": "chemex_paper",
                    "question": "Pourquoi une Chemex donne-t-elle généralement une tasse encore plus claire et légère en corps qu'un V60 ?",
                    "options": [
                        "Parce que son filtre papier beaucoup plus épais retient davantage d'huiles et de particules fines",
                        "Parce qu'on utilise de l'eau froide",
                        "Parce qu'elle fonctionne sous 9 bars",
                    ],
                    "answer_index": 0,
                    "explanation": "L'épaisseur des filtres Chemex filtre les lipides et micro-fines, maximisant la clarté aromatique.",
                },
            ],
        },
        "en": {
            "title": "V60 & Chemex: Mastering Pour-Over Percolation",
            "objective": "Control blooming, pouring geometry, and the structural difference between V60 and Chemex filters.",
            "summary": "Gravity percolation, paper rinsing, 30–45 s bloom, and building a flat coffee bed.",
            "sections": [
                {
                    "heading": "Percolation: Fresh Solvent Flow",
                    "body": "In V60 and Chemex, fresh water passes continuously through the bed by gravity, keeping extraction efficient and producing crisp, transparent cups.",
                },
                {
                    "heading": "V60 vs. Chemex Paper Filters",
                    "body": "V60's thin spiral-ribbed cone flows quickly and highlights vibrancy. Chemex's thick bonded paper traps nearly all oils and micro-fines for tea-like clarity, typically requiring a slightly coarser grind.",
                },
                {
                    "heading": "Rinse, Bloom & Flat Bed",
                    "body": "Rinse paper thoroughly with hot water, pour 2–3× coffee weight for a 30–45 s bloom to vent CO₂, then pour gently in concentric circles to finish with a flat bed.",
                },
            ],
            "example": "Classic V60 starting point: 15 g coffee to 250 g water (1:16.7), 45 g bloom for 40 s, finishing drawdown around 2:30–3:15.",
            "common_mistakes": [
                "Skipping the filter rinse on thick Chemex papers.",
                "Pouring onto the paper wall instead of the grounds (excessive bypass).",
            ],
            "exercise": "Brew a V60 or Chemex and log dose, water weight, total drawdown time, and mouthfeel in BaristApp.",
            "takeaways": [
                "Always rinse paper filters and preheat the server.",
                "Bloom 30–45 s with 2–3× dose weight to vent CO₂ evenly.",
                "V60 yields lively clarity; Chemex yields ultra-clean tea-like body.",
            ],
            "sources": [
                "Jonathan Gagné — The Physics of Filter Coffee",
                "James Hoffmann — Ultimate V60 Technique",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "filter_bloom",
                    "question": "What is the main purpose of the 30–45 s bloom in pour-over brewing?",
                    "options": [
                        "To cool down the kettle",
                        "To saturate all grounds evenly and vent CO₂ gas that repels water",
                        "To double caffeine",
                    ],
                    "answer_index": 1,
                    "explanation": "Releasing trapped CO₂ lets subsequent pours extract evenly across the coffee bed.",
                },
                {
                    "type": "mcq",
                    "concept": "chemex_paper",
                    "question": "Why does a Chemex typically yield an even lighter, cleaner cup than a V60?",
                    "options": [
                        "Its much thicker paper filter traps more oils and fine sediment",
                        "It uses cold water",
                        "It brews at 9 bar",
                    ],
                    "answer_index": 0,
                    "explanation": "Thick Chemex filters absorb oils and fines for sparkling clarity.",
                },
            ],
        },
    },
    {
        "slug": "l4-aeropress",
        "level": 4,
        "track": "intermediate",
        "order": 24,
        "duration_min": 6,
        "defect_tags": [],
        "diagram_key": None,
        "suggested_origin_code": "RW",
        "fr": {
            "title": "AeroPress : l'hybride ultra-polyvalent",
            "objective": "Exploiter la combinaison immersion + pression douce de l'AeroPress pour obtenir des tasses propres et reproductibles partout.",
            "summary": "Méthode standard vs inversée, temps d'infusion, pression douce et adaptabilité en voyage.",
            "sections": [
                {
                    "heading": "Immersion + filtration papier sous pression douce",
                    "body": "L'AeroPress combine la facilité indulgente de l'immersion (tout le café infuse au même rythme) avec la propreté d'un filtre papier pressé doucement (~0,5 à 1 bar, loin des 9 bars d'un espresso).",
                },
                {
                    "heading": "Méthode standard vs méthode inversée",
                    "body": "La méthode standard (piston inséré juste en haut pour créer un vide d'air qui stoppe le goutte-à-goutte) est sûre, propre et permet de préparer jusqu'à ~220–240 ml. La méthode inversée empêche tout écoulement prématuré mais exige de la prudence lors du retournement avec de l'eau brûlante.",
                },
                {
                    "heading": "Presser lentement, sans forcer",
                    "body": "Appuyer trop fort compacte la galette et augmente l'amertume sèche. Une pression douce et constante sur 25 à 35 secondes (et s'arrêter dès le premier sifflement d'air ou juste après selon votre goût) donne une tasse douce, ronde et très régulière.",
                },
            ],
            "example": "Recette polyvalente (type Hoffmann) : 11–12 g de café mouture moyennement fine, 200 g d'eau, infusion 2 min, léger tourbillon, repos 30 s, puis pression douce sur 30 s.",
            "common_mistakes": [
                "Presser de toutes ses forces en 5 secondes (projection dangereuse et tasse astringente).",
                "Attendre un « vrai espresso » de l'AeroPress : elle produit un excellent concentré rond, mais sans la pression ni la texture d'un espresso 9 bars.",
            ],
            "exercise": "Testez une recette AeroPress dans BaristApp avec un café fruité d'Afrique de l'Est (Rwanda ou Éthiopie) et comparez sa douceur avec votre V60 ou espresso.",
            "takeaways": [
                "L'AeroPress marie simplicité de l'immersion et clarté du filtre papier.",
                "Insérer légèrement le piston en haut crée un joint sous vide évitant la méthode inversée risquée.",
                "Pressez doucement sur ~30 s pour une tasse propre et équilibrée.",
            ],
            "sources": [
                "James Hoffmann — Ultimate AeroPress Technique",
                "Jonathan Gagné — AeroPress Immersion Physics",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "aeropress_press",
                    "question": "Comment faut-il appuyer sur le piston de l'AeroPress lors de l'extraction finale ?",
                    "options": [
                        "Le plus fort et vite possible en 5 secondes",
                        "Lentement et doucement sur environ 25–35 secondes",
                        "En pompant d'avant en arrière plusieurs fois",
                    ],
                    "answer_index": 1,
                    "explanation": "Une pression douce évite de compacter excessivement le lit et de forcer des fines amères à travers le filtre.",
                },
                {
                    "type": "true_false",
                    "concept": "aeropress_pressure",
                    "question": "Vrai ou faux : l'AeroPress développe les mêmes 9 bars de pression qu'une machine à espresso.",
                    "options": ["Vrai", "Faux"],
                    "answer_index": 1,
                    "explanation": "Faux : la pression manuelle sur une AeroPress reste autour de 0,5 à 1 bar, produisant un excellent café filtre ou concentré mais distinct d'un espresso.",
                },
            ],
        },
        "en": {
            "title": "AeroPress: Versatile Immersion & Gentle Pressure",
            "objective": "Combine immersion forgivingness with paper-filtered clarity for consistent AeroPress brews anywhere.",
            "summary": "Standard vs. inverted brewing, vacuum seal trick, gentle plunge, and repeatable recipes.",
            "sections": [
                {
                    "heading": "Immersion + Paper Filtration",
                    "body": "AeroPress pairs the even extraction of full immersion with clean paper filtration pressed gently (~0.5–1 bar, distinct from 9-bar espresso).",
                },
                {
                    "heading": "Standard vs. Inverted",
                    "body": "In standard mode, inserting the plunger slightly creates a vacuum seal that stops premature dripping safely — no hot-water flip required.",
                },
                {
                    "heading": "Plunge Gently",
                    "body": "Pressing gently over 25–35 seconds avoids compacting the bed and keeps harsh micro-fines out of your cup.",
                },
            ],
            "example": "Everyday recipe: 11–12 g medium-fine coffee, 200 g water, steep 2:00, gentle swirl, wait 30 s, press gently over 30 s.",
            "common_mistakes": [
                "Leaning full body weight onto the plunger in 5 seconds.",
                "Expecting true 9-bar espresso texture from an AeroPress.",
            ],
            "exercise": "Log an AeroPress brew in BaristApp using a washed East African coffee and compare its sweetness to pour-over.",
            "takeaways": [
                "AeroPress unites even immersion with paper clarity.",
                "A slight plunger seal stops dripping without risky inverted flips.",
                "Plunge gently over ~30 s.",
            ],
            "sources": [
                "James Hoffmann — Ultimate AeroPress Technique",
                "Jonathan Gagné — AeroPress Physics",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "aeropress_press",
                    "question": "How should you plunge an AeroPress at the end of steeping?",
                    "options": [
                        "As hard and fast as possible in 5 seconds",
                        "Slowly and steadily over ~25–35 seconds",
                        "By pumping up and down repeatedly",
                    ],
                    "answer_index": 1,
                    "explanation": "Gentle pressure prevents bed compaction and harsh sediment bypass.",
                },
                {
                    "type": "true_false",
                    "concept": "aeropress_pressure",
                    "question": "True or False: An AeroPress reaches the same 9 bars of pressure as an espresso machine.",
                    "options": ["True", "False"],
                    "answer_index": 1,
                    "explanation": "False — hand pressing generates roughly 0.5–1 bar.",
                },
            ],
        },
    },
    {
        "slug": "l4-french-press-moka",
        "level": 4,
        "track": "beginner",
        "order": 25,
        "duration_min": 6,
        "defect_tags": ["excessive_harsh"],
        "diagram_key": None,
        "suggested_origin_code": "ID",
        "fr": {
            "title": "French Press (cafetière à piston) et cafetière Moka",
            "objective": "Obtenir une French Press propre sans boue amère et une cafetière Moka douce sans goût brûlé.",
            "summary": "Décantation en immersion métallique et maîtrise thermique de la Moka italienne.",
            "sections": [
                {
                    "heading": "French Press : corps riche sans boue en tasse",
                    "body": "Le filtre métallique laisse passer les huiles aromatiques, offrant un corps généreux et velouté. Pour éviter les dépôts boueux : infusez 4 minutes (ratio ~1:15–1:16, mouture moyenne), cassez la croûte en surface avec une cuillère, écumez la mousse superficielle, attendez encore 4–5 minutes que les particules coulent au fond, puis abaissez le piston JUSTE à la surface (sans écraser le marc au fond) et versez doucement.",
                },
                {
                    "heading": "Cafetière Moka : éviter l'eau surchauffée",
                    "body": "La Moka utilise la pression de la vapeur (~1,5–2 bars) pour pousser l'eau à travers le café. Son pire ennemi est la surchauffe qui « crache » de la vapeur brûlante en fin d'extraction, rendant la tasse très amère.",
                },
                {
                    "heading": "Les 3 secrets d'une Moka délicieuse",
                    "body": "1) Remplissez la base d'eau déjà chaude (sous la valve de sécurité) pour réduire le temps passé sur le feu et éviter de cuire la mouture à sec. 2) Ne tassez JAMAIS le café dans le panier (juste nivelé, mouture fine-moyenne, plus grossière que l'espresso). 3) Feu doux et retirez dès que l'écoulement blondit ou commence à crachoter (refroidissez la base sous l'eau froide si besoin).",
                },
            ],
            "example": "Avec une eau préchauffée et un arrêt dès le début du crachotement, une Moka produit un café dense, chocolaté et doux, idéal pur ou avec du lait moussé.",
            "common_mistakes": [
                "Tasser le café dans une Moka comme dans un porte-filtre espresso (surpression et amertume).",
                "Laisser la Moka bouillir bruyamment jusqu'à la dernière goutte.",
                "Plonger brutalement le piston d'une French Press jusqu'au fond, remettant toute la boue en suspension.",
            ],
            "exercise": "Si vous avez une cafetière à piston ou une Moka, testez la technique améliorée ci-dessus et comparez la propreté en fin de tasse.",
            "takeaways": [
                "French Press : temps de décantation + piston arrêté en surface = corps riche et tasse propre.",
                "Moka : eau déjà chaude dans la base, café non tassé, feu doux, arrêt avant crachotement.",
                "Les filtres métalliques conservent les lipides pour un toucher de bouche plus ample.",
            ],
            "sources": [
                "James Hoffmann — Ultimate French Press & Moka Pot Guides",
                "Matteo D'Ottavio — Moka Pot Extraction Dynamics",
            ],
            "quiz": [
                {
                    "type": "error_id",
                    "concept": "moka_tamping",
                    "question": "Lors de la préparation d'une cafetière Moka, quelle pratique provoque surpression et goût brûlé/amer ?",
                    "options": [
                        "Préchauffer l'eau de la base",
                        "Tasser fermement le café dans le panier et laisser la cafetière crachoter à feu vif",
                        "Arrêter la chauffe dès que le débit devient clair",
                    ],
                    "answer_index": 1,
                    "explanation": "En Moka, le café ne doit jamais être tassé et la chauffe douce doit être stoppée avant la vapeur brûlante de fin d'extraction.",
                },
                {
                    "type": "mcq",
                    "concept": "french_press_clean",
                    "question": "Comment limiter au maximum la boue (fines) au fond de la tasse avec une French Press ?",
                    "options": [
                        "En laissant décanter quelques minutes après avoir cassé la croûte et en arrêtant le piston juste à la surface",
                        "En pressant le piston d'un coup sec au bout de 30 secondes",
                        "En moulant aussi fin que du café turc",
                    ],
                    "answer_index": 0,
                    "explanation": "La gravité fait tomber les particules au fond ; ne pas écraser le lit évite de les remettre en suspension.",
                },
            ],
        },
        "en": {
            "title": "French Press & Moka Pot Mastery",
            "objective": "Brew clean, silt-free French Press and sweet, non-scorched Moka Pot coffee.",
            "summary": "Settling technique for metal-mesh immersion and thermal control for stovetop Moka pots.",
            "sections": [
                {
                    "heading": "French Press: Full Body Without Mud",
                    "body": "Metal mesh keeps aromatic oils for rich mouthfeel. Steep 4 min (~1:15–1:16, medium grind), break the crust, skim surface foam, wait 4–5 minutes for silt to settle, rest the plunger just at the surface without disturbing the bed, and pour gently.",
                },
                {
                    "heading": "Moka Pot: Controlling Heat & Steam",
                    "body": "Moka pots push water up via steam pressure (~1.5–2 bar). Overheating scorches grounds and causes violent sputtering that extracts harsh bitterness.",
                },
                {
                    "heading": "Three Keys to Sweet Moka Coffee",
                    "body": "1) Start with hot water in the lower chamber (below the safety valve) so grounds don't bake on the stove. 2) Never tamp the basket — level gently with medium-fine grounds (coarser than espresso). 3) Use gentle heat and pull off the stove as soon as flow blonds or sputters.",
                },
            ],
            "example": "Hot starting water + low heat + stopping before sputtering turns a Moka pot into a sweet, chocolaty brewer.",
            "common_mistakes": [
                "Tamping Moka pot grounds like an espresso puck.",
                "Letting the Moka boil violently until dry.",
                "Slamming a French Press plunger straight to the bottom.",
            ],
            "exercise": "Try either the settling French Press method or hot-water Moka technique and log the improvement in BaristApp.",
            "takeaways": [
                "French Press: let grounds settle and hold plunger at the surface for clean body.",
                "Moka Pot: hot base water, untamped grounds, gentle heat, stop before sputtering.",
                "Metal filtration retains coffee oils for richer texture.",
            ],
            "sources": [
                "James Hoffmann — Ultimate French Press & Moka Pot Guides",
            ],
            "quiz": [
                {
                    "type": "error_id",
                    "concept": "moka_tamping",
                    "question": "Which Moka pot habit commonly produces harsh, burnt-tasting coffee?",
                    "options": [
                        "Starting with hot water in the base",
                        "Tamping the coffee tightly and letting the pot sputter on high heat",
                        "Removing the pot from heat as flow blonds",
                    ],
                    "answer_index": 1,
                    "explanation": "Never tamp a Moka basket and cut heat before scalding steam sputters through.",
                },
                {
                    "type": "mcq",
                    "concept": "french_press_clean",
                    "question": "How do you keep a French Press cup clean with minimal sediment?",
                    "options": [
                        "Break the crust, let fines settle for several minutes, and rest the plunger just at the surface",
                        "Plunge hard after 30 seconds",
                        "Grind Turkish-fine",
                    ],
                    "answer_index": 0,
                    "explanation": "Gravity settles fine particles cleanly when you avoid disturbing the bottom bed.",
                },
            ],
        },
    },
    {
        "slug": "l4-cold-brew",
        "level": 4,
        "track": "beginner",
        "order": 26,
        "duration_min": 5,
        "defect_tags": [],
        "diagram_key": None,
        "suggested_origin_code": "GT",
        "fr": {
            "title": "Cold Brew et café glacé : extraction à froid vs flash brew",
            "objective": "Préparer un Cold Brew propre et comprendre la différence sensorielle avec le café filtre glacé (Japanese Iced Coffee).",
            "summary": "Infusion lente à froid (12–18 h), ratios prêt-à-boire vs concentré, conservation et alternative flash brew.",
            "sections": [
                {
                    "heading": "La chimie de l'extraction à froid",
                    "body": "L'eau froide ou ambiante extrait beaucoup plus lentement certains acides vifs et composés volatils aromatiques. Résultat : un Cold Brew (12 à 18 heures de macération, mouture grossière) est très doux, chocolaté, rond et faible en acidité perçue, avec une grande buvabilité.",
                },
                {
                    "heading": "Ratios Cold Brew : prêt-à-boire vs concentré",
                    "body": "Pour un Cold Brew prêt à boire directement sur glaçons : visez autour de 1:10 à 1:12 (ex. 80 g pour 900 ml d'eau). Pour un concentré à diluer 1:1 avec eau ou lait : 1:5 à 1:7. Filtrez idéalement en deux temps (passoire puis filtre papier) pour une tasse cristalline qui se conserve 4–5 jours au frais.",
                },
                {
                    "heading": "L'alternative aromatique : le Flash Brew (Japanese Iced Coffee)",
                    "body": "Si vous adorez les notes florales et agrumes d'un Éthiopie ou Kenya en version glacée, infusez un V60 chaud directement au-dessus de 35–40 % de votre poids d'eau en glaçons : la chaleur extrait les arômes vifs et la glace les fige instantanément !",
                },
            ],
            "example": "Flash Brew V60 : 18 g de café, 110 g de glaçons dans la carafe, puis 190 g d'eau chaude versée en V60 (total 300 g, ratio 1:16,7).",
            "common_mistakes": [
                "Infuser un Cold Brew pendant 36–48 h à température ambiante (goût boisé, oxydé et fermenté).",
                "Utiliser une mouture trop fine qui rend la filtration interminable et la tasse trouble.",
            ],
            "exercise": "Testez un Cold Brew (14 h au frais) OU un Flash Brew V60 sur glace et notez les différences d'acidité et d'arômes dans BaristApp.",
            "takeaways": [
                "Cold Brew (12–18 h, mouture grossière) : très doux, rond, chocolaté, faible acidité perçue.",
                "Ratio ~1:10–1:12 prêt-à-boire, ou 1:5–1:7 en concentré à diluer.",
                "Flash Brew (filtre chaud sur glaçons) préserve mieux les arômes floraux et agrumes.",
            ],
            "sources": [
                "James Hoffmann — Iced Filter Coffee & Cold Brew",
                "Rao & Fuller (2018) — Scientific Reports on Cold Brew Chemistry",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "cold_brew_vs_flash",
                    "question": "Vous avez un Éthiopie lavé très floral et citronné et souhaitez le boire glacé tout en préservant un maximum d'arômes vifs. Quelle méthode privilégier ?",
                    "options": [
                        "Un Cold Brew de 24 h",
                        "Un Flash Brew (V60 extrait à chaud directement sur des glaçons)",
                        "Laisser refroidir un espresso 3 heures sur le comptoir",
                    ],
                    "answer_index": 1,
                    "explanation": "L'extraction à chaud du Flash Brew dissout les arômes floraux et agrumes volatils que l'eau froide peine à extraire, puis les fixe immédiatement sur la glace.",
                },
                {
                    "type": "ratio_calc",
                    "concept": "cold_brew_ratio",
                    "question": "Pour préparer 1 000 g de Cold Brew prêt à boire au ratio 1:10, quelle masse de café moulu grossièrement devez-vous peser ?",
                    "options": ["50 g", "100 g", "200 g"],
                    "answer_index": 1,
                    "explanation": "1 000 g ÷ 10 = 100 g de café.",
                },
            ],
        },
        "en": {
            "title": "Cold Brew & Iced Coffee: Cold Steep vs. Flash Brew",
            "objective": "Make clean Cold Brew and understand when Japanese-style Flash Brew preserves more aromatics.",
            "summary": "12–18 h cold immersion, ready-to-drink vs. concentrate ratios, filtration, and iced pour-over.",
            "sections": [
                {
                    "heading": "Cold Extraction Chemistry",
                    "body": "Cold water extracts sharp acids and bright volatile aromatics much more slowly, yielding a smooth, chocolaty, low-acidity beverage over 12–18 hours of coarse steeping.",
                },
                {
                    "heading": "Cold Brew Ratios & Clean Filtration",
                    "body": "Use ~1:10–1:12 for ready-to-drink cold brew, or 1:5–1:7 for a concentrate to dilute with water or milk. Filtering through paper yields a clean brew that keeps 4–5 days refrigerated.",
                },
                {
                    "heading": "Flash Brew (Japanese Iced Coffee)",
                    "body": "Brewing hot pour-over directly onto 35–40% of your total water weight as ice extracts sparkling floral/citrus notes and locks them in instantly.",
                },
            ],
            "example": "Flash Brew V60: 18 g coffee, 110 g ice in the server, 190 g hot water poured over (300 g total, 1:16.7).",
            "common_mistakes": [
                "Steeping cold brew for 36+ hours at room temperature (woody, oxidized flavors).",
                "Grinding too fine and clogging filtration.",
            ],
            "exercise": "Brew either a 14-hour Cold Brew or a Flash Brew V60 and log tasting notes in BaristApp.",
            "takeaways": [
                "Cold Brew (12–18 h, coarse): smooth, sweet, chocolate-leaning, gentle acidity.",
                "Ready-to-drink ~1:10–1:12; concentrate ~1:5–1:7.",
                "Flash Brew preserves delicate floral and citrus aromatics far better.",
            ],
            "sources": [
                "James Hoffmann — Iced Filter & Cold Brew",
                "Rao & Fuller (2018) — Scientific Reports",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "cold_brew_vs_flash",
                    "question": "You want to serve a bright floral washed Ethiopian coffee iced while keeping maximum aromatics. Which method works best?",
                    "options": [
                        "24-hour Cold Brew",
                        "Flash Brew (hot pour-over brewed directly onto ice)",
                        "Leaving hot espresso on the counter for 3 hours",
                    ],
                    "answer_index": 1,
                    "explanation": "Hot water extracts bright aromatics that cold water leaves behind, and ice chills them immediately.",
                },
                {
                    "type": "ratio_calc",
                    "concept": "cold_brew_ratio",
                    "question": "To brew 1,000 g of ready-to-drink Cold Brew at a 1:10 ratio, how much coarse coffee do you weigh?",
                    "options": ["50 g", "100 g", "200 g"],
                    "answer_index": 1,
                    "explanation": "1,000 g ÷ 10 = 100 g of coffee.",
                },
            ],
        },
    },
    {
        "slug": "l4-filter-ratios",
        "level": 4,
        "track": "intermediate",
        "order": 27,
        "duration_min": 5,
        "defect_tags": ["watery"],
        "diagram_key": None,
        "suggested_origin_code": "CO",
        "fr": {
            "title": "Ratios et recettes en méthodes douces",
            "objective": "Choisir et convertir librement des ratios filtre (g/L ou 1:X) selon la méthode et la concentration souhaitée.",
            "summary": "Passer de 60 g/L (1:16,7) à 70 g/L (1:14,3), adapter une recette à n'importe quel volume d'eau.",
            "sections": [
                {
                    "heading": "Lire les ratios en méthodes douces",
                    "body": "En filtre, on utilise deux notations équivalentes : en grammes par litre (ex. 60 g/L) ou en ratio 1:X (1 000 ÷ 60 ≈ 1:16,7). Plus le second chiffre est petit (1:14), plus la boisson est concentrée ; plus il est grand (1:18), plus elle est légère et ouverte.",
                },
                {
                    "heading": "Repères de départ (sans dogme)",
                    "body": "Percolation (V60, Chemex) : 55 à 65 g/L (1:15,5 à 1:18). Immersion (French Press, AeroPress standard) : 60 à 70 g/L (1:14,3 à 1:16,7), car l'immersion extrait légèrement moins efficacement à quantité d'eau égale.",
                },
                {
                    "heading": "Adapter à l'échelle (1 tasse vs carafe)",
                    "body": "Quand vous doublez une recette (ex. 15 g → 30 g en V60), le lit de café devient deux fois plus épais et oppose davantage de résistance hydraulique : pensez à ouvrir légèrement la mouture pour conserver un temps d'écoulement équilibré !",
                },
            ],
            "example": "Pour 300 g d'eau à 60 g/L : 0,3 × 60 = 18 g de café (ratio 1:16,7).",
            "common_mistakes": [
                "Garder exactement la même mouture fine quand on passe d'un V60 1 tasse (15 g) à une carafe 40 g (temps d'écoulement doublé et amertume).",
                "Mesurer le café filtre à la cuillère au lieu de la balance (la densité varie fortement selon la torréfaction).",
            ],
            "exercise": "Testez deux ratios sur le même café filtre (ex. 1:15 vs 1:17) pour découvrir votre zone de concentration préférée.",
            "takeaways": [
                "60 g/L équivaut à un ratio 1:16,7 (repère classique en percolation).",
                "L'immersion demande souvent légèrement plus de café (~65 g/L) pour une force équivalente.",
                "Plus la dose totale augmente en pour-over, plus il faut ouvrir légèrement la mouture.",
            ],
            "sources": [
                "SCA Golden Cup Standard (contexte historique)",
                "Jonathan Gagné — The Physics of Filter Coffee",
            ],
            "quiz": [
                {
                    "type": "ratio_calc",
                    "concept": "filter_ratio_math",
                    "question": "Vous voulez préparer 500 g de café filtre à la concentration de 60 g/L. Quelle dose de café devez-vous peser ?",
                    "options": ["20 g", "30 g", "40 g"],
                    "answer_index": 1,
                    "explanation": "0,5 L × 60 g/L = 30 g de café (ratio 1:16,7).",
                },
                {
                    "type": "scenario",
                    "concept": "filter_scaling",
                    "question": "Vous passez d'un V60 solo (15 g / 250 g) à un V60 duo (30 g / 500 g) avec le même café. Comment ajuster probablement la mouture ?",
                    "options": [
                        "Ouvrir légèrement la mouture car un lit plus profond ralentit l'écoulement",
                        "Moudre beaucoup plus fin",
                        "Ne pas faire de bloom",
                    ],
                    "answer_index": 0,
                    "explanation": "Un lit de café plus épais crée plus de résistance ; ouvrir légèrement la mouture préserve un écoulement propre sans sur-extraction.",
                },
            ],
        },
        "en": {
            "title": "Filter Ratios & Recipe Scaling",
            "objective": "Convert comfortably between g/L and 1:X ratios and scale filter recipes without over-extracting.",
            "summary": "60 g/L (1:16.7) vs. 70 g/L (1:14.3), immersion vs. percolation efficiency, and scaling grind with batch size.",
            "sections": [
                {
                    "heading": "Reading Filter Ratios",
                    "body": "Filter recipes use g/L (e.g., 60 g/L) or 1:X (1000 ÷ 60 ≈ 1:16.7). Smaller X (1:14) = stronger; larger X (1:18) = lighter and more tea-like.",
                },
                {
                    "heading": "Flexible Benchmarks",
                    "body": "Percolation (V60, Chemex): ~55–65 g/L (1:15.5–1:18). Immersion (French Press, AeroPress): ~60–70 g/L (1:14.3–1:16.7) because steeped water saturates with solubles.",
                },
                {
                    "heading": "Scaling Up Batch Size",
                    "body": "Doubling a pour-over recipe (15 g → 30 g) creates a deeper bed with greater resistance — coarsen your grind slightly to keep drawdown balanced.",
                },
            ],
            "example": "For 300 g water at 60 g/L: 0.3 × 60 = 18 g coffee (1:16.7).",
            "common_mistakes": [
                "Keeping single-cup fine grind when brewing a large carafe.",
                "Scooping beans by volume despite wide density differences across roasts.",
            ],
            "exercise": "Brew your next filter coffee at 1:15 and 1:17 on consecutive mornings and note which strength you prefer.",
            "takeaways": [
                "60 g/L equals 1:16.7 (versatile pour-over benchmark).",
                "Immersion typically prefers slightly higher dose (~65 g/L) for matching strength.",
                "Larger pour-over beds generally need slightly coarser grinds.",
            ],
            "sources": [
                "Jonathan Gagné — The Physics of Filter Coffee",
                "Barista Hustle — Brew Ratios",
            ],
            "quiz": [
                {
                    "type": "ratio_calc",
                    "concept": "filter_ratio_math",
                    "question": "You want to brew 500 g of filter coffee at 60 g/L. How many grams of coffee do you weigh?",
                    "options": ["20 g", "30 g", "40 g"],
                    "answer_index": 1,
                    "explanation": "0.5 L × 60 g/L = 30 g (1:16.7).",
                },
                {
                    "type": "scenario",
                    "concept": "filter_scaling",
                    "question": "Scaling a V60 from 15 g/250 g up to 30 g/500 g: how should grind size generally change?",
                    "options": [
                        "Slightly coarser to compensate for the deeper bed resistance",
                        "Much finer",
                        "Skip blooming",
                    ],
                    "answer_index": 0,
                    "explanation": "Deeper coffee beds slow drawdown; coarsening slightly prevents stalling and bitterness.",
                },
            ],
        },
    },
    {
        "slug": "l4-filter-variables",
        "level": 4,
        "track": "advanced",
        "order": 28,
        "duration_min": 6,
        "defect_tags": ["unpleasant_sharp", "excessive_harsh", "astringent_dry"],
        "diagram_key": None,
        "suggested_origin_code": "KE",
        "fr": {
            "title": "Température, agitation et mouture en méthodes douces",
            "objective": "Piloter les trois leviers physiques du filtre pour diagnostiquer et corriger immédiatement toute tasse déséquilibrée.",
            "summary": "Hauteur de versement, turbulence, migration des fines, température selon la torréfaction et finesse de mouture.",
            "sections": [
                {
                    "heading": "La mouture : levier principal",
                    "body": "Plus fin = extraction plus poussée et écoulement plus lent ; plus grossier = extraction plus douce et écoulement rapide. Si votre filtre est acide/aqueux, affinez légèrement ; s'il est sec/amer ou colmate, ouvrez la mouture.",
                },
                {
                    "heading": "L'agitation : amie ou ennemie ?",
                    "body": "La turbulence (hauteur du bec de bouilloire, nombre de versements, tourbillon/swirl) brasse le lit et accélère l'extraction. Trop d'agitation fait toutefois migrer les fines particules vers le papier, colmatant le filtre et ajoutant de l'astringence — surtout sur les cafés éthiopiens denses !",
                },
                {
                    "heading": "La température en filtre",
                    "body": "Torréfaction claire : 94–99 °C (eau juste après ébullition pour maximiser la douceur fruitée). Torréfaction medium : 90–94 °C. Torréfaction foncée ou café anaérobie très soluble : 86–90 °C pour éviter l'amertume grillée.",
                },
            ],
            "example": "Si un Éthiopie V60 met 4 min 30 à s'écouler et paraît sec : réduisez le nombre de versements (moins d'agitation) et ouvrez la mouture d'un ou deux crans.",
            "common_mistakes": [
                "Verser de très haut en créant des éclaboussures qui font migrer les fines au fond du filtre.",
                "Utiliser systématiquement 85 °C sur des cafés très clairs qui restent alors sous-extraits et acides.",
            ],
            "exercise": "Préparez deux V60 identiques en faisant varier uniquement le nombre de versements (1 grand versement lent vs 4 petits versements agités) pour goûter l'effet pur de l'agitation.",
            "takeaways": [
                "Mouture = levier n°1 ; agitation = accélérateur à doser avec finesse (attention aux fines).",
                "Eau très chaude (94–99 °C) pour les filtres clairs ; plus basse (86–92 °C) pour foncés ou anaérobies.",
                "Un débit ralenti + astringence signale souvent une migration des fines due à trop d'agitation ou une mouture trop fine.",
            ],
            "sources": [
                "Jonathan Gagné — Agitation & Fines Migration",
                "Lance Hedrick — Pour-Over Dialing",
            ],
            "quiz": [
                {
                    "type": "extraction_analysis",
                    "concept": "fines_migration",
                    "question": "Votre V60 d'Éthiopie stagne soudainement à la fin (écoulement > 4 min 30) et la tasse est sèche et amère. Quelle cause est très probable ?",
                    "options": [
                        "Une mouture trop fine et/ou une agitation excessive ayant fait migrer les fines qui colmatent le filtre papier",
                        "Une eau pas assez chaude",
                        "Un ratio trop court",
                    ],
                    "answer_index": 0,
                    "explanation": "Les grains éthiopiens denses génèrent davantage de fines ; trop d'agitation les colle au papier et bloque l'écoulement.",
                },
                {
                    "type": "mcq",
                    "concept": "filter_temp_light",
                    "question": "Pour extraire pleinement la douceur d'un filtre torréfié très clair, quelle plage de température d'eau est souvent la plus efficace ?",
                    "options": ["75–80 °C", "94–99 °C", "60 °C"],
                    "answer_index": 1,
                    "explanation": "Les torréfactions claires sont peu poreuses et profitent pleinement d'une eau bien chaude (94–99 °C) en filtre.",
                },
            ],
        },
        "en": {
            "title": "Temperature, Agitation & Grind in Filter Brewing",
            "objective": "Use grind, agitation, and brew temperature cleanly to troubleshoot any pour-over.",
            "summary": "Pour height, turbulence, fines migration, roast-matched temperature, and grind adjustments.",
            "sections": [
                {
                    "heading": "Grind Size First",
                    "body": "Finer raises extraction and slows drawdown; coarser lowers extraction and speeds flow. Sour/thin? Go slightly finer. Dry/bitter/stalled? Go coarser.",
                },
                {
                    "heading": "Agitation: Helpful Until Fines Migrate",
                    "body": "Higher pours, extra pulses, and swirls boost extraction — but excessive agitation drives fine particles into the paper filter, stalling drawdown and adding dry astringency (especially with dense Ethiopian beans).",
                },
                {
                    "heading": "Filter Water Temperature",
                    "body": "Light roasts: 94–99 °C. Medium roasts: 90–94 °C. Dark or highly soluble anaerobic lots: 86–90 °C to keep sweetness clean.",
                },
            ],
            "example": "If an Ethiopian V60 stalls past 4:30 and tastes dry, cut back to fewer, gentler pours and coarsen the grind slightly.",
            "common_mistakes": [
                "Pouring aggressively from high up and clogging the paper with fines.",
                "Brewing ultra-light roasts at 85 °C and wondering why they taste sour.",
            ],
            "exercise": "Brew two pour-overs keeping grind and ratio fixed, changing only pour structure (1 slow pour vs. 4 vigorous pulses), and taste the impact of agitation.",
            "takeaways": [
                "Grind is your primary dial; agitation boosts extraction but risks clogging fines.",
                "Hotter water (94–99 °C) shines on light roasts; cooler water (86–92 °C) tames dark/anaerobic lots.",
                "Stalled drawdown + dryness signals fines migration or overly fine grind.",
            ],
            "sources": [
                "Jonathan Gagné — Physics of Filter Coffee",
                "Lance Hedrick — Pour-Over Dialing",
            ],
            "quiz": [
                {
                    "type": "extraction_analysis",
                    "concept": "fines_migration",
                    "question": "Your Ethiopian V60 stalls past 4:30 and tastes dry/bitter. What likely happened?",
                    "options": [
                        "Overly fine grind and/or excess agitation pushed fines into the paper filter, clogging flow",
                        "Water was too cool",
                        "Bloom was too short",
                    ],
                    "answer_index": 0,
                    "explanation": "Dense Ethiopian beans produce fines that clog paper when over-agitated.",
                },
                {
                    "type": "mcq",
                    "concept": "filter_temp_light",
                    "question": "Which water temperature range works well for extracting sweetness from very light filter roasts?",
                    "options": ["75–80 °C", "94–99 °C", "60 °C"],
                    "answer_index": 1,
                    "explanation": "Dense light roasts generally benefit from very hot water (94–99 °C) in pour-over.",
                },
            ],
        },
    },
    # =========================================================================
    # LEVEL 5 — SCIENCE DU CAFÉ / COFFEE SCIENCE (6 lessons)
    # =========================================================================
    {
        "slug": "l5-solubility-extraction",
        "level": 5,
        "track": "advanced",
        "order": 29,
        "duration_min": 6,
        "defect_tags": [],
        "diagram_key": None,
        "suggested_origin_code": "ET",
        "fr": {
            "title": "Solubilité et physique de l'extraction",
            "objective": "Comprendre la part réellement soluble du grain torréfié et les mécanismes de diffusion et de percolation.",
            "summary": "Les ~28–30 % de matière soluble, diffusion vs convection, et pourquoi l'homogénéité prime sur le chiffre brut.",
            "sections": [
                {
                    "heading": "Ce qui peut réellement se dissoudre",
                    "body": "Un grain de café torréfié se compose d'environ 70 % de cellulose et structures insolubles (le marc restant) et d'environ 28 à 30 % de composés solubles (acides, sucres, caféine, lipides émulsionnés, composés aromatiques). On ne cherche jamais à extraire les 30 % complets : au-delà d'un certain seuil (souvent autour de 18–23 % selon la méthode et le café), les molécules les plus amères et astringentes dominent.",
                },
                {
                    "heading": "Diffusion vs Convection",
                    "body": "En immersion, les solubles migrent lentement par diffusion jusqu'à équilibre de concentration entre l'intérieur du grain et l'eau. En percolation et espresso, l'écoulement renouvelle sans cesse l'eau autour des particules (convection), ce qui rend l'extraction plus rapide mais aussi beaucoup plus sensible au channeling !",
                },
                {
                    "heading": "Homogénéité d'extraction",
                    "body": "Une moyenne de 20 % composée d'une moitié à 15 % et d'une moitié à 25 % goûte bien moins bon qu'une extraction uniforme à 20 % : la régularité de mouture et de préparation du lit est donc le vrai secret scientifique d'une tasse sucrée.",
                },
            ],
            "example": "C'est parce que la cellulose (70 %) reste dans le filtre que 18 g de café sec donnent environ 36 g d'espresso contenant ~3,6 g de matière dissoute (le reste étant de l'eau).",
            "common_mistakes": [
                "Penser qu'un café plus fort (plus concentré) est nécessairement plus extrait.",
                "Ignorer l'homogénéité au profit de la seule recherche d'un rendement élevé.",
            ],
            "exercise": "Observez le débit moyen (g/s) calculé par BaristApp sur vos 5 dernières extractions : une grande variation à réglages identiques signale une hétérogénéité de préparation.",
            "takeaways": [
                "Seuls ~28–30 % du grain torréfié sont solubles ; le reste est de la fibre insoluble.",
                "L'homogénéité d'extraction (peu de channeling, mouture régulière) compte autant que le niveau moyen.",
                "Immersion = diffusion douce et régulière ; percolation = convection rapide mais sensible à la distribution.",
            ],
            "sources": [
                "Jonathan Gagné — The Physics of Filter Coffee",
                "Britta Folmer — The Craft and Science of Coffee",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "coffee_solubility_pct",
                    "question": "Environ quelle proportion maximale de la masse d'un grain de café torréfié est réellement soluble dans l'eau ?",
                    "options": ["Environ 5 %", "Environ 28 à 30 %", "Environ 90 %"],
                    "answer_index": 1,
                    "explanation": "Environ 70 % du grain est constitué de cellulose insoluble (le marc) ; seuls ~28–30 % peuvent être dissous.",
                },
                {
                    "type": "true_false",
                    "concept": "extraction_uniformity",
                    "question": "Vrai ou faux : deux tasses ayant exactement le même rendement moyen d'extraction ont forcément le même goût.",
                    "options": ["Vrai", "Faux"],
                    "answer_index": 1,
                    "explanation": "Faux ! Une extraction hétérogène (avec channeling) mélange zones sous-extraites et sur-extraites pour une même moyenne mathématique, mais un goût bien moins harmonieux.",
                },
            ],
        },
        "en": {
            "title": "Solubility & Extraction Physics",
            "objective": "Understand how much of roasted coffee is soluble and why extraction evenness beats raw numbers.",
            "summary": "~28–30% soluble mass, diffusion vs. convection, and why uniformity creates sweetness.",
            "sections": [
                {
                    "heading": "What Actually Dissolves",
                    "body": "Roughly 70% of a roasted coffee bean is insoluble woody cellulose (spent grounds); only ~28–30% is water-soluble. Brewing aims for the sweet spot (often ~18–23% depending on coffee and method) before bitter/astringent late-extracting compounds take over.",
                },
                {
                    "heading": "Diffusion vs. Convection",
                    "body": "Immersion relies largely on gentle diffusion until concentrations equalize. Percolation and espresso continuously flush particles with fresh solvent, extracting faster while becoming much more vulnerable to channeling.",
                },
                {
                    "heading": "Extraction Uniformity",
                    "body": "An uneven brew averaging 20% (half 15%, half 25%) tastes noticeably worse than a uniform 20% extraction — which is why grind quality and even bed prep matter so deeply.",
                },
            ],
            "example": "An 18 g espresso yielding 36 g contains ~3.6 g of dissolved coffee solids suspended in ~32.4 g of water.",
            "common_mistakes": [
                "Confusing higher strength (concentration) with higher extraction yield.",
                "Chasing high extraction numbers while ignoring channeling.",
            ],
            "exercise": "Inspect the average flow rate (g/s) across your last 5 BaristApp shots — wide swings at identical settings point to prep inconsistency.",
            "takeaways": [
                "Only ~28–30% of roasted coffee is soluble.",
                "Evenness of extraction is as critical as total extraction level.",
                "Immersion is forgiving (diffusion); percolation is efficient but sensitive (convection).",
            ],
            "sources": [
                "Jonathan Gagné — The Physics of Filter Coffee",
                "Britta Folmer — The Craft and Science of Coffee",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "coffee_solubility_pct",
                    "question": "Roughly what maximum percentage of a roasted coffee bean's dry mass is water-soluble?",
                    "options": ["~5%", "~28–30%", "~90%"],
                    "answer_index": 1,
                    "explanation": "About 70% is insoluble cellulose fiber; only ~28–30% can dissolve.",
                },
                {
                    "type": "true_false",
                    "concept": "extraction_uniformity",
                    "question": "True or False: Two cups with identical average extraction yield must taste identical.",
                    "options": ["True", "False"],
                    "answer_index": 1,
                    "explanation": "False — uneven extraction mixes sour and bitter extremes to reach the same average while tasting far worse.",
                },
            ],
        },
    },
    {
        "slug": "l5-tds-ey",
        "level": 5,
        "track": "advanced",
        "order": 30,
        "duration_min": 6,
        "defect_tags": [],
        "diagram_key": None,
        "suggested_origin_code": "PA",
        "fr": {
            "title": "TDS et rendement d'extraction (EY%)",
            "objective": "Distinguer force (TDS%) et rendement d'extraction (EY%) et comprendre pourquoi un réfractomètre réel est indispensable pour calculer l'EY%.",
            "summary": "Définition du TDS, formule EY% ≈ (Poids liquide × TDS%) ÷ Dose, et limites de la réfractométrie.",
            "sections": [
                {
                    "heading": "TDS (Total Dissolved Solids) = Force / Concentration",
                    "body": "Le TDS indique le pourcentage massique de matière sèche dissoute dans votre boisson. Un café filtre titre typiquement entre 1,2 % et 1,6 % de TDS (plus de 98 % d'eau !), tandis qu'un espresso concentre souvent entre 8 % et 12 % de TDS.",
                },
                {
                    "heading": "EY% (Extraction Yield) = Ce que vous avez extrait du grain",
                    "body": "Le rendement d'extraction mesure la fraction de la dose sèche qui s'est dissoute dans la tasse : EY% ≈ (Poids boisson × TDS%) ÷ Dose. Par exemple, 36 g d'espresso à 10 % de TDS issus de 18 g de café donnent EY% = (36 × 10) ÷ 18 = 20 %.",
                },
                {
                    "heading": "Rigueur scientifique : jamais d'EY% sans mesure TDS réelle",
                    "body": "Il est physiquement impossible de deviner le TDS ou l'EY% uniquement à partir de la dose, du poids et du temps : deux cafés ou deux moulins différents à 18 g → 36 g en 28 s peuvent avoir des EY% très éloignés. C'est pourquoi BaristApp n'invente JAMAIS un EY% fictif sans mesure réelle au réfractomètre !",
                },
            ],
            "example": "Un lungo 1:3 a un TDS (force) plus bas qu'un ristretto 1:1,5, mais un EY% (rendement d'extraction) nettement plus élevé car davantage d'eau a lavé la même dose de café.",
            "common_mistakes": [
                "Estimer ou inventer un EY% sans réfractomètre calibré.",
                "Confondre un espresso intense/sirupeux (haut TDS) avec un espresso surextrait (haut EY%).",
            ],
            "exercise": "Calculez mentalement (ou sur papier) la différence entre un ristretto 1:1,5 (haut TDS, bas EY%) et un lungo 1:3 (bas TDS, haut EY%) puis vérifiez vos préférences en dégustation.",
            "takeaways": [
                "TDS% = force/concentration (~1,3 % en filtre, ~9–10 % en espresso).",
                "EY% = (Poids en tasse × TDS%) ÷ Dose — impossible à connaître sans vraie mesure TDS.",
                "Un outil utile de mesure, mais le palais reste toujours le juge final.",
            ],
            "sources": [
                "VST / Coffee Tools — Refractometry",
                "Scott Rao — Espresso Extraction: Measurement and Mastery",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "ey_requires_tds",
                    "question": "Peut-on calculer un rendement d'extraction exact (EY%) uniquement à partir de la dose, du poids en tasse et du chronomètre ?",
                    "options": [
                        "Oui, grâce à une formule universelle",
                        "Non, le calcul de l'EY% exige une mesure réelle de TDS au réfractomètre",
                        "Oui, uniquement si le temps est de 27 secondes",
                    ],
                    "answer_index": 1,
                    "explanation": "Sans mesure réelle du TDS (réfractomètre), l'EY% ne peut pas être calculé : BaristApp n'invente jamais d'EY%.",
                },
                {
                    "type": "ratio_calc",
                    "concept": "ey_formula_math",
                    "question": "Avec un réfractomètre, vous mesurez un TDS réel de 10 % sur un espresso de 36 g préparé avec 18 g de café. Quel est l'EY% ?",
                    "options": ["15 %", "20 %", "25 %"],
                    "answer_index": 1,
                    "explanation": "EY% = (36 × 10 %) ÷ 18 = 20 %.",
                },
            ],
        },
        "en": {
            "title": "TDS & Extraction Yield (EY%)",
            "objective": "Separate strength (TDS%) from Extraction Yield (EY%) and understand why real refractometer TDS is mandatory.",
            "summary": "TDS definitions, EY% ≈ (Yield × TDS%) ÷ Dose, and honest measurement limits.",
            "sections": [
                {
                    "heading": "TDS (Total Dissolved Solids) = Brew Strength",
                    "body": "TDS measures beverage concentration. Filter coffee typically sits around 1.2–1.6% TDS (>98% water!), while espresso sits around 8–12% TDS.",
                },
                {
                    "heading": "EY% (Extraction Yield) = How Much You Dissolved",
                    "body": "EY% tracks what percentage of your dry coffee dose ended up in the cup: EY% ≈ (Yield × TDS%) ÷ Dose. For example, 36 g espresso at 10% TDS from 18 g dose yields (36 × 10) ÷ 18 = 20% EY.",
                },
                {
                    "heading": "Scientific Honesty: Never Fabricate EY% Without TDS",
                    "body": "You cannot deduce EY% from dose, yield, and time alone because roast, varietal, and grind change solubility wildly. BaristApp therefore NEVER invents EY% without an actual TDS measurement.",
                },
            ],
            "example": "A 1:3 lungo has lower strength (TDS) than a 1:1.5 ristretto yet higher extraction yield (EY%) because more water passed through the same dose.",
            "common_mistakes": [
                "Guessing EY% without a calibrated refractometer.",
                "Equating high strength (TDS) with over-extraction (EY%).",
            ],
            "exercise": "Compare a short shot (high TDS, lower EY) and a longer shot (lower TDS, higher EY) to feel the distinction between strength and extraction.",
            "takeaways": [
                "TDS% = strength (~1.3% filter, ~9–10% espresso).",
                "EY% requires an actual TDS reading: EY% = (Yield × TDS%) ÷ Dose.",
                "Numbers diagnose consistency; your palate always judges quality.",
            ],
            "sources": [
                "Scott Rao — Espresso Extraction",
                "Jonathan Gagné — Refractometry & Coffee",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "ey_requires_tds",
                    "question": "Can exact Extraction Yield (EY%) be calculated solely from dose, yield, and shot time?",
                    "options": [
                        "Yes, with a universal formula",
                        "No, EY% strictly requires a real TDS reading from a refractometer",
                        "Yes, if shot time is 27 seconds",
                    ],
                    "answer_index": 1,
                    "explanation": "BaristApp strictly refuses to fabricate EY% without a real TDS measurement.",
                },
                {
                    "type": "ratio_calc",
                    "concept": "ey_formula_math",
                    "question": "A refractometer reads 10% TDS on a 36 g espresso pulled from an 18 g dose. What is the EY%?",
                    "options": ["15%", "20%", "25%"],
                    "answer_index": 1,
                    "explanation": "(36 × 10%) ÷ 18 = 20% EY.",
                },
            ],
        },
    },
    {
        "slug": "l5-water-chemistry",
        "level": 5,
        "track": "intermediate",
        "order": 31,
        "duration_min": 7,
        "defect_tags": ["unpleasant_sharp", "watery"],
        "diagram_key": None,
        "suggested_origin_code": "KE",
        "fr": {
            "title": "Chimie de l'eau : minéralité, dureté (GH) et alcalinité (KH)",
            "objective": "Comprendre l'impact majeur de l'eau sur le goût du café et la longévité de votre machine à espresso.",
            "summary": "Calcium, magnésium, bicarbonates (tampon d'acidité), prévention du tartre et choix d'une eau adaptée.",
            "sections": [
                {
                    "heading": "L'ingrédient principal de votre tasse (~90 à 98,5 %)",
                    "body": "Une eau trop chlorée donne un goût chimique, une eau trop calcaire entartre les chaudières et thermoblocks tout en écrasant les arômes fruités, et une eau distillée (zéro minéral) donne un café plat et acide tout en pouvant corroder certains métaux.",
                },
                {
                    "heading": "Dureté totale (GH : Calcium & Magnésium) = Pouvoir d'extraction",
                    "body": "Les ions magnésium (Mg²⁺) et calcium (Ca²⁺) se lient aux composés aromatiques du café et aident à les extraire. Le magnésium met souvent en valeur la vivacité fruitée et la complexité, tandis que le calcium favorise plutôt la rondeur et le corps.",
                },
                {
                    "heading": "Alcalinité (KH : Bicarbonates) = Le thermostat de l'acidité",
                    "body": "Les bicarbonates (HCO₃⁻) neutralisent les acides du café. Une alcalinité trop élevée (> 100 ppm CaCO₃) rend tous les cafés plats, crayeux et ternes ; une alcalinité très basse (< 15 ppm) laisse l'acidité tranchante. Zone polyvalente appréciée en spécialité : dureté totale ~50–100 ppm et alcalinité ~25–50 ppm (en France, des eaux de source très douces comme Volvic ou Mont Roucous couplée, ou une eau filtrée/reminéralisée, servent souvent de point de départ).",
                },
            ],
            "example": "Renseigner le champ « Eau utilisée » dans vos extractions BaristApp (ex. Volvic, Brita, eau reminéralisée) vous permet d'observer immédiatement la transformation d'un même café selon l'eau !",
            "common_mistakes": [
                "Utiliser une eau du robinet très dure (> 25 °fH) non filtrée dans une machine espresso sans détartrage régulier.",
                "Utiliser de l'eau 100 % déminéralisée/distillée (goût plat et risque de corrosion sur sondes de niveau).",
            ],
            "exercise": "Goûtez le même café préparé avec votre eau habituelle puis avec une eau de source douce à faible résidu à sec (< 150 mg/L), et consignez les deux extractions dans BaristApp.",
            "takeaways": [
                "GH (Ca²⁺/Mg²⁺) aide à extraire les arômes ; KH (bicarbonates) tamponne l'acidité.",
                "Trop de bicarbonates = café plat et terne + entartrage rapide.",
                "Trop peu de minéraux = acidité agressive et extraction faible.",
            ],
            "sources": [
                "Maxwell Colonna-Dashwood & Christopher Hendon — Water for Coffee",
                "SCA Water Quality Handbook",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "water_kh_buffer",
                    "question": "Quel effet produit une alcalinité (bicarbonates / KH) très élevée dans l'eau sur un café fruité d'Éthiopie ?",
                    "options": [
                        "Elle neutralise les acides agréables et rend la tasse plate, crayeuse et terne",
                        "Elle décuple les notes de citron et de jasmin",
                        "Elle n'a aucun effet sur le goût",
                    ],
                    "answer_index": 0,
                    "explanation": "Les bicarbonates tamponnent l'acidité : en excès, ils écrasent la vivacité et la clarté aromatique du café.",
                },
                {
                    "type": "true_false",
                    "concept": "water_distilled",
                    "question": "Vrai ou faux : l'eau distillée pure (0 minéral) est idéale pour préparer un espresso et protéger la machine.",
                    "options": ["Vrai", "Faux"],
                    "answer_index": 1,
                    "explanation": "Faux : sans minéraux (GH/KH), l'extraction est pauvre, l'acidité non tamponnée et l'eau pure peut endommager certains composants ou perturber les sondes de chaudière.",
                },
            ],
        },
        "en": {
            "title": "Water Chemistry: Minerals, Hardness (GH) & Alkalinity (KH)",
            "objective": "Understand how calcium, magnesium, and bicarbonates transform both cup flavor and machine longevity.",
            "summary": "Total hardness (GH), alkalinity buffer (KH), scale prevention, and practical home water choices.",
            "sections": [
                {
                    "heading": "90–98.5% of Your Cup Is Water",
                    "body": "Chlorinated water adds off-flavors, overly hard/alkaline water scales machines and flattens bright coffees, and zero-mineral distilled water brews hollow cups while risking metal corrosion.",
                },
                {
                    "heading": "Total Hardness (GH: Calcium & Magnesium)",
                    "body": "Mg²⁺ and Ca²⁺ ions bind to aromatic compounds and pull flavor into solution. Magnesium often highlights bright fruit clarity, while calcium leans toward creamy body.",
                },
                {
                    "heading": "Alkalinity (KH: Bicarbonates) Controls Acidity",
                    "body": "Bicarbonates neutralize coffee acids. Too high (>100 ppm CaCO₃) turns delicate coffees flat and chalky; too low (<15 ppm) leaves acidity sharp. A balanced specialty target is roughly 50–100 ppm GH and 25–50 ppm KH.",
                },
            ],
            "example": "Logging the 'Water type' field in BaristApp lets you directly compare tap water, filtered water, and soft spring water on the same beans.",
            "common_mistakes": [
                "Running very hard tap water into an espresso machine without filtration.",
                "Using pure distilled water (flat extraction and boiler sensor/corrosion risks).",
            ],
            "exercise": "Brew the same coffee once with tap water and once with soft low-mineral spring water (~100–130 mg/L TDS) and log both in BaristApp.",
            "takeaways": [
                "GH (Mg/Ca) drives flavor extraction; KH (bicarbonate) buffers acidity.",
                "Excess alkalinity flattens fruitiness and causes scale.",
                "Zero-mineral water extracts poorly and leaves acidity unbuffered.",
            ],
            "sources": [
                "Colonna-Dashwood & Hendon — Water for Coffee",
                "SCA Water Quality Handbook",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "water_kh_buffer",
                    "question": "How does very high water alkalinity (bicarbonates / KH) affect a bright fruity Ethiopian coffee?",
                    "options": [
                        "It neutralizes pleasant acids, making the cup flat, chalky, and muted",
                        "It intensifies citrus and jasmine",
                        "It has no flavor effect",
                    ],
                    "answer_index": 0,
                    "explanation": "Excess bicarbonate buffers away pleasant coffee acidity and dulls aromatics.",
                },
                {
                    "type": "true_false",
                    "concept": "water_distilled",
                    "question": "True or False: Pure distilled water (0 minerals) is ideal for espresso flavor and machine health.",
                    "options": ["True", "False"],
                    "answer_index": 1,
                    "explanation": "False — distilled water extracts weakly, lacks acidity buffer, and can corrode components or fool boiler probes.",
                },
            ],
        },
    },
    {
        "slug": "l5-roast-science",
        "level": 5,
        "track": "advanced",
        "order": 32,
        "duration_min": 6,
        "defect_tags": [],
        "diagram_key": None,
        "suggested_origin_code": "CO",
        "fr": {
            "title": "Science de la torréfaction et défauts de cuisson",
            "objective": "Reconnaître comment le profil de torréfaction modifie porosité, densité et acides, et identifier les principaux défauts de torréfaction.",
            "summary": "Développement (DTR), dégradation des acides chlorogéniques, sous-développement (« baked » / herbacé) et carbonisation.",
            "sections": [
                {
                    "heading": "Porosité, densité et comportement au moulin",
                    "body": "Pendant la torréfaction, la vapeur d'eau et le CO₂ font gonfler le grain (son volume augmente de 50 à 100 % tandis que sa masse chute de 12 à 20 %). Un grain plus développé devient plus fragile : il produit une distribution de particules différente au moulin et s'extrait plus vite qu'un grain clair et dense.",
                },
                {
                    "heading": "Évolution chimique des acides",
                    "body": "Les acides citrique et malique (notes vives/fruitées) diminuent progressivement lorsque la cuisson se prolonge, tandis que les acides chlorogéniques se dégradent en lactones puis en phénylindanes responsables de l'amertume intense des torréfactions très foncées.",
                },
                {
                    "heading": "Reconnaître un défaut de torréfaction en tasse",
                    "body": "Un grain sous-développé (« underdeveloped ») sent le foin, le pois vert ou l'arachide crue même parfaitement extrait. Un café « baked » (chaleur qui stagne trop longtemps) paraît plat, sucré mais sans éclat ni arômes. Un grain « scorched » ou « tipped » (brûlé localement) apporte une âcreté fumée.",
                },
            ],
            "example": "Avant d'accuser votre technique d'extraction sur un café qui reste désespérément végétal/herbacé malgré un ratio long et une eau à 95 °C, goûtez-le en cupping : si le défaut persiste, il vient peut-être du grain ou de sa torréfaction.",
            "common_mistakes": [
                "Essayer indéfiniment de corriger au moulin un défaut intrinsèque de torréfaction brûlée ou crue.",
                "Croire que tous les cafés clairs sont « sous-développés » (une belle torréfaction claire est sucrée, mûre et complexe, jamais herbacée).",
            ],
            "exercise": "Observez la couleur et la brillance (huiles en surface ou aspect mat) de vos grains actuels avant de les moudre.",
            "takeaways": [
                "La torréfaction augmente la porosité et transforme les acides organiques et chlorogéniques.",
                "Sous-développé = foin/herbe ; baked = plat sans éclat ; brûlé = fumé/âcre.",
                "Savoir distinguer un défaut de torréfaction d'une erreur d'extraction évite bien des frustrations.",
            ],
            "sources": [
                "Scott Rao — Coffee Roasting Best Practices",
                "Rob Hoos — Modulating the Flavor Profile of Coffee",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "roast_defect_underdeveloped",
                    "question": "Quel profil sensoriel caractérise typiquement un café sous-développé à la torréfaction ?",
                    "options": [
                        "Foin, herbe verte, cacahuète crue et astringence sèche",
                        "Chocolat au lait et caramel équilibré",
                        "Goudron et cendre uniquement",
                    ],
                    "answer_index": 0,
                    "explanation": "Un développement insuffisant laisse des notes végétales/herbacées crues et une astringence verte.",
                },
                {
                    "type": "true_false",
                    "concept": "roast_mass_volume",
                    "question": "Vrai ou faux : pendant la torréfaction, le grain de café perd du poids mais gagne en volume.",
                    "options": ["Vrai", "Faux"],
                    "answer_index": 0,
                    "explanation": "Vrai ! Le grain perd ~12–20 % de masse (eau et gaz) tout en gonflant de 50 à 100 % en volume.",
                },
            ],
        },
        "en": {
            "title": "Roast Science & Roast Defects",
            "objective": "Understand how roasting changes density and chemistry and spot common roast defects in the cup.",
            "summary": "Expansion, porosity, chlorogenic acid breakdown, and diagnosing underdeveloped, baked, or scorched beans.",
            "sections": [
                {
                    "heading": "Expansion, Porosity & Grinding Behavior",
                    "body": "Internal steam and CO₂ expand beans 50–100% in volume while moisture loss cuts weight 12–20%. More developed beans are brittle and extract faster than dense light roasts.",
                },
                {
                    "heading": "Acid Transformation",
                    "body": "Bright citric and malic acids diminish with extended roasting, while chlorogenic acids break down into bitter lactones and phenylindanes in very dark roasts.",
                },
                {
                    "heading": "Spotting Roast Defects",
                    "body": "Underdeveloped coffee tastes grassy, hay-like, or raw-peanutty even when well extracted. Baked coffee tastes flat and cardboard-sweet with muted aromatics. Scorched/tipped beans add acrid smoky ash.",
                },
            ],
            "example": "If a coffee tastes stubbornly grassy even at high extraction in a simple cupping bowl, the cause is likely roast development rather than your espresso prep.",
            "common_mistakes": [
                "Chasing grinder adjustments endlessly to fix a genuinely scorched or raw roast.",
                "Equating well-developed light roasts with underdeveloped grassy coffee.",
            ],
            "exercise": "Inspect your beans' surface (matte vs. oily) and internal ground color before brewing.",
            "takeaways": [
                "Roasting lowers density, increases porosity, and transforms acid balance.",
                "Underdeveloped = grassy/hay; baked = flat; scorched = smoky/acrid.",
                "Separating roast defects from brew errors saves wasted shots.",
            ],
            "sources": [
                "Scott Rao — Coffee Roasting Best Practices",
                "Rob Hoos — Modulating the Flavor Profile of Coffee",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "roast_defect_underdeveloped",
                    "question": "Which flavor notes typically signal an underdeveloped roast?",
                    "options": [
                        "Hay, green grass, raw peanut, and green astringency",
                        "Sweet milk chocolate and balanced caramel",
                        "Ash and charcoal only",
                    ],
                    "answer_index": 0,
                    "explanation": "Insufficient roast development leaves raw vegetal/grassy flavors behind.",
                },
                {
                    "type": "true_false",
                    "concept": "roast_mass_volume",
                    "question": "True or False: During roasting, coffee beans lose weight while expanding significantly in volume.",
                    "options": ["True", "False"],
                    "answer_index": 0,
                    "explanation": "True — beans lose 12–20% mass while expanding 50–100% in volume.",
                },
            ],
        },
    },
    {
        "slug": "l5-sensory-cupping",
        "level": 5,
        "track": "intermediate",
        "order": 33,
        "duration_min": 6,
        "defect_tags": [],
        "diagram_key": None,
        "suggested_origin_code": "ET",
        "fr": {
            "title": "Analyse sensorielle et protocole de cupping à la maison",
            "objective": "Réaliser un cupping comparatif simple chez soi pour évaluer objectivement ses cafés et entraîner son palais.",
            "summary": "Protocole standardisé (bols, ratio ~60 g/L, cassage de croûte à 4 min, aspiration) et grille d'évaluation.",
            "sections": [
                {
                    "heading": "Pourquoi le cupping est l'arme secrète du home barista",
                    "body": "Le cupping élimine les variables techniques d'une machine à espresso ou d'un versement V60. En mettant 2 ou 3 cafés dans des bols identiques avec la même mouture moyenne et la même eau, vous révélez la vraie signature intrinsèque de chaque café et progressez 5 fois plus vite en dégustation !",
                },
                {
                    "heading": "Protocole maison en 5 étapes",
                    "body": "1) Pesez 12 g de café (mouture filtre moyenne) par bol de 200 ml et sentez l'arôme sec (« fragrance »). 2) Versez 200 g d'eau à ~94 °C sur chaque bol. 3) À 4 min, cassez la croûte en poussant 3 fois avec une cuillère tout en sentant les arômes humides, puis écumez la mousse. 4) Attendez jusqu'à ~10–12 min que le liquide tiédisse. 5) Aspirez bruyamment une cuillerée (« slurp ») pour pulvériser le café sur tout le palais et comparer les bols entre eux !",
                },
                {
                    "heading": "Évaluer méthodiquement",
                    "body": "Observez successivement : acidité (intensité et qualité), douceur, corps/texture, équilibre, longueur en fin de bouche et propreté — exactement les axes disponibles dans le formulaire de dégustation BaristApp.",
                },
            ],
            "example": "Faites un cupping comparatif entre un Brésil naturel et un Éthiopie lavé : même un débutant complet perçoit immédiatement la différence de texture, d'acidité et d'arômes !",
            "common_mistakes": [
                "Commencer à goûter au bout de 4 minutes alors que le café est encore brûlant (impossible de sentir la douceur).",
                "Ne cupper qu'un seul café isolé au lieu de comparer au moins 2 cafés côte à côte.",
            ],
            "exercise": "Organisez un mini-cupping comparatif de 2 cafés chez vous ce week-end et consignez vos notes sensorielles dans BaristApp.",
            "takeaways": [
                "Le cupping isole la qualité intrinsèque du café des variables matérielles.",
                "Ratio ~60 g/L (12 g / 200 g), cassage de croûte à 4 min, dégustation comparative entre 10 et 20 min.",
                "Comparer 2 cafés côte à côte est la manière la plus rapide de calibrer son palais.",
            ],
            "sources": [
                "SCA Coffee Value Assessment (CVA) & Cupping Protocol",
                "James Hoffmann — How to Cup Coffee at Home",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "cupping_purpose",
                    "question": "Quel est le principal avantage du cupping comparatif pour un home barista ?",
                    "options": [
                        "Il élimine les variables de préparation pour comparer objectivement les cafés côte à côte",
                        "Il nécessite une machine à espresso professionnelle",
                        "Il extrait deux fois plus de crema",
                    ],
                    "answer_index": 0,
                    "explanation": "L'immersion identique en bol met chaque café sur un strict pied d'égalité et accélère l'entraînement sensoriel.",
                },
                {
                    "type": "true_false",
                    "concept": "cupping_cooling",
                    "question": "Vrai ou faux : pendant un cupping, on évalue le café à chaud, à tiède et même presque à température ambiante.",
                    "options": ["Vrai", "Faux"],
                    "answer_index": 0,
                    "explanation": "Vrai ! L'évolution au refroidissement révèle la douceur, l'équilibre et d'éventuels défauts cachés par la chaleur.",
                },
            ],
        },
        "en": {
            "title": "Sensory Analysis & Home Cupping Protocol",
            "objective": "Run a simple side-by-side cupping at home to evaluate coffees objectively and accelerate palate training.",
            "summary": "Standardized bowls (~60 g/L), 4-minute crust break, slurping, and structured tasting axes.",
            "sections": [
                {
                    "heading": "Why Cupping Is a Home Barista Superpower",
                    "body": "Cupping strips away espresso and pour-over technique variables. Brewing 2–3 coffees in identical bowls exposes each coffee's intrinsic character and sharpens sensory recall fast.",
                },
                {
                    "heading": "5-Step Home Cupping",
                    "body": "1) Dose 12 g medium-ground coffee per 200 ml bowl and smell dry fragrance. 2) Pour 200 g ~94 °C water. 3) At 4 min, break the crust 3 times while inhaling wet aroma, then skim surface foam. 4) Let cool until ~10–12 min. 5) Slurp from a spoon to aerate across your palate and compare bowls back and forth!",
                },
                {
                    "heading": "Structured Evaluation",
                    "body": "Assess acidity quality, sweetness, body/mouthfeel, balance, finish, and cleanliness — matching BaristApp's tasting form.",
                },
            ],
            "example": "Cupping a washed Ethiopia beside a natural Brazil makes the contrast in acidity, body, and fruitiness crystal clear even on day one.",
            "common_mistakes": [
                "Tasting at minute 4 while still scalding hot.",
                "Cupping only one coffee instead of comparing two side-by-side.",
            ],
            "exercise": "Host a 2-bowl comparative cupping at home this weekend and record your impressions in BaristApp.",
            "takeaways": [
                "Cupping isolates bean character from brewing technique.",
                "~60 g/L (12 g / 200 g), break crust at 4 min, taste as bowls cool from 10 to 20 min.",
                "Side-by-side comparison builds sensory vocabulary dramatically faster.",
            ],
            "sources": [
                "SCA Coffee Value Assessment (CVA) & Cupping Protocol",
                "James Hoffmann — Home Cupping Guide",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "cupping_purpose",
                    "question": "What is the main value of side-by-side home cupping?",
                    "options": [
                        "It removes brewing-technique variables so you can compare coffees objectively",
                        "It requires a commercial espresso machine",
                        "It maximizes crema",
                    ],
                    "answer_index": 0,
                    "explanation": "Identical immersion bowls put coffees on an equal footing and dramatically sharpen palate contrast.",
                },
                {
                    "type": "true_false",
                    "concept": "cupping_cooling",
                    "question": "True or False: During cupping, you evaluate each coffee hot, warm, and cool.",
                    "options": ["True", "False"],
                    "answer_index": 0,
                    "explanation": "True — cooling exposes sweetness, balance, and hidden flaws.",
                },
            ],
        },
    },
    {
        "slug": "l5-defect-identification",
        "level": 5,
        "track": "advanced",
        "order": 34,
        "duration_min": 6,
        "defect_tags": ["astringent_dry", "excessive_harsh", "unpleasant_sharp"],
        "diagram_key": None,
        "suggested_origin_code": "RW",
        "fr": {
            "title": "Identification des défauts : grain vert, torréfaction ou extraction ?",
            "objective": "Savoir attribuer un goût indésirable à sa véritable origine (agricole, stockage, torréfaction, eau ou extraction).",
            "summary": "Défauts verts (quakers, phénol, pomme de terre), oxydation, astringence et arbre de diagnostic.",
            "sections": [
                {
                    "heading": "Défauts du grain vert et post-récolte",
                    "body": "Les « quakers » (grains immatures qui restent très pâles après torréfaction) apportent une saveur sèche de cacahuète ou carton. Des défauts de fermentation ou séchage humide créent des notes phénoliques (médicinales) ou moisies. En Afrique de l'Est, le rare « potato defect » (dû à un insecte) donne une odeur franche de pomme de terre crue sur un grain isolé.",
                },
                {
                    "heading": "Défauts d'oxydation et d'entretien matériel",
                    "body": "Un café rassis sent le carton plat ou l'huile rance. Mais attention : une amertume rance persistante sur TOUS vos cafés provient souvent d'huiles oxydées accumulées sur la douchette du groupe, le porte-filtre ou les meules du moulin !",
                },
                {
                    "heading": "L'arbre de diagnostic rapide",
                    "body": "1) Le défaut touche-t-il tous vos cafés ? → Vérifiez l'eau et la propreté machine/moulin (onglet Entretien). 2) Disparaît-il en cupping ? → C'est un défaut d'extraction (mouture, channeling, ratio). 3) Persiste-t-il en cupping sur ce seul paquet ? → Défaut de grain vert, fraîcheur ou torréfaction.",
                },
            ],
            "example": "Un simple nettoyage de la douchette et un backflush détergent (ou nettoyage du porte-filtre et des meules) suppriment instantanément un arrière-goût amer rance que beaucoup attribuent à tort au café.",
            "common_mistakes": [
                "Accuser le torréfacteur alors que le porte-filtre et la douchette n'ont pas été nettoyés depuis des mois.",
                "Jeter un paquet entier à cause d'un unique grain défectueux.",
            ],
            "exercise": "Vérifiez votre calendrier dans l'onglet Entretien de BaristApp et inspectez visuellement votre douchette et votre porte-filtre aujourd'hui.",
            "takeaways": [
                "Défaut sur tous les cafés → vérifiez propreté matériel et qualité d'eau.",
                "Défaut absent en cupping → problème d'extraction ou de préparation.",
                "Quakers (grains immatures pâles) = saveur sèche de carton/cacahuète.",
            ],
            "sources": [
                "SCA Green Coffee Defect Handbook",
                "World Coffee Research — Sensory Lexicon",
            ],
            "quiz": [
                {
                    "type": "scenario",
                    "concept": "defect_maintenance",
                    "question": "Trois cafés différents de trois torréfacteurs réputés laissent soudainement tous le même arrière-goût rance et amer sur votre machine. Que vérifier EN PREMIER ?",
                    "options": [
                        "L'entretien et le nettoyage du groupe/douchette/porte-filtre et du moulin, ainsi que la qualité de l'eau",
                        "Les trois torréfacteurs ont forcément raté leurs lots en même temps",
                        "Acheter une nouvelle balance",
                    ],
                    "answer_index": 0,
                    "explanation": "Un défaut identique sur plusieurs cafés frais pointe presque toujours vers une variable commune : propreté du matériel (huiles rances) ou eau.",
                },
                {
                    "type": "mcq",
                    "concept": "defect_quaker",
                    "question": "Qu'est-ce qu'un « quaker » dans un paquet de café torréfié ?",
                    "options": [
                        "Un grain immature pauvre en sucres qui reste nettement plus pâle après torréfaction et apporte un goût sec/cartonné",
                        "Un grain extra-sucré d'altitude",
                        "Une variété rare du Panama",
                    ],
                    "answer_index": 0,
                    "explanation": "Les quakers proviennent de cerises récoltées trop vertes ; pauvres en sucres, ils brunissent mal et dégradent la douceur.",
                },
            ],
        },
        "en": {
            "title": "Identifying Coffee Defects: Green, Roast, Gear, or Brew?",
            "objective": "Trace any off-flavor accurately to its true source — green bean, roast, water, hygiene, or extraction.",
            "summary": "Quakers, phenolic/potato defects, rancid oils, and a practical 3-step diagnostic tree.",
            "sections": [
                {
                    "heading": "Green Bean & Post-Harvest Defects",
                    "body": "Quakers (unripe beans staying pale after roasting) taste dry and papery/peanutty. Drying flaws cause moldy or phenolic (medicinal) taints. Rare East African 'potato defect' smells unmistakably like raw potato in a single bean.",
                },
                {
                    "heading": "Staling & Equipment Hygiene",
                    "body": "Stale beans taste flat and papery. However, a persistent rancid bitterness across ALL your coffees usually traces back to oxidized coffee oils caked onto the shower screen, portafilter, or grinder burrs.",
                },
                {
                    "heading": "3-Step Diagnostic Tree",
                    "body": "1) Affects every coffee you brew? → Check water & clean machine/grinder (Maintenance tab). 2) Disappears in a cupping bowl? → Brewing/extraction issue. 3) Persists in cupping on one bag only? → Green bean, freshness, or roast issue.",
                },
            ],
            "example": "Cleaning a neglected shower screen and basket immediately erases rancid bitterness often misattributed to the beans.",
            "common_mistakes": [
                "Blaming the roaster when the shower screen and portafilter hold months of rancid oil.",
                "Throwing out an entire bag over a single defective bean.",
            ],
            "exercise": "Check BaristApp's Maintenance tab and inspect your shower screen and portafilter underside today.",
            "takeaways": [
                "Off-taste across all coffees → inspect gear hygiene and water.",
                "Clean in cupping, flawed in espresso → extraction/prep issue.",
                "Quakers (pale unripe roasted beans) add papery/peanutty dryness.",
            ],
            "sources": [
                "SCA Green Coffee Defect Handbook",
                "World Coffee Research — Sensory Lexicon",
            ],
            "quiz": [
                {
                    "type": "scenario",
                    "concept": "defect_maintenance",
                    "question": "Three different fresh coffees from different roasters all suddenly share the same rancid, bitter aftertaste. What should you inspect FIRST?",
                    "options": [
                        "Grouphead/shower screen/portafilter/grinder cleanliness and water quality",
                        "Assume all three roasters failed simultaneously",
                        "Replace your scale",
                    ],
                    "answer_index": 0,
                    "explanation": "A shared off-flavor across distinct coffees points directly to a shared factor: dirty equipment oils or water.",
                },
                {
                    "type": "mcq",
                    "concept": "defect_quaker",
                    "question": "What is a 'quaker' in roasted coffee?",
                    "options": [
                        "An unripe bean low in sugars that stays pale after roasting and tastes dry/papery",
                        "An extra-sweet high-elevation bean",
                        "A rare Panamanian varietal",
                    ],
                    "answer_index": 0,
                    "explanation": "Unripe cherries lack sugars needed for Maillard browning, leaving pale beans that dull cup sweetness.",
                },
            ],
        },
    },
    # =========================================================================
    # LEVEL 6 — HOME BARISTA AVANCÉ / ADVANCED HOME BARISTA (6 lessons)
    # =========================================================================
    {
        "slug": "l6-workflow",
        "level": 6,
        "track": "advanced",
        "order": 35,
        "duration_min": 6,
        "defect_tags": ["puck_prep"],
        "diagram_key": None,
        "suggested_origin_code": "CO",
        "fr": {
            "title": "Optimisation du workflow home barista",
            "objective": "Construire une routine fluide, propre et reproductible qui élimine les oublis et réduit la variabilité quotidienne.",
            "summary": "Organisation du poste, RDT (brumisation légère), séquence thermique optimale et enregistrement rapide.",
            "sections": [
                {
                    "heading": "Un poste pensé comme un atelier d'horloger",
                    "body": "Disposez vos outils dans l'ordre exact des gestes : balance & grains → moulin → station de préparation (WDT, tamper) → machine → bac à marc et chiffon microfibre dédié à la buse vapeur. Moins de mouvements parasites = moins d'erreurs dès le matin.",
                },
                {
                    "heading": "RDT (Ross Droplet Technique) et contrôle de la rétention",
                    "body": "Un léger pschitt d'eau (ou 1 goutte sur les grains avant mouture sur moulin single-dose ou manuel, hors consignes fabricant contraires) réduit fortement l'électricité statique et la rétention de mouture, rendant la dose en panier plus fidèle au 0,1 g près.",
                },
                {
                    "heading": "Standardiser la séquence thermique et l'enregistrement",
                    "body": "Gardez toujours le même temps de chauffe et le même rituel de purge avant d'extraire. Avec le Tirage Express ou le pré-remplissage BaristApp, consigner votre espresso prend moins de 10 secondes tout en bâtissant une base de données précieuse.",
                },
            ],
            "example": "Séquence matinale fluide (< 3 min) : allumer machine → peser 16–18 g → moudre → WDT + tassage droit → court flush → extraire sur balance + chronomètre BaristApp → essuyer porte-filtre → noter en 1 tap.",
            "common_mistakes": [
                "Laisser le porte-filtre sale et refroidi entre deux tirages.",
                "Utiliser trop d'eau en RDT (1 micro-goutte suffit ; l'excès d'humidité risque d'encrasser ou corroder certains moulins).",
            ],
            "exercise": "Chronométrez votre routine complète demain matin et identifiez une étape superflue ou désordonnée à simplifier.",
            "takeaways": [
                "Organisez votre plan de travail dans l'ordre séquentiel des gestes.",
                "La constance thermique (préchauffage + même routine de flush) stabilise vos tirages.",
                "Un workflow propre et constant transforme la qualité sans aucun nouvel achat matériel.",
            ],
            "sources": [
                "Lance Hedrick — Espresso Workflow Optimization",
                "James Hoffmann — Home Espresso Bar Setup",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "workflow_rdt",
                    "question": "Quel est le but de la technique RDT (une toute petite goutte ou brume d'eau sur les grains avant de moudre) ?",
                    "options": [
                        "Réduire l'électricité statique et la rétention de café moulu dans le moulin",
                        "Laver les grains",
                        "Doubler la pression de la machine",
                    ],
                    "answer_index": 0,
                    "explanation": "Une infime trace d'humidité neutralise la charge statique générée par la friction des meules, limitant les projections et la rétention.",
                },
                {
                    "type": "true_false",
                    "concept": "workflow_consistency",
                    "question": "Vrai ou faux : standardiser sa routine de préchauffage et de préparation améliore souvent la régularité autant qu'un changement matériel.",
                    "options": ["Vrai", "Faux"],
                    "answer_index": 0,
                    "explanation": "Vrai ! Éliminer les variations aléatoires de température, de dose et de distribution rend chaque ajustement réellement lisible.",
                },
            ],
        },
        "en": {
            "title": "Home Barista Workflow Optimization",
            "objective": "Design a clean, repeatable daily routine that removes random variables and friction.",
            "summary": "Station ergonomics, RDT static control, thermal consistency, and effortless 10-second logging.",
            "sections": [
                {
                    "heading": "Linear Station Ergonomics",
                    "body": "Arrange gear in exact sequence: scale & beans → grinder → prep mat (WDT, tamper) → machine → knockbox & dedicated steam cloth. Smooth choreography eliminates morning mistakes.",
                },
                {
                    "heading": "RDT (Ross Droplet Technique) & Retention",
                    "body": "A tiny mist (1 droplet on whole beans before single-dose grinding, unless discouraged by your grinder manufacturer) dramatically lowers static cling and retention for accurate basket dosing.",
                },
                {
                    "heading": "Thermal Routine & Effortless Logging",
                    "body": "Keep warm-up and flush timing identical shot to shot. BaristApp's Express Shot and automatic prefill let you log every pull in under 10 seconds.",
                },
            ],
            "example": "Smooth 3-minute workflow: warm machine → weigh dose → grind → WDT + level tamp → quick flush → pull on scale + BaristApp timer → wipe basket → 1-tap log.",
            "common_mistakes": [
                "Brewing with a dirty or cold portafilter between shots.",
                "Over-wetting beans during RDT (one tiny mist is plenty).",
            ],
            "exercise": "Observe your morning workflow tomorrow and streamline one awkward step or tool placement.",
            "takeaways": [
                "Organize tools in exact left-to-right brew sequence.",
                "Consistent warm-up and flush timing stabilize extraction temperature.",
                "Clean workflow consistency rivals major hardware upgrades.",
            ],
            "sources": [
                "Lance Hedrick — Espresso Workflow",
                "James Hoffmann — Home Espresso Setup",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "workflow_rdt",
                    "question": "What is the purpose of RDT (a tiny mist of water on beans before grinding)?",
                    "options": [
                        "To cut static electricity and reduce ground coffee retention",
                        "To wash the beans",
                        "To increase pump pressure",
                    ],
                    "answer_index": 0,
                    "explanation": "Trace moisture dissipates static buildup during grinding, keeping dosing clean and accurate.",
                },
                {
                    "type": "true_false",
                    "concept": "workflow_consistency",
                    "question": "True or False: Standardizing warm-up, dosing, and prep habits improves consistency as much as many gear upgrades.",
                    "options": ["True", "False"],
                    "answer_index": 0,
                    "explanation": "True — eliminating noise in your workflow makes every dial-in adjustment meaningful.",
                },
            ],
        },
    },
    {
        "slug": "l6-advanced-dialin",
        "level": 6,
        "track": "advanced",
        "order": 36,
        "duration_min": 7,
        "defect_tags": ["unpleasant_sharp", "excessive_harsh"],
        "diagram_key": None,
        "suggested_origin_code": "PA",
        "fr": {
            "title": "Dial-in avancé : turbo shots, allongés et comparaison de recettes",
            "objective": "Sortir des sentiers battus pour extraire des cafés clairs difficiles grâce aux turbo shots et à la comparaison structurée.",
            "summary": "Turbo shots (mouture plus grossière, ~15–20 s, ratio 1:2,5–1:3), ristrettos modernes et comparaison côte à côte.",
            "sections": [
                {
                    "heading": "Au-delà de l'espresso classique : le Turbo Shot",
                    "body": "Issu des travaux scientifiques de Cameron et al. (2020), le Turbo Shot utilise une mouture sensiblement plus grossière, une pression plus modérée (souvent 6 bars si réglable) et un ratio plus long (1:2,5 à 1:3) qui s'écoule en ~15–20 secondes. Moins de channeling, clarté fruitée spectaculaire et excellente répétabilité sur les torréfactions claires !",
                },
                {
                    "heading": "Adapter le style au café et à l'usage",
                    "body": "Un espresso destiné à un cappuccino ou flat white tolère bien un ratio plus court et intense (1:1,8–1:2) pour percer le lait ; le même café bu pur peut se révéler nettement plus floral et sucré à 1:2,5.",
                },
                {
                    "heading": "Comparer deux recettes avec méthode",
                    "body": "Utilisez l'outil de comparaison d'extractions dans l'Historique BaristApp : mettez côte à côte deux recettes du même café (ex. 1:2 classique vs 1:2,6 plus rapide) en comparant note globale, douceur, acidité et roue aromatique.",
                },
            ],
            "example": "Sur un Éthiopie ou un Panama clair qui reste astringent à 30 s : essayez d'ouvrir la mouture de 4–5 clics et de tirer 18 g → 45–50 g en ~18–20 s. La clarté peut vous surprendre !",
            "common_mistakes": [
                "Rejeter un tirage de 18 secondes sans même le goûter par réflexe du dogme « 25–30 s ».",
                "Faire un turbo shot sur une torréfaction très foncée (qui risque alors d'être trop liquide et grillée).",
            ],
            "exercise": "Utilisez l'outil Comparer dans l'Historique BaristApp sur deux extractions différentes d'un même café pour identifier la recette la mieux équilibrée.",
            "takeaways": [
                "Le Turbo Shot (plus grossier, ~15–20 s, ratio ~1:2,5–1:3) réduit le channeling et sublime les cafés clairs.",
                "Un même café peut mériter deux recettes : une pour le lait, une pour la dégustation pure.",
                "La comparaison directe d'extractions dans BaristApp objective vos choix.",
            ],
            "sources": [
                "Cameron et al. (2020), Matter — Systematically Improving Espresso",
                "Lance Hedrick — Turbo Shots Explained",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "turbo_shot_traits",
                    "question": "Quelles caractéristiques définissent un « Turbo Shot » moderne ?",
                    "options": [
                        "Mouture ultra-fine, 15 bars et 50 secondes",
                        "Mouture plus grossière, écoulement plus rapide (~15–20 s) et ratio plus long (~1:2,5–1:3) limitant le channeling",
                        "Eau froide sous pression",
                    ],
                    "answer_index": 1,
                    "explanation": "Ouvrir la mouture réduit la compaction et le channeling tout en obtenant une extraction élevée et très claire sur un ratio plus long.",
                },
                {
                    "type": "true_false",
                    "concept": "two_recipes_same_bean",
                    "question": "Vrai ou faux : un même café peut avoir une recette de référence pour l'espresso pur et une autre plus courte pour les boissons lactées.",
                    "options": ["Vrai", "Faux"],
                    "answer_index": 0,
                    "explanation": "Vrai ! Une base plus concentrée (ex. 1:1,8–1:2) traverse mieux le lait qu'un allongé 1:3.",
                },
            ],
        },
        "en": {
            "title": "Advanced Dial-In: Turbo Shots & Recipe Comparison",
            "objective": "Expand beyond traditional recipes with turbo shots and side-by-side extraction comparisons.",
            "summary": "Coarser turbo shots (~15–20 s, 1:2.5–1:3), milk vs. straight recipes, and data-backed comparison.",
            "sections": [
                {
                    "heading": "Beyond Traditional Espresso: The Turbo Shot",
                    "body": "Grounded in Cameron et al. (2020), a Turbo Shot uses a coarser grind, moderate pressure (~6 bar when adjustable), and a longer ratio (1:2.5–1:3) finishing in ~15–20 s — cutting channeling and unlocking fruit clarity on light roasts.",
                },
                {
                    "heading": "Tailoring Recipes to Drink Style",
                    "body": "The same bean can shine at 1:1.8–1:2 to cut through steamed milk in a flat white, and at 1:2.5 for bright sweetness straight.",
                },
                {
                    "heading": "Structured Side-by-Side Comparison",
                    "body": "Use BaristApp's Extraction Comparison tool in History to lay two recipes for the same coffee side by side across ratio, flow, rating, and aroma wheel.",
                },
            ],
            "example": "On a stubbornly astringent light Ethiopian lot at 30 s, try going 4–5 clicks coarser and pulling 18 g → 45–50 g in ~18–20 s.",
            "common_mistakes": [
                "Dumping an 18-second shot untasted because of the 25–30 s myth.",
                "Running ultra-long turbo ratios on very dark roasts.",
            ],
            "exercise": "Select two extractions of the same coffee in BaristApp History and open Compare to evaluate which recipe wins.",
            "takeaways": [
                "Turbo shots (coarser, ~15–20 s, ~1:2.5–1:3) lower channeling and boost clarity on light roasts.",
                "Maintain separate recipes for milk drinks vs. straight espresso when helpful.",
                "BaristApp's comparison view turns taste tests into actionable knowledge.",
            ],
            "sources": [
                "Cameron et al. (2020), Matter",
                "Lance Hedrick — Turbo Shots Explained",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "turbo_shot_traits",
                    "question": "Which parameters characterize a modern Turbo Shot?",
                    "options": [
                        "Ultra-fine grind, 15 bar, 50 seconds",
                        "Coarser grind, faster flow (~15–20 s), and longer ratio (~1:2.5–1:3) reducing channeling",
                        "Cold water extraction",
                    ],
                    "answer_index": 1,
                    "explanation": "Coarser grinds avoid puck fracturing and deliver high, clean extraction at longer ratios.",
                },
                {
                    "type": "true_false",
                    "concept": "two_recipes_same_bean",
                    "question": "True or False: The same coffee can warrant a tighter recipe for milk drinks and a longer recipe for drinking straight.",
                    "options": ["True", "False"],
                    "answer_index": 0,
                    "explanation": "True — higher concentration cuts cleanly through milk while longer ratios open up clarity straight.",
                },
            ],
        },
    },
    {
        "slug": "l6-controlled-experiments",
        "level": 6,
        "track": "advanced",
        "order": 37,
        "duration_min": 6,
        "defect_tags": [],
        "diagram_key": None,
        "suggested_origin_code": "KE",
        "fr": {
            "title": "Expérimentation contrôlée : penser comme un scientifique du café",
            "objective": "Concevoir des mini-expériences fiables (test A/B, dégustation à l'aveugle) pour valider réellement chaque technique.",
            "summary": "Biais de confirmation, protocole triangle (triangulation) et isolement strict d'une hypothèse.",
            "sections": [
                {
                    "heading": "Déjouer le biais de confirmation",
                    "body": "Si vous savez dans quelle tasse se trouve l'extraction faite avec votre tout nouvel accessoire, votre cerveau aura tendance à la trouver meilleure ! La dégustation à l'aveugle (ou le test triangulaire : 2 tasses identiques + 1 différente, mélanger sous les tasses) permet de savoir si une différence existe vraiment au palais.",
                },
                {
                    "heading": "Isoler rigoureusement une variable",
                    "body": "Formulez une hypothèse précise (ex. « Passer d'un ratio 1:2 à 1:2,4 sur ce Guatemala augmente la douceur perçue »), figez toutes les autres variables (même paquet, même dose, même mouture, même eau, même température de service) et goûtez les deux tasses à la même température.",
                },
                {
                    "heading": "Documenter même les essais « ratés »",
                    "body": "En science comme en café, un essai décevant bien documenté dans BaristApp vaut de l'or : il vous évite de refaire la même erreur deux mois plus tard et affine votre compréhension de votre matériel.",
                },
            ],
            "example": "La mission connectée « 3 moutures sur un même café » dans Coffee Academy applique exactement ce protocole contrôlé sur votre propre journal BaristApp.",
            "common_mistakes": [
                "Goûter la tasse A brûlante et la tasse B tiède : la température fausse complètement la comparaison !",
                "Tirer une conclusion définitive sur un seul essai alors que la galette a pu faire du channeling.",
            ],
            "exercise": "Demandez à quelqu'un (ou marquez le dessous de deux tasses puis mélangez-les) de faire un mini-test à l'aveugle entre deux réglages sur votre prochain café.",
            "takeaways": [
                "Les tests à l'aveugle neutralisent l'effet placebo et le biais de confirmation.",
                "Comparez toujours deux tasses à la MÊME température.",
                "Consignez résultats réussis ET ratés pour progresser durablement.",
            ],
            "sources": [
                "Jonathan Gagné — Blind Tasting & Triangle Tests in Coffee",
                "James Hoffmann — Sensory Experiments",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "blind_tasting_temp",
                    "question": "Lors d'un test A/B entre deux extractions, quelle précaution est indispensable pour ne pas fausser la dégustation ?",
                    "options": [
                        "Goûter les deux tasses à la même température (et idéalement à l'aveugle)",
                        "Boire la première brûlante et la seconde 10 minutes plus tard",
                        "Changer de café entre A et B",
                    ],
                    "answer_index": 0,
                    "explanation": "La température transforme la perception de la douceur et de l'acidité ; deux tasses comparées doivent toujours être goûtées à température comparable.",
                },
                {
                    "type": "true_false",
                    "concept": "triangle_test",
                    "question": "Vrai ou faux : dans un test triangulaire (2 tasses identiques + 1 différente), choisir la tasse différente au hasard ne donne qu'1 chance sur 3 de tomber juste.",
                    "options": ["Vrai", "Faux"],
                    "answer_index": 0,
                    "explanation": "Vrai ! Le test triangulaire est la norme sensorielle pour vérifier si une différence gustative est réellement perceptible.",
                },
            ],
        },
        "en": {
            "title": "Controlled Experimentation: Thinking Like a Coffee Scientist",
            "objective": "Design reliable A/B and blind tastings to verify which techniques genuinely improve your cup.",
            "summary": "Confirmation bias, triangle tests, equal tasting temperature, and logging failures.",
            "sections": [
                {
                    "heading": "Defeating Confirmation Bias",
                    "body": "Knowing which cup used a shiny new tool biases perception. Blind A/B cups or triangle tests (2 identical + 1 different cup) reveal whether a change is genuinely perceptible.",
                },
                {
                    "heading": "Isolating One Hypothesis",
                    "body": "State one hypothesis, hold every other variable fixed (beans, water, dose, prep), and critically — taste both cups at the exact same temperature.",
                },
                {
                    "heading": "Log 'Failed' Shots Too",
                    "body": "Well-documented misses in BaristApp teach boundaries of your beans and gear so you never repeat the same dead end twice.",
                },
            ],
            "example": "Coffee Academy's connected '3 Grind Settings Experiment' mission guides you through a clean controlled experiment directly inside your BaristApp journal.",
            "common_mistakes": [
                "Comparing cup A piping hot against cup B lukewarm.",
                "Drawing sweeping conclusions from a single channeled shot.",
            ],
            "exercise": "Label the underside of two cups, shuffle them, and blind-taste two different brew ratios at equal temperature.",
            "takeaways": [
                "Blind tasting eliminates placebo bias.",
                "Always compare cups at matching temperature.",
                "Logging misses is just as educational as logging hits.",
            ],
            "sources": [
                "Jonathan Gagné — Blind Tasting & Statistics",
                "SCA Sensory Protocols",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "blind_tasting_temp",
                    "question": "When comparing two test brews side by side, what precaution is essential?",
                    "options": [
                        "Taste both cups at the same temperature (ideally blind)",
                        "Drink cup A scalding hot and cup B 10 minutes later",
                        "Use different beans for A and B",
                    ],
                    "answer_index": 0,
                    "explanation": "Temperature heavily alters perceived sweetness and acidity, so compared cups must match in warmth.",
                },
                {
                    "type": "true_false",
                    "concept": "triangle_test",
                    "question": "True or False: In a triangle test (2 identical cups + 1 odd cup), pure guessing succeeds only 1 in 3 times.",
                    "options": ["True", "False"],
                    "answer_index": 0,
                    "explanation": "True — triangle testing is a gold standard for proving a flavor difference is real.",
                },
            ],
        },
    },
    {
        "slug": "l6-equipment-maintenance",
        "level": 6,
        "track": "intermediate",
        "order": 38,
        "duration_min": 6,
        "defect_tags": ["excessive_harsh"],
        "diagram_key": None,
        "suggested_origin_code": "BR",
        "fr": {
            "title": "Gestion du matériel et entretien préventif",
            "objective": "Planifier un entretien préventif adapté à sa machine et à son moulin afin de préserver le goût et la durée de vie de l'équipement.",
            "summary": "Hygiène quotidienne, nettoyage douchette/meules, détartrage selon manuel fabricant et suivi dans BaristApp.",
            "sections": [
                {
                    "heading": "L'hygiène quotidienne : 30 secondes qui changent tout",
                    "body": "Après chaque tirage : rincez brièvement le groupe à vide, videz et rincez le panier/porte-filtre à l'eau chaude. Après chaque boisson lactée : essuyez immédiatement la buse vapeur avec un chiffon humide dédié et purgez 2 secondes. Ces micro-gestes empêchent l'accumulation d'huiles rances et de résidus de lait.",
                },
                {
                    "heading": "Entretien périodique machine : toujours suivre la notice constructeur",
                    "body": "Les procédures varient selon l'architecture ! Les machines avec électrovanne 3 voies se nettoient au backflush (filtre aveugle + détergent café), tandis que d'autres machines grand public (comme certains thermoblocks sans vanne 3 voies) ne doivent PAS subir de backflush sous peine de surpression : consultez toujours le manuel officiel de votre machine (notamment pour le détartrage et la compatibilité des produits).",
                },
                {
                    "heading": "Entretien du moulin",
                    "body": "Brossez régulièrement les meules à sec (ex. sur un moulin manuel comme un Kingrinder K2, démontez délicatement, brossez sans JAMAIS plonger les meules en acier dans l'eau pour éviter la rouille, puis recalibrez votre point zéro !). Suivez vos échéances dans l'onglet Entretien de BaristApp.",
                },
            ],
            "example": "Dans BaristApp, créez un rappel d'entretien basé sur le nombre d'extractions (ex. nettoyage douchette tous les 50 tirages, nettoyage meules tous les 100 tirages) — BaristApp compte vos vrais tirages automatiquement !",
            "common_mistakes": [
                "Laver des meules en acier de moulin à l'eau (risque de corrosion rapide).",
                "Appliquer un détartrant au vinaigre blanc dans une machine à espresso (odeur tenace, attaque potentielle des joints et composants selon les matériaux).",
            ],
            "exercise": "Configurez au moins 2 rappels préventifs adaptés à votre matériel réel dans l'onglet Entretien de BaristApp.",
            "takeaways": [
                "Rinçage groupe + purge buse vapeur après chaque usage = goût propre garanti.",
                "Respectez toujours le manuel fabricant (notamment sur le backflush et le détartrant adapté).",
                "Nettoyez les meules en acier à sec uniquement — jamais à l'eau.",
            ],
            "sources": [
                "Manuels constructeurs officiels (De'Longhi, Kingrinder, etc.)",
                "Barista Hustle — Espresso Machine Hygiene",
            ],
            "quiz": [
                {
                    "type": "error_id",
                    "concept": "grinder_water_error",
                    "question": "Pour nettoyer les meules en acier d'un moulin manuel (ex. Kingrinder K2), quelle action est une erreur à éviter absolument ?",
                    "options": [
                        "Les brosser à sec avec un pinceau doux et une soufflette",
                        "Les laver à l'eau savonneuse ou au lave-vaisselle",
                        "Noter le point zéro au remontage",
                    ],
                    "answer_index": 1,
                    "explanation": "L'eau fait rouiller les meules en acier ; nettoyez-les exclusivement à sec (pinceau, soufflette, chiffon sec).",
                },
                {
                    "type": "true_false",
                    "concept": "maintenance_manual",
                    "question": "Vrai ou faux : toutes les machines à espresso doivent subir un backflush avec filtre aveugle.",
                    "options": ["Vrai", "Faux"],
                    "answer_index": 1,
                    "explanation": "Faux ! Seules les machines équipées d'une électrovanne 3 voies de décharge acceptent le backflush ; vérifiez toujours le manuel fabricant.",
                },
            ],
        },
        "en": {
            "title": "Equipment Management & Preventive Maintenance",
            "objective": "Build a manufacturer-safe preventive maintenance routine to protect cup flavor and hardware lifespan.",
            "summary": "Daily hygiene, dry burr cleaning, manufacturer-safe descaling, and automated shot-count reminders.",
            "sections": [
                {
                    "heading": "Daily 30-Second Hygiene",
                    "body": "Flush the group briefly and rinse basket/portafilter after brewing. Wipe and purge the steam wand immediately after every milk drink. These tiny habits stop rancid oils before they build up.",
                },
                {
                    "heading": "Machine Care: Always Respect Manufacturer Guidelines",
                    "body": "Procedures depend on machine design: 3-way solenoid machines use blind-basket backflushing with coffee detergent, whereas machines without a 3-way valve must NOT be backflushed. Always follow your official manual for descaling solutions and intervals.",
                },
                {
                    "heading": "Grinder Maintenance",
                    "body": "Brush steel burrs dry (e.g., disassemble a Kingrinder K2 gently, brush/blow dry, NEVER wash steel burrs in water to prevent rust, and re-verify your zero point). Track schedules automatically in BaristApp's Maintenance tab.",
                },
            ],
            "example": "Set shot-count schedules in BaristApp Maintenance (e.g., shower screen every 50 shots, dry burr brush every 100 shots) and let your journal trigger reminders automatically.",
            "common_mistakes": [
                "Washing steel grinder burrs with water (rust risk).",
                "Using harsh vinegar instead of manufacturer-approved descaler.",
            ],
            "exercise": "Create at least 2 preventive maintenance schedules tailored to your gear in BaristApp's Maintenance tab.",
            "takeaways": [
                "Daily group flush and instant steam-wand wipe keep flavor clean.",
                "Always check your manufacturer manual before backflushing or descaling.",
                "Clean steel grinder burrs strictly dry — never with water.",
            ],
            "sources": [
                "Official Equipment Manufacturer Manuals",
                "Barista Hustle — Machine Maintenance",
            ],
            "quiz": [
                {
                    "type": "error_id",
                    "concept": "grinder_water_error",
                    "question": "When cleaning steel burrs on a hand grinder (such as a Kingrinder K2), what must you avoid?",
                    "options": [
                        "Brushing dry with a soft brush and air blower",
                        "Washing the steel burrs with soapy water or in a dishwasher",
                        "Checking your zero point after reassembly",
                    ],
                    "answer_index": 1,
                    "explanation": "Water promotes rust on steel burrs; always clean burrs strictly dry.",
                },
                {
                    "type": "true_false",
                    "concept": "maintenance_manual",
                    "question": "True or False: Every espresso machine should be backflushed with a blind basket.",
                    "options": ["True", "False"],
                    "answer_index": 1,
                    "explanation": "False — only machines with a 3-way pressure-relief solenoid should be backflushed; always consult your manual.",
                },
            ],
        },
    },
    {
        "slug": "l6-extraction-analysis",
        "level": 6,
        "track": "advanced",
        "order": 39,
        "duration_min": 6,
        "defect_tags": [],
        "diagram_key": None,
        "suggested_origin_code": "CO",
        "fr": {
            "title": "Analyse approfondie de vos données d'extraction",
            "objective": "Transformer l'historique BaristApp en décisions concrètes : courbes d'évolution, débit moyen, régularité et rapport qualité-prix.",
            "summary": "Lire vos courbes de dial-in, corréler fraîcheur/mouture, interpréter l'écart-type des notes et croiser avec Coffee Budget.",
            "sections": [
                {
                    "heading": "Lire la courbe d'un paquet dans le temps",
                    "body": "Sur la fiche d'un café dans BaristApp, le graphique d'évolution montre comment votre réglage de mouture, votre durée et vos notes évoluent au fil des jours. Un paquet vieillissant perd son CO₂ : repérer quand vous devez resserrer d'un cran vous fait gagner plusieurs tasses réussies sur les prochains paquets.",
                },
                {
                    "heading": "Débit moyen (g/s) et régularité",
                    "body": "Le débit moyen (poids liquide ÷ durée) synthétise la résistance globale de votre extraction (ex. ~1,3 g/s pour un espresso classique 36 g / 28 s, ~2,5 g/s pour un turbo shot 45 g / 18 s). En statistiques, un écart-type des notes plus faible traduit une meilleure maîtrise quotidienne.",
                },
                {
                    "heading": "Croiser plaisir gustatif et coût réel",
                    "body": "Grâce au lien entre votre Journal, Coffee Budget et Coffee Passport, vous pouvez identifier quels cafés et quelles origines vous procurent les meilleures notes personnelles au meilleur coût par tasse — sans jamais confondre prix élevé et plaisir garanti.",
                },
            ],
            "example": "Consultez l'onglet Statistiques puis Coffee Budget → « Meilleur rapport qualité-prix » pour découvrir vos champions personnels basés sur vos vraies notes.",
            "common_mistakes": [
                "Confondre corrélation (un seul tirage bien noté) et causalité sans taille d'échantillon suffisante.",
                "Ignorer ses notes textuelles de dégustation lors de l'analyse des chiffres.",
            ],
            "exercise": "Ouvrez Statistiques et Coffee Budget dans BaristApp, identifiez votre origine la mieux notée et son coût moyen par tasse.",
            "takeaways": [
                "Les courbes de dial-in révèlent l'adaptation nécessaire au vieillissement du paquet.",
                "Le débit moyen (g/s) et l'écart-type des notes mesurent votre régularité réelle.",
                "Croiser notes gustatives et coût réel révèle vos meilleurs rapports plaisir-prix.",
            ],
            "sources": [
                "BaristApp Domain Methodology",
                "Jonathan Gagné — Data-Driven Coffee Brewing",
            ],
            "quiz": [
                {
                    "type": "ratio_calc",
                    "concept": "flow_rate_calc",
                    "question": "Un espresso produit 40 g en tasse en 25 secondes. Quel est son débit moyen ?",
                    "options": ["0,6 g/s", "1,6 g/s", "2,5 g/s"],
                    "answer_index": 1,
                    "explanation": "40 g ÷ 25 s = 1,6 g/s.",
                },
                {
                    "type": "true_false",
                    "concept": "aging_bean_grind",
                    "question": "Vrai ou faux : à mesure qu'un paquet vieillit (de J+7 à J+30) et perd son CO₂, on a souvent besoin d'affiner légèrement la mouture pour conserver un débit similaire.",
                    "options": ["Vrai", "Faux"],
                    "answer_index": 0,
                    "explanation": "Vrai : moins de CO₂ réduit la résistance hydraulique de la galette, d'où l'intérêt de resserrer légèrement la mouture.",
                },
            ],
        },
        "en": {
            "title": "Deep Extraction Data Analysis",
            "objective": "Turn your BaristApp history into clear decisions using dial-in curves, flow rate, consistency, and value-for-money.",
            "summary": "Reading bag-aging curves, average flow rate (g/s), rating consistency, and pairing quality with Coffee Budget.",
            "sections": [
                {
                    "heading": "Reading a Bag's Evolution Curve",
                    "body": "Each Coffee Detail page in BaristApp plots grind setting, time, and rating over time. As beans degas over weeks, spotting when you tighten grind by a click saves shots on future bags.",
                },
                {
                    "heading": "Average Flow Rate (g/s) & Consistency",
                    "body": "Average flow (yield ÷ time) summarizes puck resistance (~1.3 g/s classic espresso, ~2.5 g/s turbo). Lower rating standard deviation in Statistics reflects stronger daily consistency.",
                },
                {
                    "heading": "Connecting Pleasure & Real Cost",
                    "body": "Linking Journal, Coffee Budget, and Coffee Passport reveals which coffees and origins earn your highest personal ratings per euro spent.",
                },
            ],
            "example": "Check Statistics and Coffee Budget → 'Best Value Coffees' to see which beans deliver top ratings at the sharpest cup cost.",
            "common_mistakes": [
                "Treating a single lucky shot as statistical proof.",
                "Reading telemetry numbers while ignoring your tasting notes.",
            ],
            "exercise": "Open Statistics and Coffee Budget in BaristApp and compare your highest-rated origin with its average cost per cup.",
            "takeaways": [
                "Dial-in curves capture how grind tracks bean degassing over time.",
                "Average flow rate (g/s) and rating consistency track repeatability.",
                "Pairing ratings with real cup cost highlights true value champions.",
            ],
            "sources": [
                "BaristApp Domain Methodology",
                "Jonathan Gagné — Data-Driven Brewing",
            ],
            "quiz": [
                {
                    "type": "ratio_calc",
                    "concept": "flow_rate_calc",
                    "question": "An espresso yields 40 g in 25 seconds. What is its average flow rate?",
                    "options": ["0.6 g/s", "1.6 g/s", "2.5 g/s"],
                    "answer_index": 1,
                    "explanation": "40 g ÷ 25 s = 1.6 g/s.",
                },
                {
                    "type": "true_false",
                    "concept": "aging_bean_grind",
                    "question": "True or False: As beans age from day 7 to day 30 and lose CO₂, you often need to grind slightly finer to maintain flow resistance.",
                    "options": ["True", "False"],
                    "answer_index": 0,
                    "explanation": "True — lower CO₂ reduces puck resistance, so nudging slightly finer maintains balance.",
                },
            ],
        },
    },
    {
        "slug": "l6-personal-recipes-palate",
        "level": 6,
        "track": "advanced",
        "order": 40,
        "duration_min": 6,
        "defect_tags": [],
        "diagram_key": None,
        "suggested_origin_code": "ET",
        "fr": {
            "title": "Développer ses recettes personnelles et son profil gustatif",
            "objective": "Capitaliser sur votre parcours complet pour bâtir votre propre bibliothèque de recettes et explorer de nouveaux terroirs avec discernement.",
            "summary": "Convertir vos meilleures extractions en recettes durables, lire votre profil gustatif et choisir vos prochains grains chez le torréfacteur.",
            "sections": [
                {
                    "heading": "De l'extraction réussie à la recette personnelle",
                    "body": "Lorsqu'un réglage vous donne un espresso, un V60 ou une boisson signature mémorable, convertissez-le en recette personnelle dans BaristApp (en 1 clic depuis l'historique) : vous figez ingrédients, étapes, matériel et repères pour pouvoir le reproduire ou le partager.",
                },
                {
                    "heading": "Connaître son profil gustatif (et en sortir volontairement)",
                    "body": "Votre profil gustatif dans Statistiques et votre Coffee Passport montrent vos préférences réelles (familles aromatiques, procédés lavés/naturels, origines favorites). Utilisez-le de deux façons : sécuriser votre café du matin dans votre zone de confort, et choisir de temps en temps une origine totalement différente pour continuer à découvrir !",
                },
                {
                    "heading": "Dialoguer avec un torréfacteur artisanal",
                    "body": "Avec le vocabulaire acquis dans Coffee Academy, vous pouvez désormais dire précisément à un torréfacteur : « Je cherche un grain pour espresso sur panier simple paroi, torréfaction medium-claire, plutôt lavé ou honey, avec une acidité douce et des notes fruits à noyau/caramel » — vous repartirez presque toujours avec une pépite !",
                },
            ],
            "example": "Utilisez les recommandations de Coffee Passport pour ajouter 2 origines encore inconnues à votre Wishlist avant votre prochaine visite chez votre torréfacteur.",
            "common_mistakes": [
                "Rester enfermé éternellement sur un seul type de café par peur de rater un nouveau dial-in.",
                "Oublier de mettre à jour ses recettes personnelles lorsque l'on change de moulin.",
            ],
            "exercise": "Convertissez votre meilleure extraction en recette personnelle dans BaristApp et ajoutez une origine recommandée par Coffee Passport à votre Wishlist !",
            "takeaways": [
                "Transformez vos réussites en recettes personnelles réutilisables.",
                "Votre profil gustatif guide vos achats sûrs ET vos explorations curieuses.",
                "Vous maîtrisez désormais le langage complet du barista : terroir, procédé, mouture, extraction, eau et analyse sensorielle.",
            ],
            "sources": [
                "SCA Coffee Taster's Flavor Wheel",
                "BaristApp Progression Framework",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "roaster_brief",
                    "question": "Pour obtenir le meilleur conseil chez un torréfacteur de spécialité, quelles informations sont les plus utiles à partager ?",
                    "options": [
                        "Votre méthode (espresso/filtre), vos goûts aromatiques/acidité préférés et le type de boisson (pur ou lacté)",
                        "Uniquement le chiffre de clic de votre moulin",
                        "La couleur de votre machine",
                    ],
                    "answer_index": 0,
                    "explanation": "Connaître votre méthode, votre goût pour l'acidité/corps et l'usage (pur vs lait) permet au torréfacteur de vous orienter précisément.",
                },
                {
                    "type": "true_false",
                    "concept": "palate_evolution",
                    "question": "Vrai ou faux : le profil gustatif d'un amateur de café est figé à vie et n'évolue jamais.",
                    "options": ["Vrai", "Faux"],
                    "answer_index": 1,
                    "explanation": "Faux ! Le palais s'affine et évolue constamment au fil des origines découvertes et des méthodes explorées.",
                },
            ],
        },
        "en": {
            "title": "Personal Recipes & Building Your Taste Profile",
            "objective": "Turn your BaristApp history into personal recipes and navigate roasters with confident sensory language.",
            "summary": "Converting winning pulls into personal recipes, reading your taste profile, and exploring new origins intentionally.",
            "sections": [
                {
                    "heading": "From Great Shot to Lasting Recipe",
                    "body": "Convert any standout pull into a saved Personal Recipe in 1 click from BaristApp History so ingredients, steps, and parameters stay preserved and shareable.",
                },
                {
                    "heading": "Knowing Your Palate — And Stretching It",
                    "body": "Your Statistics Taste Profile and Coffee Passport reveal your real preferences (aromas, processes, origins). Use them both to pick reliable daily comfort beans and to deliberately explore new terroirs.",
                },
                {
                    "heading": "Speaking Fluently With Specialty Roasters",
                    "body": "With full Academy vocabulary, you can tell any roaster exactly what you want: brew method, roast comfort zone, preferred acidity/body, and whether you drink straight or with milk.",
                },
            ],
            "example": "Use Coffee Passport recommendations to save 2 undiscovered origins to your Wishlist before your next roaster visit.",
            "common_mistakes": [
                "Buying the exact same profile forever out of fear of dialing in something new.",
                "Forgetting to update recipe notes after upgrading your grinder.",
            ],
            "exercise": "Save your favorite BaristApp extraction as a personal recipe and add one Coffee Passport suggestion to your Wishlist!",
            "takeaways": [
                "Save winning extractions as reusable personal recipes.",
                "Balance comfort purchases with intentional terroir exploration.",
                "You now command the full specialty barista language: origin, process, grind, extraction, water, and sensory tasting.",
            ],
            "sources": [
                "SCA Coffee Taster's Flavor Wheel",
                "BaristApp Progression Framework",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "roaster_brief",
                    "question": "Which details help a specialty roaster recommend the best beans for you?",
                    "options": [
                        "Your brew method, acidity/body preferences, and whether you drink black or with milk",
                        "Only your grinder's numeric click setting",
                        "The color of your espresso machine",
                    ],
                    "answer_index": 0,
                    "explanation": "Sharing method, flavor preferences, and drink style lets a roaster match roast and origin accurately.",
                },
                {
                    "type": "true_false",
                    "concept": "palate_evolution",
                    "question": "True or False: Your coffee taste profile stays fixed forever and never evolves.",
                    "options": ["True", "False"],
                    "answer_index": 1,
                    "explanation": "False — palates continually evolve as you explore new origins, processes, and brew methods.",
                },
            ],
        },
    },
]


# =============================================================================
# 6 LEVEL FINAL EXAMS (retakeable, pass >= 75%, awards XP + internal certificate)
# =============================================================================
ACADEMY_LEVEL_EXAMS: dict[int, dict[str, Any]] = {
    1: {
        "level": 1,
        "pass_threshold_pct": 75,
        "xp_reward": 120,
        "fr": {
            "title": "Évaluation finale — Niveau 1 : Les fondamentaux",
            "certificate_title": "Attestation interne BaristApp — Fondamentaux du café de spécialité",
            "questions": [
                {
                    "type": "mcq",
                    "concept": "l1_origin",
                    "question": "Où Coffea arabica est-il apparu naturellement avant d'être cultivé au Yémen ?",
                    "options": ["Colombie", "Éthiopie", "Brésil", "Inde"],
                    "answer_index": 1,
                    "explanation": "L'Éthiopie est le berceau botanique d'Arabica.",
                },
                {
                    "type": "mcq",
                    "concept": "l1_anatomy",
                    "question": "Quelle couche sucrée reste sur la parche pendant le séchage d'un café Honey ?",
                    "options": ["Le mucilage", "La peau externe", "La pellicule argentée uniquement"],
                    "answer_index": 0,
                    "explanation": "Le mucilage riche en sucres caractérise le procédé Honey.",
                },
                {
                    "type": "true_false",
                    "concept": "l1_storage",
                    "question": "Vrai ou faux : conserver un paquet de café ouvert au réfrigérateur prolonge sa fraîcheur.",
                    "options": ["Vrai", "Faux"],
                    "answer_index": 1,
                    "explanation": "Faux : la condensation et les odeurs dégradent rapidement les grains au réfrigérateur.",
                },
                {
                    "type": "mcq",
                    "concept": "l1_roast",
                    "question": "Quel effet a une torréfaction plus foncée sur la solubilité du grain ?",
                    "options": [
                        "Elle rend le grain plus poreux et plus facilement soluble",
                        "Elle rend le grain imperméable à l'eau",
                        "Elle n'a aucun impact",
                    ],
                    "answer_index": 0,
                    "explanation": "Plus le grain est développé, plus sa structure poreuse facilite l'extraction.",
                },
            ],
        },
        "en": {
            "title": "Final Assessment — Level 1: Fundamentals",
            "certificate_title": "BaristApp Internal Completion — Specialty Coffee Fundamentals",
            "questions": [
                {
                    "type": "mcq",
                    "concept": "l1_origin",
                    "question": "Where did wild Coffea arabica originate before commercial cultivation in Yemen?",
                    "options": ["Colombia", "Ethiopia", "Brazil", "India"],
                    "answer_index": 1,
                    "explanation": "Ethiopia is Arabica's botanical birthplace.",
                },
                {
                    "type": "mcq",
                    "concept": "l1_anatomy",
                    "question": "Which sugar-rich layer stays on the parchment during Honey drying?",
                    "options": ["Mucilage", "Outer skin", "Silverskin only"],
                    "answer_index": 0,
                    "explanation": "Mucilage left on the parchment defines Honey processing.",
                },
                {
                    "type": "true_false",
                    "concept": "l1_storage",
                    "question": "True or False: Keeping an open coffee bag in the refrigerator preserves freshness best.",
                    "options": ["True", "False"],
                    "answer_index": 1,
                    "explanation": "False — condensation and fridge odors stale beans rapidly.",
                },
                {
                    "type": "mcq",
                    "concept": "l1_roast",
                    "question": "How does darker roasting affect bean solubility?",
                    "options": [
                        "It makes beans more porous and easier to extract",
                        "It makes beans waterproof",
                        "No impact",
                    ],
                    "answer_index": 0,
                    "explanation": "More developed roasts have higher porosity and dissolve faster.",
                },
            ],
        },
    },
    2: {
        "level": 2,
        "pass_threshold_pct": 75,
        "xp_reward": 150,
        "fr": {
            "title": "Évaluation finale — Niveau 2 : Maîtrise de l'espresso",
            "certificate_title": "Attestation interne BaristApp — Extraction Espresso & Dial-in",
            "questions": [
                {
                    "type": "ratio_calc",
                    "concept": "l2_ratio",
                    "question": "Avec 18 g de dose, quel poids liquide en tasse correspond à un ratio de 1:2,5 ?",
                    "options": ["36 g", "42 g", "45 g", "54 g"],
                    "answer_index": 2,
                    "explanation": "18 × 2,5 = 45 g.",
                },
                {
                    "type": "true_false",
                    "concept": "l2_grinder_rule",
                    "question": "Vrai ou faux : un réglage « 40 » sur un moulin correspond au même degré de finesse sur n'importe quel autre moulin.",
                    "options": ["Vrai", "Faux"],
                    "answer_index": 1,
                    "explanation": "Faux : les réglages numériques ne sont jamais comparables entre deux moulins différents.",
                },
                {
                    "type": "extraction_analysis",
                    "concept": "l2_channeling",
                    "question": "Un tirage présente à la fois une acidité piquante et une sécheresse râpeuse en fin de bouche avec un débit soudainement accéléré. Quel diagnostic ?",
                    "options": ["Channeling dans la galette", "Température trop basse uniquement", "Manque de caféine"],
                    "answer_index": 0,
                    "explanation": "Le mélange acidité vive + astringence sèche + débit instable caractérise le channeling.",
                },
                {
                    "type": "mcq",
                    "concept": "l2_dialin",
                    "question": "Quelle est la règle méthodologique essentielle pendant un dial-in ?",
                    "options": [
                        "Modifier une seule variable à la fois et goûter",
                        "Modifier dose, mouture et température ensemble à chaque essai",
                        "Toujours viser exactement 27 secondes",
                    ],
                    "answer_index": 0,
                    "explanation": "Isoler une seule variable permet de comprendre exactement son impact gustatif.",
                },
            ],
        },
        "en": {
            "title": "Final Assessment — Level 2: Espresso Mastery",
            "certificate_title": "BaristApp Internal Completion — Espresso & Dial-In",
            "questions": [
                {
                    "type": "ratio_calc",
                    "concept": "l2_ratio",
                    "question": "With an 18 g dose, what liquid yield equals a 1:2.5 ratio?",
                    "options": ["36 g", "42 g", "45 g", "54 g"],
                    "answer_index": 2,
                    "explanation": "18 × 2.5 = 45 g.",
                },
                {
                    "type": "true_false",
                    "concept": "l2_grinder_rule",
                    "question": "True or False: Setting '40' on one grinder matches '40' on any other grinder.",
                    "options": ["True", "False"],
                    "answer_index": 1,
                    "explanation": "False — numeric grind settings never transfer between different grinders.",
                },
                {
                    "type": "extraction_analysis",
                    "concept": "l2_channeling",
                    "question": "A shot tastes sharply sour and dry/astringent at once after a sudden flow surge. Likely cause?",
                    "options": ["Puck channeling", "Low temperature only", "Low caffeine"],
                    "answer_index": 0,
                    "explanation": "Simultaneous sourness and dry astringency with surging flow is classic channeling.",
                },
                {
                    "type": "mcq",
                    "concept": "l2_dialin",
                    "question": "What is the core methodological rule of dialing in?",
                    "options": [
                        "Change only one variable at a time and taste",
                        "Change dose, grind, and temperature together",
                        "Always hit 27 seconds strictly",
                    ],
                    "answer_index": 0,
                    "explanation": "Single-variable testing clearly connects cause and taste.",
                },
            ],
        },
    },
    3: {
        "level": 3,
        "pass_threshold_pct": 75,
        "xp_reward": 140,
        "fr": {
            "title": "Évaluation finale — Niveau 3 : Boissons lactées & Latte Art",
            "certificate_title": "Attestation interne BaristApp — Texturation & Boissons Lactées",
            "questions": [
                {
                    "type": "mcq",
                    "concept": "l3_temp",
                    "question": "Quelle température cible maximise la douceur naturelle du lait de vache sans dénaturer ses protéines ?",
                    "options": ["35–40 °C", "55–65 °C", "80–85 °C"],
                    "answer_index": 1,
                    "explanation": "55–65 °C révèle le lactose tout en gardant la micro-mousse brillante.",
                },
                {
                    "type": "mcq",
                    "concept": "l3_phases",
                    "question": "Dans quel ordre se déroulent les deux phases de texturation à la vapeur ?",
                    "options": [
                        "D'abord étirement (air jusqu'à ~37 °C), puis vortex buse immergée jusqu'à ~60 °C",
                        "D'abord chauffer à 65 °C, puis injecter l'air à la fin",
                        "Injecter de l'air tout au long jusqu'à ébullition",
                    ],
                    "answer_index": 0,
                    "explanation": "Aérer tôt laisse au vortex le temps de polir les bulles en micro-mousse.",
                },
                {
                    "type": "matching",
                    "concept": "l3_drinks",
                    "question": "Quelle boisson combine ~1:1 d'espresso et de lait chaud peu moussé dans ~100–120 ml ?",
                    "options": ["Latte", "Cortado", "Americano"],
                    "answer_index": 1,
                    "explanation": "Le Cortado coupe l'espresso avec un volume équivalent de lait.",
                },
                {
                    "type": "mcq",
                    "concept": "l3_pour",
                    "question": "Pour faire apparaître le motif blanc en surface en latte art, où doit se trouver le bec du pichet ?",
                    "options": [
                        "À 8 cm au-dessus de la tasse",
                        "Tout près, quasiment au contact de la surface du liquide",
                        "Sous le fond de la tasse",
                    ],
                    "answer_index": 1,
                    "explanation": "Approcher le bec permet à la micro-mousse de glisser sur la crema plutôt que de plonger dessous.",
                },
            ],
        },
        "en": {
            "title": "Final Assessment — Level 3: Milk Drinks & Latte Art",
            "certificate_title": "BaristApp Internal Completion — Milk Texturing & Latte Art",
            "questions": [
                {
                    "type": "mcq",
                    "concept": "l3_temp",
                    "question": "Which temperature window maximizes dairy milk sweetness without scalding proteins?",
                    "options": ["35–40 °C", "55–65 °C", "80–85 °C"],
                    "answer_index": 1,
                    "explanation": "55–65 °C optimizes lactose sweetness and silky texture.",
                },
                {
                    "type": "mcq",
                    "concept": "l3_phases",
                    "question": "What is the right sequence for steaming microfoam?",
                    "options": [
                        "Stretch early (up to ~37 °C), then submerge tip and vortex-polish up to ~60 °C",
                        "Heat to 65 °C first, then aerate at the end",
                        "Aerate continuously until boiling",
                    ],
                    "answer_index": 0,
                    "explanation": "Early aeration lets the vortex refine bubbles into glossy microfoam.",
                },
                {
                    "type": "matching",
                    "concept": "l3_drinks",
                    "question": "Which drink pairs ~1:1 espresso and lightly textured milk in ~100–120 ml?",
                    "options": ["Latte", "Cortado", "Americano"],
                    "answer_index": 1,
                    "explanation": "A Cortado cuts espresso with an equal portion of warm milk.",
                },
                {
                    "type": "mcq",
                    "concept": "l3_pour",
                    "question": "To draw white latte art contrast on the surface, where should the pitcher spout sit?",
                    "options": [
                        "8 cm above the cup",
                        "Right down near the liquid surface",
                        "Against the outer handle",
                    ],
                    "answer_index": 1,
                    "explanation": "Close spout proximity lets microfoam glide atop the crema.",
                },
            ],
        },
    },
    4: {
        "level": 4,
        "pass_threshold_pct": 75,
        "xp_reward": 140,
        "fr": {
            "title": "Évaluation finale — Niveau 4 : Méthodes douces",
            "certificate_title": "Attestation interne BaristApp — Méthodes Douces & Filtre",
            "questions": [
                {
                    "type": "ratio_calc",
                    "concept": "l4_ratio",
                    "question": "Pour un V60 de 250 g d'eau à 60 g/L (ratio 1:16,7), quelle dose de café pesez-vous ?",
                    "options": ["10 g", "15 g", "25 g"],
                    "answer_index": 1,
                    "explanation": "0,25 L × 60 g/L = 15 g.",
                },
                {
                    "type": "mcq",
                    "concept": "l4_bloom",
                    "question": "Pourquoi effectue-t-on un bloom de 30–45 s au début d'un V60 ?",
                    "options": [
                        "Pour évacuer le CO₂ et humidifier uniformément le café",
                        "Pour refroidir la carafe",
                        "Pour colmater le papier",
                    ],
                    "answer_index": 0,
                    "explanation": "Le bloom libère le CO₂ afin que les versements suivants extraient de manière homogène.",
                },
                {
                    "type": "error_id",
                    "concept": "l4_moka",
                    "question": "Quelle erreur gâche le plus souvent une cafetière Moka ?",
                    "options": [
                        "Mettre de l'eau chaude dans la base",
                        "Tasser le café et laisser bouillir/crachoter à feu vif",
                        "Retirer du feu dès le blanchiment",
                    ],
                    "answer_index": 1,
                    "explanation": "Ne jamais tasser le café en Moka et stopper avant la vapeur brûlante.",
                },
                {
                    "type": "mcq",
                    "concept": "l4_iced",
                    "question": "Quelle méthode glacée préserve le mieux les arômes floraux et agrumes d'un café clair ?",
                    "options": ["Flash Brew (filtre chaud versé sur glaçons)", "Cold Brew 36 h", "Espresso refroidi à l'air"],
                    "answer_index": 0,
                    "explanation": "L'extraction à chaud du Flash Brew capture les arômes volatils avant refroidissement instantané.",
                },
            ],
        },
        "en": {
            "title": "Final Assessment — Level 4: Filter & Immersion Methods",
            "certificate_title": "BaristApp Internal Completion — Filter & Immersion Brewing",
            "questions": [
                {
                    "type": "ratio_calc",
                    "concept": "l4_ratio",
                    "question": "For a 250 g V60 at 60 g/L (1:16.7), what coffee dose do you weigh?",
                    "options": ["10 g", "15 g", "25 g"],
                    "answer_index": 1,
                    "explanation": "0.25 L × 60 g/L = 15 g.",
                },
                {
                    "type": "mcq",
                    "concept": "l4_bloom",
                    "question": "Why do you bloom a V60 for 30–45 s?",
                    "options": [
                        "To vent CO₂ and evenly wet all grounds",
                        "To cool the server",
                        "To clog the paper",
                    ],
                    "answer_index": 0,
                    "explanation": "Blooming releases CO₂ so water penetrates evenly.",
                },
                {
                    "type": "error_id",
                    "concept": "l4_moka",
                    "question": "Which habit most commonly ruins a Moka pot brew?",
                    "options": [
                        "Preheating base water",
                        "Tamping the grounds tightly and letting it sputter on high heat",
                        "Pulling off heat as flow blonds",
                    ],
                    "answer_index": 1,
                    "explanation": "Never tamp a Moka basket and cut heat before violent sputtering.",
                },
                {
                    "type": "mcq",
                    "concept": "l4_iced",
                    "question": "Which iced method preserves delicate floral/citrus aromatics best?",
                    "options": ["Flash Brew (hot pour-over onto ice)", "36-hour Cold Brew", "Stale cooled espresso"],
                    "answer_index": 0,
                    "explanation": "Hot water extracts bright aromatics that ice locks in immediately.",
                },
            ],
        },
    },
    5: {
        "level": 5,
        "pass_threshold_pct": 75,
        "xp_reward": 160,
        "fr": {
            "title": "Évaluation finale — Niveau 5 : Science du café",
            "certificate_title": "Attestation interne BaristApp — Science & Analyse Sensorielle",
            "questions": [
                {
                    "type": "mcq",
                    "concept": "l5_ey_tds",
                    "question": "Que faut-il obligatoirement mesurer pour calculer un rendement d'extraction (EY%) réel ?",
                    "options": ["Le TDS% au réfractomètre (en plus de la dose et du poids liquide)", "La durée uniquement", "La couleur de la crema"],
                    "answer_index": 0,
                    "explanation": "EY% = (Yield × TDS%) ÷ Dose ; sans mesure TDS réelle, aucun EY% n'est calculable.",
                },
                {
                    "type": "mcq",
                    "concept": "l5_water",
                    "question": "Dans la chimie de l'eau, quel paramètre tamponne et neutralise l'acidité du café ?",
                    "options": ["L'alcalinité (bicarbonates / KH)", "L'azote", "La couleur de la carafe"],
                    "answer_index": 0,
                    "explanation": "Les bicarbonates (KH) neutralisent les acides ; en excès ils aplatissent la tasse.",
                },
                {
                    "type": "mcq",
                    "concept": "l5_solubility",
                    "question": "Quelle fraction approximative du grain de café torréfié est réellement soluble dans l'eau ?",
                    "options": ["~10 %", "~28–30 %", "~85 %"],
                    "answer_index": 1,
                    "explanation": "Environ 70 % reste sous forme de cellulose insoluble.",
                },
                {
                    "type": "scenario",
                    "concept": "l5_defects",
                    "question": "Un goût rance et amer affecte tous vos cafés frais depuis deux semaines. Quelle cause vérifier en priorité ?",
                    "options": [
                        "L'hygiène du groupe/porte-filtre/moulin (huiles oxydées) et la qualité de l'eau",
                        "Tous les cafés de la planète sont subitement mauvais",
                        "Changer de tasse",
                    ],
                    "answer_index": 0,
                    "explanation": "Une variable partagée (propreté matériel ou eau) explique un défaut présent sur tous vos cafés.",
                },
            ],
        },
        "en": {
            "title": "Final Assessment — Level 5: Coffee Science",
            "certificate_title": "BaristApp Internal Completion — Coffee Science & Sensory",
            "questions": [
                {
                    "type": "mcq",
                    "concept": "l5_ey_tds",
                    "question": "What measurement is strictly required to calculate real Extraction Yield (EY%)?",
                    "options": ["Measured TDS% via refractometer (plus dose and beverage weight)", "Shot time alone", "Crema color"],
                    "answer_index": 0,
                    "explanation": "EY% requires an actual TDS measurement alongside dose and yield.",
                },
                {
                    "type": "mcq",
                    "concept": "l5_water",
                    "question": "Which water chemistry metric buffers and neutralizes coffee acidity?",
                    "options": ["Alkalinity (bicarbonates / KH)", "Nitrogen", "Pitcher material"],
                    "answer_index": 0,
                    "explanation": "Bicarbonates buffer acidity; too much KH makes bright coffees taste flat.",
                },
                {
                    "type": "mcq",
                    "concept": "l5_solubility",
                    "question": "Roughly what share of a roasted bean is water-soluble?",
                    "options": ["~10%", "~28–30%", "~85%"],
                    "answer_index": 1,
                    "explanation": "About 70% of the bean is insoluble cellulose fiber.",
                },
                {
                    "type": "scenario",
                    "concept": "l5_defects",
                    "question": "A rancid bitter off-flavor suddenly affects every fresh coffee you brew. What do you inspect first?",
                    "options": [
                        "Grouphead/portafilter/grinder hygiene (rancid oils) and water quality",
                        "Assume every roaster failed simultaneously",
                        "Buy new cups",
                    ],
                    "answer_index": 0,
                    "explanation": "A common taint across all coffees points to dirty gear or water.",
                },
            ],
        },
    },
    6: {
        "level": 6,
        "pass_threshold_pct": 75,
        "xp_reward": 200,
        "fr": {
            "title": "Évaluation finale — Niveau 6 : Home Barista avancé",
            "certificate_title": "Attestation interne BaristApp — Home Barista Avancé",
            "questions": [
                {
                    "type": "mcq",
                    "concept": "l6_turbo",
                    "question": "Pourquoi un Turbo Shot (~15–20 s, mouture plus ouverte, ratio ~1:2,5–1:3) fonctionne-t-il souvent si bien sur les cafés clairs ?",
                    "options": [
                        "Il réduit la compaction et le channeling tout en maintenant une extraction élevée et claire",
                        "Il supprime le besoin de peser le café",
                        "Il extrait à 15 bars",
                    ],
                    "answer_index": 0,
                    "explanation": "Une mouture plus ouverte évite les fractures de galette et augmente la répétabilité et la clarté.",
                },
                {
                    "type": "error_id",
                    "concept": "l6_burrs",
                    "question": "Comment nettoyer les meules en acier d'un moulin sans les endommager ?",
                    "options": [
                        "Exclusivement à sec (pinceau, soufflette, chiffon sec)",
                        "En les faisant tremper dans l'eau chaude",
                        "Au lave-vaisselle",
                    ],
                    "answer_index": 0,
                    "explanation": "L'eau provoque la rouille des meules en acier : nettoyage à sec uniquement.",
                },
                {
                    "type": "mcq",
                    "concept": "l6_blind",
                    "question": "Pour comparer deux recettes de manière fiable sans biais, quelles conditions réunir ?",
                    "options": [
                        "Dégustation à l'aveugle et à température de service identique",
                        "Goûter une tasse brûlante et l'autre froide",
                        "Changer deux variables à la fois",
                    ],
                    "answer_index": 0,
                    "explanation": "Température identique + anonymat éliminent les biais sensoriels.",
                },
                {
                    "type": "ratio_calc",
                    "concept": "l6_flow",
                    "question": "Un tirage produit 45 g en 18 secondes. Quel est son débit moyen ?",
                    "options": ["1,5 g/s", "2,5 g/s", "3,2 g/s"],
                    "answer_index": 1,
                    "explanation": "45 g ÷ 18 s = 2,5 g/s (typique d'un turbo shot).",
                },
            ],
        },
        "en": {
            "title": "Final Assessment — Level 6: Advanced Home Barista",
            "certificate_title": "BaristApp Internal Completion — Advanced Home Barista",
            "questions": [
                {
                    "type": "mcq",
                    "concept": "l6_turbo",
                    "question": "Why do Turbo Shots (~15–20 s, coarser grind, ~1:2.5–1:3) often shine on light roasts?",
                    "options": [
                        "Lower puck compaction reduces channeling while achieving high, clean extraction",
                        "They eliminate the need for a scale",
                        "They pull at 15 bar",
                    ],
                    "answer_index": 0,
                    "explanation": "Coarser grinds cut channeling and increase sweetness and repeatability.",
                },
                {
                    "type": "error_id",
                    "concept": "l6_burrs",
                    "question": "How should steel grinder burrs be cleaned safely?",
                    "options": [
                        "Strictly dry (soft brush, blower, dry cloth)",
                        "Soaking in hot soapy water",
                        "In the dishwasher",
                    ],
                    "answer_index": 0,
                    "explanation": "Water causes steel burrs to rust — always clean dry.",
                },
                {
                    "type": "mcq",
                    "concept": "l6_blind",
                    "question": "How do you run an unbiased recipe comparison?",
                    "options": [
                        "Taste blind at equal cup temperature",
                        "Taste one piping hot and the other cold",
                        "Change two variables at once",
                    ],
                    "answer_index": 0,
                    "explanation": "Equal temperature and blinding neutralize confirmation bias.",
                },
                {
                    "type": "ratio_calc",
                    "concept": "l6_flow",
                    "question": "A shot yields 45 g in 18 seconds. What is its average flow rate?",
                    "options": ["1.5 g/s", "2.5 g/s", "3.2 g/s"],
                    "answer_index": 1,
                    "explanation": "45 g ÷ 18 s = 2.5 g/s.",
                },
            ],
        },
    },
}


# =============================================================================
# 6 CONNECTED HANDS-ON LAB MISSIONS (directly reuse BaristApp's `extractions`!)
# =============================================================================
ACADEMY_EXERCISES: list[dict[str, Any]] = [
    {
        "id": "mission-grind-trio",
        "lesson_slug": "l2-grinder-grind",
        "level": 2,
        "target_extractions": 3,
        "default_method": "espresso",
        "xp_reward": 100,
        "fr": {
            "title": "Expérience Mouture : 3 espressos progressifs",
            "goal": "Préparer 3 espressos en gardant exactement la même dose et le même ratio cible, mais en modifiant progressivement votre réglage de mouture (plus grossier → moyen → plus fin).",
            "protocol": [
                "Choisissez un café et fixez votre dose (ex. 16 g ou 18 g) et votre poids liquide cible (ex. 1:2).",
                "Tirez 3 espressos espacés dans le temps (pas besoin de tout boire d'un coup !) en changeant uniquement la mouture de 2 à 3 crans entre chaque essai.",
                "Enregistrez chaque tirage via le bouton « Enregistrer une extraction de la mission » avec votre note et vos sensations d'acidité/amertume.",
                "Comparez les résultats côte à côte puis validez la mission pour obtenir votre analyse automatique !",
            ],
            "focus_metric": "grind_setting",
        },
        "en": {
            "title": "Grind Experiment: 3 Progressive Espressos",
            "goal": "Pull 3 espressos keeping dose and target ratio identical while stepping grind progressively (coarser → medium → finer).",
            "protocol": [
                "Pick one coffee and lock your dose (e.g., 16 g or 18 g) and target yield (e.g., 1:2).",
                "Pull 3 shots (spaced naturally across your day — no need to over-caffeinate!) changing only grind by 2–3 clicks/steps each time.",
                "Log each shot via 'Log mission extraction' with tasting rating and acidity/bitterness impressions.",
                "Compare all 3 results side by side and complete the mission for automatic data analysis!",
            ],
            "focus_metric": "grind_setting",
        },
    },
    {
        "id": "mission-ratio-duel",
        "lesson_slug": "ratio-and-scale",
        "level": 2,
        "target_extractions": 2,
        "default_method": "espresso",
        "xp_reward": 80,
        "fr": {
            "title": "Duel de ratios : 1:1,8 vs 1:2,5",
            "goal": "Préparer 2 espressos avec exactement la même dose et la même mouture, en arrêtant simplement la balance à deux poids liquides différents (court vs allongé).",
            "protocol": [
                "Gardez café, dose et réglage de mouture strictement identiques.",
                "Extraction 1 : stoppez autour de 1:1,8 (ex. 18 g → 32 g). Notez corps, intensité et acidité.",
                "Extraction 2 : stoppez autour de 1:2,5 (ex. 18 g → 45 g). Notez douceur, clarté et finale.",
                "Comparez les deux tasses dans votre journal et validez la mission.",
            ],
            "focus_metric": "brew_ratio",
        },
        "en": {
            "title": "Ratio Duel: 1:1.8 vs. 1:2.5",
            "goal": "Pull 2 espressos with identical dose and grind, stopping the scale at a short yield vs. a longer yield.",
            "protocol": [
                "Keep coffee, dose, and grind setting strictly identical.",
                "Shot 1: stop near 1:1.8 (e.g., 18 g → 32 g). Log body, intensity, and acidity.",
                "Shot 2: stop near 1:2.5 (e.g., 18 g → 45 g). Log sweetness, clarity, and finish.",
                "Compare both pulls and complete the mission for your analysis.",
            ],
            "focus_metric": "brew_ratio",
        },
    },
    {
        "id": "mission-puck-consistency",
        "lesson_slug": "l2-puck-prep",
        "level": 2,
        "target_extractions": 2,
        "default_method": "espresso",
        "xp_reward": 75,
        "fr": {
            "title": "Défi régularité de la galette",
            "goal": "Enregistrer 2 espressos à paramètres strictement identiques en soignant WDT et tassage droit pour mesurer la répétabilité réelle de votre débit (g/s).",
            "protocol": [
                "Appliquez exactement la même dose, mouture, distribution WDT et tassage bien droit sur 2 tirages.",
                "Consignez temps, poids liquide et qualité de galette dans BaristApp.",
                "Vérifiez l'écart de débit moyen entre vos deux tirages !",
            ],
            "focus_metric": "avg_flow_rate_g_s",
        },
        "en": {
            "title": "Puck Prep Repeatability Challenge",
            "goal": "Log 2 espressos at identical settings with disciplined WDT and level tamping to measure your real flow-rate repeatability (g/s).",
            "protocol": [
                "Repeat identical dose, grind, fine WDT, and level tamp across 2 pulls.",
                "Log duration, yield, and puck prep rating in BaristApp.",
                "Inspect how tightly your average flow rate matches across both shots!",
            ],
            "focus_metric": "avg_flow_rate_g_s",
        },
    },
    {
        "id": "mission-milk-texture",
        "lesson_slug": "l3-steaming-microfoam",
        "level": 3,
        "target_extractions": 2,
        "default_method": "espresso",
        "xp_reward": 75,
        "fr": {
            "title": "Atelier Micro-mousse : Cappuccino vs Flat White",
            "goal": "Préparer deux boissons lactées (ex. Cappuccino et Flat White) en adaptant le temps d'étirement (~37 °C) et en stoppant la vapeur autour de 60 °C.",
            "protocol": [
                "Boisson 1 (Flat White) : étirement très léger (+20 % volume), vortex soyeux jusqu'à ~60 °C.",
                "Boisson 2 (Cappuccino) : étirement un peu plus généreux (+35–40 %), vortex brillant jusqu'à ~60 °C.",
                "Enregistrez les 2 boissons avec leur type de boisson et leur note de texture en bouche.",
            ],
            "focus_metric": "mouthfeel",
        },
        "en": {
            "title": "Microfoam Lab: Cappuccino vs. Flat White",
            "goal": "Prepare two milk drinks (e.g., Flat White and Cappuccino) adjusting stretching volume while stopping near 60 °C.",
            "protocol": [
                "Drink 1 (Flat White): minimal stretch (+20%), silky vortex up to ~60 °C.",
                "Drink 2 (Cappuccino): fuller stretch (+35–40%), glossy vortex up to ~60 °C.",
                "Log both drinks with drink type and mouthfeel notes.",
            ],
            "focus_metric": "mouthfeel",
        },
    },
    {
        "id": "mission-filter-pour",
        "lesson_slug": "l4-filter-variables",
        "level": 4,
        "target_extractions": 2,
        "default_method": "v60",
        "xp_reward": 80,
        "fr": {
            "title": "Labo Méthode Douce : comparer 2 réglages filtre",
            "goal": "Réaliser 2 cafés filtres (V60, Chemex ou AeroPress) du même café en ne modifiant qu'une seule variable (mouture OU ratio).",
            "protocol": [
                "Extraction 1 : votre recette de référence (ex. 15 g / 250 g).",
                "Extraction 2 : modifiez une seule variable (ex. mouture plus fine de 3 clics ou ratio 1:15 vs 1:17).",
                "Notez temps total d'écoulement, clarté et douceur pour valider la mission.",
            ],
            "focus_metric": "duration_s",
        },
        "en": {
            "title": "Filter Brewing Lab: Single-Variable Test",
            "goal": "Brew 2 filter cups (V60, Chemex, or AeroPress) of the same coffee changing just one variable (grind OR ratio).",
            "protocol": [
                "Brew 1: baseline recipe (e.g., 15 g / 250 g).",
                "Brew 2: adjust only one variable (e.g., 3 clicks finer or 1:15 vs. 1:17).",
                "Log drawdown time, sweetness, and clarity to complete the mission.",
            ],
            "focus_metric": "duration_s",
        },
    },
    {
        "id": "mission-water-showdown",
        "lesson_slug": "l5-water-chemistry",
        "level": 5,
        "target_extractions": 2,
        "default_method": "espresso",
        "xp_reward": 90,
        "fr": {
            "title": "Comparatif Eau : même café, deux eaux différentes",
            "goal": "Comparer deux extractions identiques préparées avec deux eaux différentes (ex. robinet vs eau de source douce ou filtrée) en renseignant le champ « Eau ».",
            "protocol": [
                "Extraction 1 : votre eau habituelle (indiquez-la dans le champ « Eau utilisée »).",
                "Extraction 2 : une eau douce à faible minéralité (ex. Volvic / filtrée) aux mêmes réglages.",
                "Comparez vivacité aromatique, douceur et longueur en bouche !",
            ],
            "focus_metric": "water_type",
        },
        "en": {
            "title": "Water Showdown: Same Coffee, Two Waters",
            "goal": "Compare 2 identical brews made with two different waters (e.g., tap vs. soft spring/filtered water) using the 'Water type' field.",
            "protocol": [
                "Brew 1: your everyday water (record it in 'Water type').",
                "Brew 2: soft low-mineral water at identical dose, grind, and ratio.",
                "Compare fruit clarity, sweetness, and finish length!",
            ],
            "focus_metric": "water_type",
        },
    },
]
