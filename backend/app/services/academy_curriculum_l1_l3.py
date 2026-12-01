"""Coffee Academy Curriculum — Levels 1 to 3 (Fundamentals, Espresso, Milk Drinks).

Every lesson contains original, technically accurate bilingual (FR/EN) pedagogy:
objective, detailed course sections, optional SVG diagram reference, concrete example,
common mistakes, hands-on exercise, interactive multi-type quiz with explanations,
essential takeaways, and reliable specialty coffee references.
"""

from __future__ import annotations

from typing import Any

LEVELS_1_TO_3_LESSONS: list[dict[str, Any]] = [
    # =========================================================================
    # LEVEL 1 — LES FONDAMENTAUX / FUNDAMENTALS (8 lessons)
    # =========================================================================
    {
        "slug": "l1-coffee-history",
        "level": 1,
        "track": "beginner",
        "order": 1,
        "duration_min": 6,
        "defect_tags": [],
        "diagram_key": None,
        "suggested_origin_code": "ET",
        "fr": {
            "title": "Histoire du café : des forêts d'Éthiopie aux cafés de spécialité",
            "objective": "Situer les grandes étapes historiques du café et comprendre l'émergence de la troisième vague.",
            "summary": "Du berceau éthiopien au port de Mokha, puis des cafés européens jusqu'à la traçabilité moderne du café de spécialité.",
            "sections": [
                {
                    "heading": "Des hauts plateaux éthiopiens au Yémen",
                    "body": "Coffea arabica est originaire des forêts d'altitude du sud-ouest de l'Éthiopie. Dès le XVe siècle, le café est cultivé en terrasses au Yémen et consommé dans les cercles soufis pour soutenir les veillées nocturnes. Le port de Mokha devient alors la première grande plaque tournante du commerce mondial du grain vert.",
                },
                {
                    "heading": "Diffusion mondiale et maisons de café",
                    "body": "Aux XVIIe et XVIIIe siècles, le café se répand dans l'Empire ottoman, puis en Europe (Venise, Londres, Paris, Vienne) où les cafés deviennent des lieux d'échanges culturels et scientifiques. Les puissances coloniales acclimatent ensuite des plants d'Arabica à Java, dans les Caraïbes, au Brésil et dans les Andes.",
                },
                {
                    "heading": "Les trois vagues du café",
                    "body": "On distingue souvent trois grandes ères : la première vague (démocratisation industrielle et café soluble), la deuxième vague (essors des chaînes espresso et boissons lactées dans les années 1970–1990) et la troisième vague, qui traite le café comme un produit agricole de terroir : traçabilité à la ferme, torréfactions plus respectueuses et méthodes d'extraction précises.",
                },
            ],
            "example": "Une grande part des variétés Typica et Bourbon cultivées aujourd'hui en Amérique latine descend de quelques plants transitant par le Yémen, l'île Bourbon (La Réunion) et Java au XVIIIe siècle.",
            "common_mistakes": [
                "Confondre l'origine botanique du café (Éthiopie) avec son premier centre de culture commerciale (Yémen).",
                "Croire que « café de spécialité » signifie uniquement torréfaction très claire : la définition SCA repose avant tout sur la qualité du grain vert (score ≥ 80/100) et l'absence de défauts majeurs.",
            ],
            "exercise": "Observez le paquet de café que vous utilisez aujourd'hui et relevez tous les indices de traçabilité (pays, région, station de lavage ou ferme, variété, procédé).",
            "takeaways": [
                "Coffea arabica naît en Éthiopie ; sa première culture commerciale se structure au Yémen (Mokha).",
                "La troisième vague met l'accent sur le terroir, la traçabilité et la précision d'extraction.",
                "L'histoire coloniale et botanique explique la faible diversité génétique historique hors d'Éthiopie.",
            ],
            "sources": [
                "James Hoffmann — The World Atlas of Coffee",
                "Jonathan Morris — Coffee: A Global History",
                "Specialty Coffee Association (SCA)",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "history_origin",
                    "question": "Quel pays est reconnu comme le berceau botanique sauvage de Coffea arabica ?",
                    "options": ["Le Brésil", "L'Éthiopie", "La Colombie", "L'Indonésie"],
                    "answer_index": 1,
                    "explanation": "Coffea arabica pousse à l'état sauvage dans les forêts d'altitude du sud-ouest de l'Éthiopie avant d'être cultivé au Yémen puis diffusé mondialement.",
                },
                {
                    "type": "true_false",
                    "concept": "third_wave",
                    "question": "Vrai ou faux : le café de spécialité repose uniquement sur une torréfaction très claire.",
                    "options": ["Vrai", "Faux"],
                    "answer_index": 1,
                    "explanation": "Faux. Le café de spécialité se définit d'abord par la qualité agricole du grain vert (score ≥ 80/100 selon le protocole SCA) et sa traçabilité ; il existe d'excellents cafés de spécialité torréfiés medium.",
                },
            ],
        },
        "en": {
            "title": "History of Coffee: From Ethiopian Forests to Specialty",
            "objective": "Trace coffee's major historical milestones and understand what defines third-wave specialty coffee.",
            "summary": "From Ethiopia and the port of Mokha through European coffeehouses to modern farm-level traceability.",
            "sections": [
                {
                    "heading": "From Ethiopian Highlands to Yemen",
                    "body": "Coffea arabica originated in the highland forests of southwestern Ethiopia. By the 15th century, coffee was cultivated on terraced farms in Yemen and brewed in Sufi communities. The port of Mokha became the earliest hub of the international green coffee trade.",
                },
                {
                    "heading": "Global Spread and Coffeehouse Culture",
                    "body": "Across the 17th and 18th centuries, coffeehouses blossomed across the Ottoman Empire and Europe as centers of debate and commerce. Seedlings were transported to Java, Réunion (Bourbon), the Caribbean, Brazil, and the Andes, shaping today's producing belt.",
                },
                {
                    "heading": "The Three Waves of Coffee",
                    "body": "First-wave coffee focused on mass convenience and shelf stability; second-wave popularized espresso bars and specialty milk drinks; third-wave treats coffee as a seasonal agricultural craft centered on traceability, respectful roasting, and deliberate brewing.",
                },
            ],
            "example": "Most traditional Typica and Bourbon trees in Latin America descend from a tiny bottleneck of plants carried via Yemen, Réunion, and Java in the 1700s.",
            "common_mistakes": [
                "Confusing botanical origin (Ethiopia) with the first commercial cultivation hub (Yemen).",
                "Assuming specialty coffee always means ultra-light roasts — SCA specialty status starts with green bean quality (80+ points).",
            ],
            "exercise": "Inspect your current coffee bag and note every traceability detail available (country, region, washing station, varietal, process).",
            "takeaways": [
                "Coffea arabica is native to Ethiopia and first commercialized in Yemen.",
                "Third-wave coffee prioritizes agricultural traceability, terroir, and brewing precision.",
                "Historical plant migration created the foundation of modern Typica and Bourbon lineages.",
            ],
            "sources": [
                "James Hoffmann — The World Atlas of Coffee",
                "Jonathan Morris — Coffee: A Global History",
                "Specialty Coffee Association (SCA)",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "history_origin",
                    "question": "Which country is recognized as the native botanical birthplace of Coffea arabica?",
                    "options": ["Brazil", "Ethiopia", "Colombia", "Indonesia"],
                    "answer_index": 1,
                    "explanation": "Wild Coffea arabica evolved in Ethiopia's highland forests before spreading to Yemen and the wider tropics.",
                },
                {
                    "type": "true_false",
                    "concept": "third_wave",
                    "question": "True or False: Specialty coffee is defined exclusively by ultra-light roasting.",
                    "options": ["True", "False"],
                    "answer_index": 1,
                    "explanation": "False. Specialty coffee is rooted in green coffee quality (80+ SCA score) and traceability across a spectrum of roast profiles.",
                },
            ],
        },
    },
    {
        "slug": "l1-species",
        "level": 1,
        "track": "beginner",
        "order": 2,
        "duration_min": 6,
        "defect_tags": [],
        "diagram_key": None,
        "suggested_origin_code": "VN",
        "fr": {
            "title": "Arabica, Robusta et autres espèces de caféier",
            "objective": "Comparer les caractéristiques agronomiques, chimiques et sensorielles des principales espèces du genre Coffea.",
            "summary": "Comprendre les différences entre Arabica, Canephora (Robusta), Liberica et Eugenioides sans idées reçues.",
            "sections": [
                {
                    "heading": "Coffea arabica (~60 % de la production mondiale)",
                    "body": "Espèce tétraploïde (44 chromosomes) issue d'un croisement naturel entre Coffea canephora et Coffea eugenioides. L'Arabica s'épanouit généralement entre 900 et 2 200 m d'altitude, contient davantage de lipides et de sucres et moins de caféine (~1,1–1,5 %), ce qui favorise une grande diversité aromatique et une acidité plus fine.",
                },
                {
                    "heading": "Coffea canephora / Robusta (~40 %)",
                    "body": "Plus résistant à la chaleur, aux basses altitudes et à certains parasites grâce à sa teneur en caféine presque doublée (~2–2,7 %) et à ses acides chlorogéniques. Longtemps cantonné aux mélanges bas de gamme, le mouvement « Fine Robusta » (notamment au Viêt Nam, en Inde ou en Ouganda) montre qu'un Canephora récolté mûr et bien traité peut offrir une tasse propre, chocolatée et intense.",
                },
                {
                    "heading": "Espèces rares : Liberica, Excelsa et Eugenioides",
                    "body": "Coffea liberica (aux grains asymétriques et notes boisées/fruitées singulières), Excelsa et Coffea eugenioides (très faible en caféine, très doux) représentent moins de 2 % du marché mais suscitent un fort intérêt scientifique face au changement climatique.",
                },
            ],
            "example": "Un espresso italien traditionnel intègre parfois 10 à 20 % de Robusta pour renforcer le corps, la crema et la puissance chocolatée, tandis qu'un 100 % Arabica d'altitude mettra plutôt en avant complexité et douceur fruitée.",
            "common_mistakes": [
                "Penser que tout Robusta est forcément mauvais ou brûlé : la qualité dépend aussi de la maturité à la récolte et du soin post-récolte.",
                "Croire que la crema épaisse garantit automatiquement une meilleure qualité gustative.",
            ],
            "exercise": "Vérifiez dans votre bibliothèque BaristApp l'espèce et la variété botanique de vos cafés actuels (ex. Bourbon, Caturra, SL28, Heirloom).",
            "takeaways": [
                "Arabica : plus riche en sucres/lipides, moins de caféine (~1,2 %), palette aromatique très large.",
                "Canephora (Robusta) : plus robuste agronomiquement, ~2× plus de caféine, corps dense et crema abondante.",
                "Des espèces rares (Liberica, Eugenioides, Stenophylla) sont étudiées pour la résilience climatique.",
            ],
            "sources": [
                "World Coffee Research — Coffee Varieties & Species",
                "Coffee Quality Institute (CQI) — Fine Robusta Standards",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "species_caffeine",
                    "question": "Pourquoi Coffea canephora (Robusta) résiste-t-il naturellement mieux à certains insectes que l'Arabica ?",
                    "options": [
                        "Parce qu'il pousse uniquement au-dessus de 2 200 m",
                        "Grâce à sa teneur nettement plus élevée en caféine et composés phénoliques",
                        "Parce qu'il ne produit pas de cerises",
                    ],
                    "answer_index": 1,
                    "explanation": "La caféine agit comme un répulsif naturel pour la plante ; le Robusta en contient environ le double de l'Arabica.",
                },
                {
                    "type": "matching",
                    "concept": "species_traits",
                    "question": "Quelle association espèce ↔ caractéristique est exacte ?",
                    "options": [
                        "Arabica → ~2,5 % de caféine et basse altitude",
                        "Robusta → ~2 à 2,7 % de caféine, plus résistant à la chaleur",
                        "Eugenioides → plus fort en caféine que le Robusta",
                    ],
                    "answer_index": 1,
                    "explanation": "Coffea canephora (Robusta) tolère mieux la chaleur et contient environ 2–2,7 % de caféine, alors qu'Eugenioides est très faible en caféine.",
                },
            ],
        },
        "en": {
            "title": "Arabica, Robusta & Other Coffee Species",
            "objective": "Compare the botanical, chemical, and sensory traits of major Coffea species without myths.",
            "summary": "Understand Arabica, Canephora (Robusta), Liberica, and Eugenioides across elevation, chemistry, and cup profile.",
            "sections": [
                {
                    "heading": "Coffea arabica (~60% of global output)",
                    "body": "A natural tetraploid hybrid of Coffea canephora and Coffea eugenioides, Arabica typically thrives at 900–2,200 m. Higher lipid and sucrose levels paired with lower caffeine (~1.1–1.5%) yield refined acidity and wide aromatic complexity.",
                },
                {
                    "heading": "Coffea canephora / Robusta (~40%)",
                    "body": "More tolerant of heat, lower elevations, and pests thanks to roughly double the caffeine (~2.0–2.7%) and higher chlorogenic acids. While commodity Robusta earned a harsh reputation, carefully harvested Fine Robusta (Vietnam, India, Uganda) can be clean, nutty, and cocoa-rich.",
                },
                {
                    "heading": "Rare Species: Liberica, Excelsa & Eugenioides",
                    "body": "Making up under 2% of production, Liberica and ultra-low-caffeine Eugenioides offer unusual flavor profiles and vital genetic resilience as climate patterns shift.",
                },
            ],
            "example": "Classic Italian espresso blends may include 10–20% Robusta for dense body and thick crema, while single-origin highland Arabicas highlight clarity and nuanced fruit sweetness.",
            "common_mistakes": [
                "Assuming all Robusta is inherently defective — careful picking and processing make a dramatic difference.",
                "Equating thicker crema with automatically better flavor.",
            ],
            "exercise": "Review your coffees in BaristApp and note their botanical varietals (e.g., Bourbon, Caturra, SL28, Landraces).",
            "takeaways": [
                "Arabica has higher sugars/lipids and ~1.2% caffeine, supporting aromatic complexity.",
                "Robusta has ~2× the caffeine, greater heat resilience, and heavy body.",
                "Rare species like Eugenioides and Stenophylla are key to coffee's future resilience.",
            ],
            "sources": [
                "World Coffee Research — Coffee Varieties",
                "Coffee Quality Institute (CQI) — Fine Robusta Standards",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "species_caffeine",
                    "question": "Why is Coffea canephora (Robusta) naturally more resistant to certain pests than Arabica?",
                    "options": [
                        "It only grows above 2,200 m",
                        "It contains roughly twice as much caffeine and phenolic compounds",
                        "It grows without fruit pulp",
                    ],
                    "answer_index": 1,
                    "explanation": "Caffeine acts as a natural defense compound in the plant, and Robusta carries roughly twice the concentration of Arabica.",
                },
                {
                    "type": "matching",
                    "concept": "species_traits",
                    "question": "Which species ↔ trait pairing is accurate?",
                    "options": [
                        "Arabica → ~2.5% caffeine and low elevation",
                        "Robusta → ~2.0–2.7% caffeine, stronger heat tolerance",
                        "Eugenioides → higher caffeine than Robusta",
                    ],
                    "answer_index": 1,
                    "explanation": "Robusta carries ~2.0–2.7% caffeine and handles warmer, lower-altitude climates better than Arabica.",
                },
            ],
        },
    },
    {
        "slug": "l1-cherry-anatomy",
        "level": 1,
        "track": "beginner",
        "order": 3,
        "duration_min": 5,
        "defect_tags": [],
        "diagram_key": "cherry_anatomy",
        "suggested_origin_code": "CO",
        "fr": {
            "title": "Anatomie de la cerise de café",
            "objective": "Identifier chaque couche botanique du fruit du caféier et son rôle dans le traitement post-récolte.",
            "summary": "Peau, pulpe, mucilage, parche, pellicule argentée et grain : comprendre le fruit pour comprendre le goût.",
            "sections": [
                {
                    "heading": "Un fruit avant d'être un grain",
                    "body": "Le « grain » de café est en réalité la graine située au cœur d'une drupe appelée cerise de café. De l'extérieur vers l'intérieur, on trouve : l'exocarpe (peau rouge, jaune ou orange à maturité), le mésocarpe (pulpe charnue) et le mucilage (couche gélatineuse riche en sucres et pectines).",
                },
                {
                    "heading": "Les enveloppes protectrices du grain",
                    "body": "Autour des deux graines accolées (ou d'une seule graine ronde appelée caracoli / peaberry dans ~5 % des fruits) se trouvent l'endocarpe — appelé parche (parchment) — puis la fine pellicule argentée (silverskin / chaff) qui se détache pendant la torréfaction.",
                },
                {
                    "heading": "Pourquoi c'est essentiel pour le barista ?",
                    "body": "La méthode de traitement (lavé, honey, naturel) consiste précisément à décider quelles couches du fruit restent au contact du grain pendant la fermentation et le séchage ! De plus, une cerise cueillie verte (immature) manque de sucres et crée des défauts astringents en tasse.",
                },
            ],
            "example": "Dans un procédé Honey, on retire la peau et la pulpe mais on conserve tout ou partie du mucilage sucré pendant le séchage sur la parche.",
            "common_mistakes": [
                "Confondre la parche (coque sèche retirée au déparchage avant export) avec la pellicule argentée (qui part à la torréfaction).",
                "Sous-estimer l'impact de la cueillette sélective à maturité sur la douceur finale.",
            ],
            "exercise": "Observez le sillon central d'un grain torréfié chez vous : la fine peau claire parfois encore visible au creux du sillon est un résidu de pellicule argentée (chaff), tout à fait normal surtout sur les cafés lavés clairs.",
            "takeaways": [
                "Couches externes → internes : peau (exocarpe) → pulpe → mucilage → parche → pellicule argentée → grain (endosperme).",
                "Le mucilage concentre les sucres qui nourrissent la fermentation post-récolte.",
                "Un peaberry (caracoli) est une cerise qui n'a développé qu'une seule graine ovale au lieu de deux.",
            ],
            "sources": [
                "Specialty Coffee Association — Coffee Botany",
                "World Coffee Research — Coffee Cherry Structure",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "cherry_mucilage",
                    "question": "Quelle couche gélatineuse riche en sucres entoure la parche et joue un rôle majeur dans le procédé Honey ?",
                    "options": ["L'exocarpe", "Le mucilage", "La pellicule argentée", "L'embryon"],
                    "answer_index": 1,
                    "explanation": "Le mucilage est la couche sucrée et collante qui adhère à la parche ; son maintien total ou partiel pendant le séchage caractérise les cafés Honey.",
                },
                {
                    "type": "true_false",
                    "concept": "cherry_peaberry",
                    "question": "Vrai ou faux : un « caracoli » (peaberry) correspond à une cerise qui ne contient qu'une seule graine au lieu de deux.",
                    "options": ["Vrai", "Faux"],
                    "answer_index": 0,
                    "explanation": "Vrai ! Environ 5 % des cerises ne fécondent qu'un seul ovule, donnant un grain plus rond appelé peaberry ou caracoli.",
                },
            ],
        },
        "en": {
            "title": "Anatomy of the Coffee Cherry",
            "objective": "Identify every anatomical layer of the coffee cherry and understand how each affects processing.",
            "summary": "Skin, pulp, mucilage, parchment, silverskin, and bean — knowing the fruit explains flavor development.",
            "sections": [
                {
                    "heading": "A Seed Inside a Stone Fruit",
                    "body": "A coffee 'bean' is the seed inside a stone fruit (cherry). Moving inward: the outer skin (exocarp, turning red, yellow, or orange when ripe), fleshy pulp (mesocarp), and sticky sugar-rich mucilage.",
                },
                {
                    "heading": "Protective Seed Layers",
                    "body": "Two flat-sided seeds sit face-to-face (or a single oval 'peaberry' in ~5% of cherries), wrapped in papery parchment (endocarp) and a thin silverskin (chaff) that flakes off during roasting.",
                },
                {
                    "heading": "Why Anatomy Matters in the Cup",
                    "body": "Post-harvest processing (washed, honey, natural) is literally the choice of which cherry layers stay around the seed during fermentation and drying. Picking unripe green cherries starves the bean of sugars and introduces grassy astringency.",
                },
            ],
            "example": "In Honey processing, the outer skin and pulp are removed, while sweet mucilage stays on the parchment throughout drying.",
            "common_mistakes": [
                "Confusing dry parchment (hulled before export) with silverskin/chaff (shed during roasting).",
                "Underestimating how selective ripe-only harvesting drives natural sweetness.",
            ],
            "exercise": "Look closely at the center crease of a roasted bean: the light flaky tissue sometimes visible inside is harmless silverskin (chaff), especially common in lightly roasted washed coffees.",
            "takeaways": [
                "Outer to inner layers: skin → pulp → mucilage → parchment → silverskin → seed.",
                "Mucilage provides fermentable sugars that deeply influence cup profile.",
                "Peaberries occur naturally when only one seed develops inside a cherry.",
            ],
            "sources": [
                "Specialty Coffee Association — Coffee Botany",
                "World Coffee Research",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "cherry_mucilage",
                    "question": "Which sticky, sugar-rich layer clings to the parchment and defines Honey processing?",
                    "options": ["Exocarp", "Mucilage", "Silverskin", "Endosperm"],
                    "answer_index": 1,
                    "explanation": "Mucilage is rich in pectins and sugars; leaving it on during drying creates Honey-processed coffees.",
                },
                {
                    "type": "true_false",
                    "concept": "cherry_peaberry",
                    "question": "True or False: A peaberry is a coffee cherry that developed a single round seed instead of two flat-sided beans.",
                    "options": ["True", "False"],
                    "answer_index": 0,
                    "explanation": "True — about 5% of coffee cherries naturally form a single oval seed known as a peaberry.",
                },
            ],
        },
    },
    {
        "slug": "l1-origins-terroirs",
        "level": 1,
        "track": "beginner",
        "order": 4,
        "duration_min": 6,
        "defect_tags": [],
        "diagram_key": None,
        "suggested_origin_code": "KE",
        "fr": {
            "title": "Origines, ceinture du café et terroirs",
            "objective": "Comprendre comment latitude, altitude, sol et climat influencent la densité et le potentiel aromatique d'un café.",
            "summary": "La ceinture intertropicale, le rôle décisif de l'altitude et les grandes tendances régionales sans stéréotypes.",
            "sections": [
                {
                    "heading": "La ceinture du café",
                    "body": "Le caféier prospère entre les tropiques du Cancer et du Capricorne, où alternent saisons des pluies (floraison) et saisons plus sèches (récolte et séchage). Plus de 50 pays produisent du café, répartis sur trois grands bassins : Afrique & Yémen, Amérique latine & Caraïbes, et Asie-Pacifique.",
                },
                {
                    "heading": "L'altitude : maturité lente et densité",
                    "body": "En altitude (souvent 1 400 à 2 200 m pour l'Arabica de spécialité), les températures plus fraîches ralentissent le développement de la cerise. Le grain accumule davantage de précurseurs aromatiques, d'acides organiques et de sucres, et devient plus dense — ce qui influence aussi la manière dont il se moud et se torréfie.",
                },
                {
                    "heading": "Tendances, pas caricatures",
                    "body": "On associe souvent l'Afrique de l'Est aux notes florales/fruitées, l'Amérique latine à l'équilibre chocolat/caramel/agrumes et l'Asie-Pacifique au corps ample et épicé. Mais ces repères ne sont que des tendances : un Colombie Gesha lavé peut être ultra-floral, et un Indonésie moderne lavé très citronné !",
                },
            ],
            "example": "Comparez dans votre Coffee Passport un Éthiopie cultivé à 2 000 m avec un Brésil cultivé à 1 000 m : la densité du grain éthiopien demande souvent un réglage de mouture différent.",
            "common_mistakes": [
                "Réduire un pays entier à un seul profil gustatif alors que la variété, le procédé et la torréfaction pèsent tout autant.",
                "Confondre pays producteur (où pousse le grain) et pays du torréfacteur.",
            ],
            "exercise": "Ouvrez le module Coffee Passport dans BaristApp, consultez la fiche d'un pays que vous n'avez pas encore dégusté et notez ses altitudes et sa période de récolte.",
            "takeaways": [
                "L'altitude refroidit le microclimat, ralentit la maturation et densifie le grain.",
                "Sols volcaniques, ombrage et variétés locales façonnent le terroir.",
                "Les profils régionaux sont des tendances utiles, jamais des règles absolues.",
            ],
            "sources": [
                "James Hoffmann — The World Atlas of Coffee",
                "International Coffee Organization (ICO)",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "terroir_altitude",
                    "question": "Quel est l'effet principal d'une altitude élevée sur la maturation des cerises d'Arabica ?",
                    "options": [
                        "Elle accélère la maturation et rend le grain plus mou",
                        "Elle ralentit la maturation grâce aux nuits fraîches, favorisant densité et complexité",
                        "Elle supprime toute acidité dans le grain",
                    ],
                    "answer_index": 1,
                    "explanation": "Les températures plus fraîches en altitude allongent le cycle de maturation, permettant une meilleure accumulation de sucres et d'acides organiques.",
                },
                {
                    "type": "true_false",
                    "concept": "terroir_tendencies",
                    "question": "Vrai ou faux : tous les cafés d'un même pays présentent exactement les mêmes arômes en tasse.",
                    "options": ["Vrai", "Faux"],
                    "answer_index": 1,
                    "explanation": "Faux. Région, altitude, variété botanique, fermentation et torréfaction créent d'immenses variations au sein d'un même pays.",
                },
            ],
        },
        "en": {
            "title": "Origins, the Coffee Belt & Terroir",
            "objective": "Understand how latitude, elevation, soil, and climate shape bean density and cup potential.",
            "summary": "Explore the tropical coffee belt, why elevation matters, and regional flavor tendencies without rigid stereotypes.",
            "sections": [
                {
                    "heading": "The Coffee Belt",
                    "body": "Coffee grows between the Tropics of Cancer and Capricorn across three major belts: Africa & Yemen, Latin America & the Caribbean, and Asia-Pacific.",
                },
                {
                    "heading": "Elevation: Slow Ripening and Density",
                    "body": "Cooler temperatures at high elevations (often 1,400–2,200 m for specialty Arabica) slow cherry maturation, producing denser seeds richer in sugars and organic acids.",
                },
                {
                    "heading": "Tendencies, Not Rigid Stereotypes",
                    "body": "East Africa is often linked to florals/berries, Latin America to caramel/citrus/chocolate balance, and Asia-Pacific to rich body and spice — yet varietal, processing, and roasting can easily transcend regional stereotypes.",
                },
            ],
            "example": "A 2,000 m Ethiopian lot is physically denser than a 1,000 m Brazilian lot and will often grind and extract differently.",
            "common_mistakes": [
                "Treating national flavor generalizations as absolute rules.",
                "Confusing the coffee-producing country with the country where the coffee was roasted.",
            ],
            "exercise": "Open Coffee Passport in BaristApp, inspect one country you haven't tasted yet, and check its typical harvest season and altitude.",
            "takeaways": [
                "Higher elevation slows ripening, increasing seed density and flavor precursors.",
                "Volcanic soils, shade canopies, and rainfall define local terroir.",
                "Regional flavor notes are tendencies — never guaranteed formulas.",
            ],
            "sources": [
                "James Hoffmann — The World Atlas of Coffee",
                "International Coffee Organization (ICO)",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "terroir_altitude",
                    "question": "How does higher elevation generally affect Arabica cherry development?",
                    "options": [
                        "It speeds up ripening and lowers density",
                        "Cooler temperatures slow ripening, building denser beans with more flavor precursors",
                        "It removes all acidity from the coffee",
                    ],
                    "answer_index": 1,
                    "explanation": "Slower maturation at cooler mountain elevations lets cherries develop greater sugar and organic acid complexity.",
                },
                {
                    "type": "true_false",
                    "concept": "terroir_tendencies",
                    "question": "True or False: Every coffee from the same country tastes essentially identical.",
                    "options": ["True", "False"],
                    "answer_index": 1,
                    "explanation": "False. Varietal, microclimate, processing method, and roast profile produce dramatic diversity within any single country.",
                },
            ],
        },
    },
    {
        "slug": "l1-processing",
        "level": 1,
        "track": "beginner",
        "order": 5,
        "duration_min": 7,
        "defect_tags": [],
        "diagram_key": None,
        "suggested_origin_code": "CR",
        "fr": {
            "title": "Méthodes de traitement post-récolte",
            "objective": "Distinguer les procédés Lavé, Naturel, Honey, Wet-Hulled et fermentations expérimentales et anticiper leur effet sur l'extraction.",
            "summary": "Du lavage cristallin au séchage en cerise entière : comment le traitement transforme la texture, la douceur et la solubilité.",
            "sections": [
                {
                    "heading": "Voie lavée (Washed / Wet Process)",
                    "body": "La peau et la pulpe sont retirées rapidement après la cueillette, puis le mucilage est dégradé par fermentation contrôlée (12 à 72 h) et rincé à l'eau claire avant séchage en parche. Ce procédé tend à offrir une grande clarté aromatique, une acidité nette et une lecture fidèle du terroir.",
                },
                {
                    "heading": "Voie naturelle (Natural / Dry Process)",
                    "body": "La cerise entière sèche au soleil sur patios ou lits africains pendant 2 à 4 semaines avant décorticage. Les sucres et composés de la pulpe influencent longuement la graine : on observe souvent un corps plus rond, une douceur marquée et des tendances de fruits mûrs ou confiturés.",
                },
                {
                    "heading": "Procédés Honey, Wet-Hulled et fermentations anaérobies",
                    "body": "Le procédé Honey conserve une proportion choisie de mucilage pendant le séchage (Yellow, Red, Black Honey), offrant un pont entre clarté du lavé et rondeur du naturel. En Indonésie, le Giling Basah décortique la parche encore humide (~30–35 % d'humidité). Enfin, les fermentations anaérobies en cuves scellées créent des profils très expressifs et plus solubles.",
                },
            ],
            "example": "Un café naturel ou anaérobie est souvent un peu plus poreux et soluble qu'un lavé de même torréfaction : en espresso ou filtre, il peut s'extraire plus vite et demander une mouture légèrement plus ouverte si l'astringence apparaît.",
            "common_mistakes": [
                "Croire que « Honey » signifie que du miel a été ajouté au café (le nom vient de l'aspect doré et collant du mucilage séché).",
                "Appliquer exactement les mêmes réglages à un lavé dense et un anaérobie très soluble.",
            ],
            "exercise": "Dégustez côte à côte (ou sur deux semaines) un café lavé et un café naturel en notant le corps et la clarté dans votre journal BaristApp.",
            "takeaways": [
                "Lavé : mucilage retiré avant séchage → clarté et acidité précise.",
                "Naturel : séché dans la cerise entière → rondeur, douceur fruitée et solubilité souvent plus élevée.",
                "Honey : séchage avec mucilage sans peau → équilibre douceur/clarté et moindre consommation d'eau.",
            ],
            "sources": [
                "Barista Hustle — Coffee Processing",
                "Lucia Solis — Coffee Fermentation & Processing",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "processing_honey",
                    "question": "D'où vient le nom du procédé « Honey » (Miel) ?",
                    "options": [
                        "On ajoute du miel local dans les cuves de fermentation",
                        "De la texture collante et ambrée du mucilage laissé autour de la parche pendant le séchage",
                        "D'une variété botanique spécifique au Costa Rica",
                    ],
                    "answer_index": 1,
                    "explanation": "Aucun miel n'est ajouté : le terme désigne le mucilage sucré qui caramélise visuellement sur la parche au soleil.",
                },
                {
                    "type": "scenario",
                    "concept": "processing_solubility",
                    "question": "Vous passez d'un Éthiopie lavé à un Colombie fermentation anaérobie de même torréfaction, et votre tasse devient soudainement très intense et légèrement astringente. Quelle piste logique explorer d'abord ?",
                    "options": [
                        "Ouvrir légèrement la mouture ou raccourcir légèrement le ratio, car les cafés très fermentés sont souvent plus solubles",
                        "Monter la température à 99 °C",
                        "Doubler la dose de café",
                    ],
                    "answer_index": 0,
                    "explanation": "Les fermentations prolongées augmentent la porosité et la solubilité du grain ; réduire légèrement l'extraction (mouture un peu plus grossière ou température/ratio plus doux) redonne de la netteté.",
                },
            ],
        },
        "en": {
            "title": "Post-Harvest Processing Methods",
            "objective": "Distinguish Washed, Natural, Honey, Wet-Hulled, and experimental fermentations and anticipate their brewing behavior.",
            "summary": "How removing or keeping cherry layers during drying transforms clarity, sweetness, body, and solubility.",
            "sections": [
                {
                    "heading": "Washed (Wet) Process",
                    "body": "Skin and pulp are removed promptly after harvest, mucilage is broken down via controlled fermentation and washed away, and clean parchment dries slowly. Washed coffees typically emphasize clarity, crisp acidity, and transparent terroir expression.",
                },
                {
                    "heading": "Natural (Dry) Process",
                    "body": "Whole cherries dry intact in the sun for 2–4 weeks before hulling. Extended contact with the fruit tends to build fuller body, jammy berry sweetness, and expressive aromatics.",
                },
                {
                    "heading": "Honey, Wet-Hulled & Anaerobic Fermentations",
                    "body": "Honey removes skin/pulp while keeping controlled amounts of mucilage (Yellow, Red, Black) during drying. Indonesian Wet-Hulled (Giling Basah) removes parchment at high moisture (~30–35%). Sealed-tank anaerobic fermentations intensify aromatics and often increase bean solubility.",
                },
            ],
            "example": "Natural and anaerobic coffees are often more porous and soluble than washed lots of identical roast color, meaning they may extract faster and benefit from slightly gentler extraction.",
            "common_mistakes": [
                "Thinking honey is literally added to Honey-processed coffee.",
                "Treating dense washed beans and highly soluble anaerobic beans identically during dial-in.",
            ],
            "exercise": "Compare a washed coffee and a natural coffee in your BaristApp journal, paying special attention to body and finish cleanliness.",
            "takeaways": [
                "Washed: mucilage removed → clarity and crisp acidity.",
                "Natural: dried inside whole cherry → fuller body, ripe fruit sweetness.",
                "Honey: dried with mucilage intact → balanced sweetness and lower water usage.",
            ],
            "sources": [
                "Barista Hustle — Coffee Processing",
                "Lucia Solis — Coffee Fermentation",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "processing_honey",
                    "question": "Why is the 'Honey' process given that name?",
                    "options": [
                        "Real bee honey is poured into fermentation tanks",
                        "The sticky amber mucilage left on the parchment resembles honey as it dries",
                        "It only uses a varietal called Honey",
                    ],
                    "answer_index": 1,
                    "explanation": "No honey is added — the name refers to the sticky, golden-brown mucilage left on the parchment.",
                },
                {
                    "type": "scenario",
                    "concept": "processing_solubility",
                    "question": "Switching from a washed Ethiopia to an anaerobic Colombia at identical settings yields an overly intense, slightly dry cup. What is a sensible first test?",
                    "options": [
                        "Grind slightly coarser or lower brew temperature slightly, as heavily fermented beans are often more soluble",
                        "Raise water temperature to boiling",
                        "Double the coffee dose",
                    ],
                    "answer_index": 0,
                    "explanation": "Extended fermentation increases porosity and solubility; dialing back extraction slightly often restores sweetness and balance.",
                },
            ],
        },
    },
    {
        "slug": "l1-roasting",
        "level": 1,
        "track": "beginner",
        "order": 6,
        "duration_min": 6,
        "defect_tags": ["excessive_harsh"],
        "diagram_key": None,
        "suggested_origin_code": "BR",
        "fr": {
            "title": "La torréfaction : chimie, degrés et impact en tasse",
            "objective": "Comprendre les transformations physiques et chimiques lors de la torréfaction et adapter son extraction au degré de cuisson.",
            "summary": "Phase de séchage, réactions de Maillard, premier crack et développement : pourquoi la torréfaction guide vos réglages.",
            "sections": [
                {
                    "heading": "Du grain vert dense au grain torréfié poreux",
                    "body": "Le grain vert est dur, humide (~10–12 %) et peu aromatique. Sous l'effet de la chaleur (180 à 230 °C), trois grandes phases se succèdent : le séchage, le brunissement (réactions de Maillard entre sucres et acides aminés + caramélisation), puis le premier crack (éclatement dû à la vapeur interne) qui ouvre la phase de développement.",
                },
                {
                    "heading": "Clair, medium ou foncé : un curseur de solubilité",
                    "body": "Une torréfaction claire préserve davantage les acides organiques et notes d'origine, mais laisse le grain plus dense et moins soluble (nécessitant souvent eau plus chaude et ratio un peu plus long). Une torréfaction plus développée rend le grain plus fragile, très soluble et riche en notes cacao/caramel/grillé — au risque d'amertume sèche si l'on surextrait.",
                },
                {
                    "heading": "Torréfaction « filtre » vs « espresso »",
                    "body": "La mention sur le paquet indique surtout l'intention du torréfacteur (souvent un temps de développement un peu plus long pour l'espresso afin de faciliter la solubilité sous pression), mais rien n'interdit d'extraire un café « filtre » en espresso moderne (ratio 1:2,5–1:3) !",
                },
            ],
            "example": "Un Brésil medium-dark s'exprime souvent avec rondeur autour de 90–92 °C et ratio 1:1,8–1:2, alors qu'un Kenya clair préférera fréquemment 93–95 °C et 1:2,3–1:2,8.",
            "common_mistakes": [
                "Utiliser une eau bouillante ou un ratio très long sur une torréfaction foncée très soluble.",
                "Juger la torréfaction uniquement à la couleur externe sans observer la couleur interne après mouture.",
            ],
            "exercise": "Notez le niveau de torréfaction de votre café actif dans BaristApp et observez si vos meilleurs scores tendent vers des ratios plus courts (torréfactions foncées) ou plus longs (claires).",
            "takeaways": [
                "Les réactions de Maillard et la caramélisation génèrent des centaines de composés aromatiques.",
                "Plus la torréfaction est foncée, plus le grain est poreux et soluble — et plus il s'extrait facilement.",
                "Adaptez toujours température, mouture et ratio au degré de torréfaction réel.",
            ],
            "sources": [
                "Scott Rao — The Coffee Roaster's Companion",
                "Rob Hoos — Modulating the Flavor Profile of Coffee",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "roast_solubility",
                    "question": "Entre une torréfaction très claire et une torréfaction foncée du même café, laquelle est généralement la plus poreuse et la plus soluble dans l'eau ?",
                    "options": [
                        "La torréfaction très claire",
                        "La torréfaction foncée",
                        "Les deux ont exactement la même porosité",
                    ],
                    "answer_index": 1,
                    "explanation": "Une torréfaction plus poussée dégrade davantage la structure cellulaire et augmente la porosité, ce qui rend l'extraction beaucoup plus rapide.",
                },
                {
                    "type": "true_false",
                    "concept": "roast_filter_espresso",
                    "question": "Vrai ou faux : il est impossible d'extraire un café étiqueté « filtre » sur une machine à espresso.",
                    "options": ["Vrai", "Faux"],
                    "answer_index": 1,
                    "explanation": "Faux ! Beaucoup de home baristas préparent d'excellents espressos modernes avec des cafés torréfiés filtre en allongeant le ratio (ex. 1:2,5 à 1:3) et en soignant la pré-infusion.",
                },
            ],
        },
        "en": {
            "title": "Roasting: Chemistry, Roast Levels & Cup Impact",
            "objective": "Understand the physical and chemical phases of roasting and adapt brewing variables to roast development.",
            "summary": "Drying, Maillard reactions, first crack, and development — why roast level directly steers solubility.",
            "sections": [
                {
                    "heading": "From Dense Green Seed to Porous Roasted Bean",
                    "body": "Green beans are dense (~10–12% moisture) and grassy. Heat drives drying, Maillard browning (amino acids + sugars) and caramelization, culminating in first crack — after which development time shapes final sweetness, body, and roast character.",
                },
                {
                    "heading": "Light, Medium, Dark: A Solubility Spectrum",
                    "body": "Light roasts preserve origin acids and florals but remain denser and harder to extract (often benefiting from hotter water and longer ratios). Darker roasts are more porous and soluble, yielding cocoa/caramel depth easily — and turning harsh if over-extracted.",
                },
                {
                    "heading": "'Filter' vs. 'Espresso' Roasts",
                    "body": "Roast labels reflect the roaster's target solubility, yet nothing stops you from pulling a filter-roast espresso at 1:2.5–1:3 or brewing an espresso roast as a rich V60!",
                },
            ],
            "example": "A medium-dark Brazil often shines around 90–92 °C and 1:1.8–1:2, whereas a light Kenyan lot frequently thrives at 93–95 °C and 1:2.5.",
            "common_mistakes": [
                "Using very hot water and long ratios on highly soluble dark roasts.",
                "Judging roast degree solely by bean surface color instead of ground color.",
            ],
            "exercise": "Check the roast level on your active coffee in BaristApp and compare which ratio gives your highest tasting score.",
            "takeaways": [
                "Maillard browning and caramelization build coffee's aromatic complexity.",
                "Darker roasts are more brittle, porous, and soluble than light roasts.",
                "Always tailor grind, temperature, and brew ratio to roast development.",
            ],
            "sources": [
                "Scott Rao — The Coffee Roaster's Companion",
                "Rob Hoos — Modulating the Flavor Profile of Coffee",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "roast_solubility",
                    "question": "Between a very light roast and a dark roast of the same lot, which is typically more porous and easier to extract?",
                    "options": ["The light roast", "The dark roast", "Both have identical porosity"],
                    "answer_index": 1,
                    "explanation": "Further roasting breaks down cell walls and increases porosity, accelerating extraction.",
                },
                {
                    "type": "true_false",
                    "concept": "roast_filter_espresso",
                    "question": "True or False: A coffee labeled 'filter roast' cannot be pulled as espresso.",
                    "options": ["True", "False"],
                    "answer_index": 1,
                    "explanation": "False — many specialty baristas pull delicious filter-roast espressos using longer ratios (1:2.5–1:3) and attentive puck prep.",
                },
            ],
        },
    },
    {
        "slug": "l1-freshness-storage",
        "level": 1,
        "track": "beginner",
        "order": 7,
        "duration_min": 5,
        "defect_tags": [],
        "diagram_key": None,
        "suggested_origin_code": "GT",
        "fr": {
            "title": "Fraîcheur, dégazage et conservation du café",
            "objective": "Gérer la fenêtre de repos post-torréfaction et protéger ses grains contre l'oxydation sans dogme.",
            "summary": "CO₂, date de torréfaction, sachets à valve, bocaux hermétiques et congélation en doses.",
            "sections": [
                {
                    "heading": "Le dégazage : pourquoi « trop frais » complique l'espresso",
                    "body": "La torréfaction piège beaucoup de CO₂ dans le grain. Juste après cuisson, ce gaz s'échappe rapidement : en espresso, un excès de CO₂ repousse l'eau, crée une crema instable et favorise le channeling. Laisser reposer 5 à 14 jours (parfois 2 à 3 semaines sur des torréfactions très claires) stabilise nettement les tirages.",
                },
                {
                    "heading": "Les quatre ennemis des grains",
                    "body": "Oxygène, lumière, chaleur et humidité dégradent les arômes volatils et oxydent les lipides. Privilégiez toujours le café en grains entiers moulu juste avant l'extraction : une fois moulu, la surface exposée à l'oxygène explose et une grande partie des arômes s'évapore en quelques minutes.",
                },
                {
                    "heading": "Conservation et congélation intelligente",
                    "body": "Le sachet d'origine opaque avec zip et valve unidirectionnelle (chassant l'air) fonctionne déjà très bien à température ambiante, loin du four et du soleil. Évitez le réfrigérateur (condensation et odeurs). Pour garder un lot précieux plusieurs mois, congelez-le en sachet scellé hermétique ou en tubes monodoses sans jamais recongeler un paquet ouvert.",
                },
            ],
            "example": "Dans BaristApp, le badge de fraîcheur J+N sur votre paquet actif vous permet de corréler directement l'âge du café et l'évolution de vos réglages de mouture (souvent 1 à 2 crans plus fin au bout de 3 semaines).",
            "common_mistakes": [
                "Conserver le café au réfrigérateur, ce qui provoque de la condensation sur les grains à chaque ouverture.",
                "Acheter du café prémoulu pour un espresso sans filtre pressurisé.",
            ],
            "exercise": "Renseignez la date de torréfaction de votre paquet actif dans BaristApp et observez comment votre mouture évolue entre J+7 et J+25.",
            "takeaways": [
                "Un repos de 5–14 jours après torréfaction stabilise souvent l'espresso (dégazage du CO₂).",
                "Moulez toujours juste avant l'extraction ; protégez de l'air, de la lumière, de la chaleur et de l'humidité.",
                "Pas de réfrigérateur ; la congélation hermétique fonctionne très bien pour le long terme.",
            ],
            "sources": [
                "Samo Smrke & Chahan Yeretzian — Coffee Degassing Research (ZHAW)",
                "James Hoffmann — Storing Coffee Beans",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "storage_fridge",
                    "question": "Pourquoi déconseille-t-on de ranger un paquet de café ouvert au réfrigérateur ?",
                    "options": [
                        "Le froid détruit la caféine",
                        "Les variations thermiques créent de la condensation humide et les grains absorbent les odeurs",
                        "Les grains grossissent au froid",
                    ],
                    "answer_index": 1,
                    "explanation": "Sortir des grains froids dans une cuisine chaude provoque de la condensation qui accélère le rassissement, en plus des odeurs alimentaires.",
                },
                {
                    "type": "mcq",
                    "concept": "degassing_co2",
                    "question": "Quel gaz libéré juste après la torréfaction explique qu'un espresso torréfié la veille soit souvent instable ?",
                    "options": ["L'azote (N₂)", "Le dioxyde de carbone (CO₂)", "L'oxygène (O₂)"],
                    "answer_index": 1,
                    "explanation": "L'excès de CO₂ crée de la mousse instable dans la galette et perturbe l'écoulement.",
                },
            ],
        },
        "en": {
            "title": "Freshness, Degassing & Coffee Storage",
            "objective": "Manage post-roast resting windows and protect beans from oxidation without guesswork.",
            "summary": "CO₂ degassing, roast dates, one-way valves, airtight storage, and smart single-dose freezing.",
            "sections": [
                {
                    "heading": "Degassing: Why 'Too Fresh' Complicates Espresso",
                    "body": "Roasting traps CO₂ inside the bean. In the first days after roasting, vigorous gas release repels brewing water and destabilizes espresso pucks. Resting 5–14 days (sometimes longer for ultra-light roasts) makes extractions far more repeatable.",
                },
                {
                    "heading": "The Four Enemies of Roasted Coffee",
                    "body": "Oxygen, light, heat, and moisture rapidly oxidize aromatic oils. Grinding right before brewing is one of the highest-impact habits because grinding multiplies surface area exposed to air.",
                },
                {
                    "heading": "Smart Storage and Freezing",
                    "body": "The roaster's opaque, zip-seal one-way valve bag kept in a cool cupboard works very well. Avoid the fridge (condensation and odors). For multi-month storage, seal beans airtight (or in single-dose tubes) in the freezer and avoid repeated thawing.",
                },
            ],
            "example": "BaristApp's D+N freshness badge lets you see how a bag ages — you may notice needing to grind slightly finer after 3 weeks as CO₂ dissipates.",
            "common_mistakes": [
                "Storing open coffee bags in the refrigerator.",
                "Assuming a coffee roasted 24 hours ago is automatically at peak espresso performance.",
            ],
            "exercise": "Log the roast date on your active bag in BaristApp and track whether your grind setting shifts between day 7 and day 25.",
            "takeaways": [
                "Resting 5–14 days post-roast stabilizes espresso flow as excess CO₂ escapes.",
                "Grind fresh and shield beans from air, light, heat, and moisture.",
                "Skip the fridge; airtight freezing works well for long-term storage.",
            ],
            "sources": [
                "Samo Smrke & Chahan Yeretzian — Coffee Degassing Research (ZHAW)",
                "James Hoffmann — Coffee Storage Experiments",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "storage_fridge",
                    "question": "Why is storing an open bag of coffee beans in the refrigerator discouraged?",
                    "options": [
                        "Cold destroys caffeine",
                        "Temperature swings cause moisture condensation and odor absorption",
                        "Beans swell in cold air",
                    ],
                    "answer_index": 1,
                    "explanation": "Repeatedly opening chilled beans in warm air introduces condensation that accelerates staling.",
                },
                {
                    "type": "mcq",
                    "concept": "degassing_co2",
                    "question": "Which gas released after roasting causes day-old espresso shots to foam and channel unpredictably?",
                    "options": ["Nitrogen (N₂)", "Carbon dioxide (CO₂)", "Oxygen (O₂)"],
                    "answer_index": 1,
                    "explanation": "Excess CO₂ creates turbulent resistance inside the espresso puck.",
                },
            ],
        },
    },
    {
        "slug": "l1-aromas-intro",
        "level": 1,
        "track": "beginner",
        "order": 8,
        "duration_min": 6,
        "defect_tags": ["unpleasant_sharp", "excessive_harsh"],
        "diagram_key": None,
        "suggested_origin_code": "ET",
        "fr": {
            "title": "Introduction aux arômes et au vocabulaire sensoriel",
            "objective": "Distinguer goût, arôme et texture en bouche, et utiliser la roue des arômes pour progresser.",
            "summary": "Saveurs primaires, rétro-olfaction, température de dégustation et entraînement concret de votre palais.",
            "sections": [
                {
                    "heading": "Goût (langue) vs Arôme (nez et rétro-olfaction)",
                    "body": "La langue perçoit les saveurs fondamentales : sucré, acide, amer, salé et umami. Mais la richesse du café (bergamote, noisette, framboise, cacao, jasmin) provient à plus de 80 % de l'olfaction — notamment de la rétro-olfaction, lorsque les composés volatils remontent de la bouche vers les récepteurs nasaux.",
                },
                {
                    "heading": "Goûter à plusieurs températures",
                    "body": "Une boisson brûlante anesthésie les papilles. Prenez l'habitude de goûter votre espresso ou filtre juste après préparation, puis 2 minutes plus tard, puis tiède : la douceur, les fruits et les éventuels défauts deviennent nettement plus lisibles lorsque la tasse refroidit.",
                },
                {
                    "heading": "Naviguer du général au précis",
                    "body": "Personne ne naît capable d'identifier « pêche blanche » au premier essai ! Commencez au centre de la roue aromatique BaristApp (fruité, floral, chocolaté, grillé, épicé) avant d'affiner vers une famille (agrumes → mandarine). La comparaison de deux cafés côte à côte accélère énormément l'apprentissage.",
                },
            ],
            "example": "Un café décrit « chocolat au lait et noisette » ne contient aucun arôme ajouté : il partage certains composés aromatiques volatils (pyrazines, furanes) avec ces aliments.",
            "common_mistakes": [
                "Déguster uniquement brûlant et ne jamais goûter la tasse une fois légèrement refroidie.",
                "Se sentir obligé de retrouver tous les descripteurs marketing imprimés sur le paquet.",
            ],
            "exercise": "Lors de votre prochaine extraction dans BaristApp, goûtez à deux températures différentes et sélectionnez au moins 2 descripteurs sur la roue aromatique intégrée.",
            "takeaways": [
                "Goût = saveurs sur la langue ; arômes = composés volatils perçus par rétro-olfaction.",
                "Un café révèle davantage sa douceur et sa complexité en refroidissant légèrement.",
                "Progressez du centre vers l'extérieur de la roue aromatique, idéalement en dégustation comparative.",
            ],
            "sources": [
                "World Coffee Research — Sensory Lexicon",
                "SCA Coffee Taster's Flavor Wheel",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "aroma_temperature",
                    "question": "Pourquoi recommande-t-on de goûter un café à plusieurs températures au fil du refroidissement ?",
                    "options": [
                        "Pour augmenter la teneur en caféine",
                        "Parce que nos papilles perçoivent beaucoup mieux douceur, acidité et arômes quand le café n'est plus brûlant",
                        "Uniquement pour le Cold Brew",
                    ],
                    "answer_index": 1,
                    "explanation": "La chaleur excessive masque les nuances gustatives ; entre 50 et 60 °C, le palais distingue nettement mieux l'équilibre et les arômes.",
                },
                {
                    "type": "true_false",
                    "concept": "aroma_wheel_method",
                    "question": "Vrai ou faux : pour entraîner son palais, il vaut mieux partir des grandes familles (fruité, chocolaté, floral) avant de chercher un descripteur très précis.",
                    "options": ["Vrai", "Faux"],
                    "answer_index": 0,
                    "explanation": "Vrai ! La roue SCA est construite exactement du centre (grandes familles) vers l'extérieur (descripteurs précis).",
                },
            ],
        },
        "en": {
            "title": "Introduction to Aromas & Sensory Vocabulary",
            "objective": "Separate taste, retronasal aroma, and mouthfeel, and use the flavor wheel systematically.",
            "summary": "Basic tastes, retronasal olfaction, tasting temperature, and practical palate calibration.",
            "sections": [
                {
                    "heading": "Taste (Tongue) vs. Aroma (Retronasal Olfaction)",
                    "body": "Your tongue detects basic tastes: sweet, sour, bitter, salty, and umami. Over 80% of what we call flavor (bergamot, hazelnut, raspberry, cocoa) comes from volatile aromas traveling retronasally from mouth to nose.",
                },
                {
                    "heading": "Taste Across Temperatures",
                    "body": "Scalding-hot coffee numbs taste buds. Sample your cup right after brewing, again after 2 minutes, and once warm: sweetness, fruit clarity, and flaws all come into sharper focus as temperature drops.",
                },
                {
                    "heading": "Move From Broad Families to Specific Notes",
                    "body": "Start at the center of BaristApp's Aroma Wheel (fruity, floral, chocolate, nutty, spicy) before narrowing down (citrus → mandarin). Side-by-side tasting builds sensory memory far faster than solo drinking.",
                },
            ],
            "example": "A coffee tasting of hazelnut and cocoa contains zero added flavorings — roasting naturally produces volatile molecules shared with those foods.",
            "common_mistakes": [
                "Drinking coffee only piping hot and missing its sweeter warm phase.",
                "Feeling pressured to taste every marketing descriptor printed on the bag.",
            ],
            "exercise": "On your next BaristApp extraction, taste at two temperatures and log at least 2 descriptors on the built-in Aroma Wheel.",
            "takeaways": [
                "Basic tastes come from the tongue; nuanced flavors come from retronasal aroma.",
                "Letting coffee cool slightly unlocks sweetness and clarity.",
                "Work outward from broad aroma families to specific notes.",
            ],
            "sources": [
                "World Coffee Research — Sensory Lexicon",
                "SCA Coffee Taster's Flavor Wheel",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "aroma_temperature",
                    "question": "Why is tasting coffee as it cools slightly so informative?",
                    "options": [
                        "It increases caffeine",
                        "Human taste buds perceive sweetness, acidity, and nuances much more clearly once coffee is no longer scalding hot",
                        "It only matters for Cold Brew",
                    ],
                    "answer_index": 1,
                    "explanation": "Excess heat dulls taste sensitivity; moderate warmth (50–60 °C) reveals sweetness and defects clearly.",
                },
                {
                    "type": "true_false",
                    "concept": "aroma_wheel_method",
                    "question": "True or False: Moving from broad categories (fruity, nutty, floral) outward to specific descriptors is the most effective way to use a flavor wheel.",
                    "options": ["True", "False"],
                    "answer_index": 0,
                    "explanation": "True — that inside-out hierarchy is exactly how the SCA Flavor Wheel is structured.",
                },
            ],
        },
    },
    # =========================================================================
    # LEVEL 2 — L'ESPRESSO / ESPRESSO (8 lessons)
    # =========================================================================
    {
        "slug": "l2-espresso-machine",
        "level": 2,
        "track": "beginner",
        "order": 9,
        "duration_min": 7,
        "defect_tags": [],
        "diagram_key": None,
        "suggested_origin_code": "BR",
        "fr": {
            "title": "Fonctionnement d'une machine à espresso",
            "objective": "Comprendre l'architecture interne d'une machine à espresso (chauffe, pompe, groupe, paniers) pour mieux maîtriser la sienne.",
            "summary": "Thermoblock vs chaudières, pompe vibrante vs rotative, filtres pressurisés vs non pressurisés et stabilité thermique.",
            "sections": [
                {
                    "heading": "Comment l'eau est chauffée et mise sous pression",
                    "body": "Une machine à espresso chauffe l'eau via un thermoblock/thermocoil (chauffe rapide, ex. De'Longhi La Specialista Arte ou Breville/Sage), une simple chaudière, un échangeur thermique (HX) ou une double chaudière (PID dédié espresso + vapeur). Une pompe vibrante ou rotative pousse ensuite l'eau chaude à travers la résistance créée par la galette de café.",
                },
                {
                    "heading": "La pression vient de la galette, pas uniquement de la pompe",
                    "body": "La pompe génère un débit ; la pression (souvent limitée autour de 8–9 bars par une soupape OPV) n'apparaît que si la mouture offre une résistance suffisante. Sans café ou avec une mouture trop grossière, l'eau coule librement sans monter en pression.",
                },
                {
                    "heading": "Panier pressurisé (double paroi) vs panier simple paroi",
                    "body": "Un panier pressurisé force l'espresso par un minuscule trou unique pour créer une fausse résistance avec du café prémoulu. Dès que vous disposez d'un moulin précis (ex. Kingrinder K2 ou moulin espresso dédié), le panier simple paroi non pressurisé permet de contrôler finement l'extraction par la mouture.",
                },
            ],
            "example": "Sur une machine à thermoblock avec porte-filtre 51 mm (comme une De'Longhi La Specialista Arte), un court rinçage à vide (flush) avant de verrouiller le porte-filtre aide à préchauffer le groupe et stabiliser la température.",
            "common_mistakes": [
                "Oublier de préchauffer le porte-filtre et la tasse, ce qui fait chuter brutalement la température d'extraction.",
                "Utiliser un panier pressurisé avec un moulin fin de précision, ce qui masque le feedback réel de la mouture.",
            ],
            "exercise": "Vérifiez dans l'onglet Matériel de BaristApp que votre machine, son diamètre de porte-filtre et vos paniers sont bien renseignés.",
            "takeaways": [
                "C'est la résistance hydraulique de la galette de café qui permet à la pression de monter.",
                "Le préchauffage du groupe et du porte-filtre est indispensable à la régularité.",
                "Le panier simple paroi (non pressurisé) est la clé du vrai dial-in avec un moulin adapté.",
            ],
            "sources": [
                "James Hoffmann — Understanding Espresso",
                "Scott Rao — Espresso Extraction: Measurement and Mastery",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "espresso_pressure_source",
                    "question": "Dans un panier non pressurisé (simple paroi), qu'est-ce qui crée la résistance permettant à la pression de monter dans le porte-filtre ?",
                    "options": [
                        "Uniquement la température de l'eau",
                        "La finesse et le tassement homogène de la galette de café",
                        "La forme de la tasse",
                    ],
                    "answer_index": 1,
                    "explanation": "La pompe pousse l'eau, mais c'est la résistance hydraulique de la galette finement moulue qui permet la montée en pression.",
                },
                {
                    "type": "true_false",
                    "concept": "pressurized_basket",
                    "question": "Vrai ou faux : avec un moulin espresso précis, un panier simple paroi (non pressurisé) donne un meilleur contrôle gustatif qu'un panier pressurisé.",
                    "options": ["Vrai", "Faux"],
                    "answer_index": 0,
                    "explanation": "Vrai : le panier simple paroi laisse la mouture piloter la résistance et révèle immédiatement les ajustements de dial-in.",
                },
            ],
        },
        "en": {
            "title": "How an Espresso Machine Works",
            "objective": "Understand espresso machine heating systems, pumps, baskets, and thermal stability to get the best from your setup.",
            "summary": "Thermoblocks vs. boilers, pressurized vs. single-wall baskets, and why puck resistance builds pressure.",
            "sections": [
                {
                    "heading": "Heating and Pumping Architecture",
                    "body": "Espresso machines heat water via fast thermoblocks/thermocoils (e.g., De'Longhi La Specialista Arte), single boilers, heat exchangers (HX), or dual boilers. A vibratory or rotary pump drives water through the grouphead.",
                },
                {
                    "heading": "Puck Resistance Builds Pressure",
                    "body": "A pump creates flow; pressure (typically capped near 8–9 bar by an OPV) only builds when finely ground coffee resists that flow. Too-coarse grounds let water rush through at low pressure.",
                },
                {
                    "heading": "Pressurized vs. Single-Wall Baskets",
                    "body": "Double-wall pressurized baskets add artificial resistance for pre-ground coffee. Once you pair your machine with an espresso-capable grinder (e.g., Kingrinder K2), switching to a single-wall non-pressurized basket unlocks genuine dial-in control.",
                },
            ],
            "example": "On a 51 mm thermoblock machine like a De'Longhi La Specialista Arte, pulling a brief blank water flush warms the grouphead and portafilter for more stable shots.",
            "common_mistakes": [
                "Brewing into a cold portafilter, causing a steep temperature drop.",
                "Leaving a pressurized basket installed when using a capable espresso grinder.",
            ],
            "exercise": "Check your Equipment page in BaristApp and verify your machine model, portafilter diameter, and baskets are recorded.",
            "takeaways": [
                "Puck resistance — not just pump rating — determines real brewing pressure.",
                "Preheating portafilter and cup improves shot-to-shot thermal consistency.",
                "Single-wall baskets unlock true grind-based dial-in.",
            ],
            "sources": [
                "James Hoffmann — Understanding Espresso",
                "Scott Rao — Espresso Extraction",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "espresso_pressure_source",
                    "question": "In a single-wall (non-pressurized) basket, what creates the resistance that lets pressure build?",
                    "options": [
                        "Water temperature alone",
                        "The finely ground, evenly prepared coffee puck",
                        "Cup shape",
                    ],
                    "answer_index": 1,
                    "explanation": "The pump supplies flow, while the hydraulic resistance of the coffee puck builds brewing pressure.",
                },
                {
                    "type": "true_false",
                    "concept": "pressurized_basket",
                    "question": "True or False: Paired with a capable grinder, a single-wall basket offers better extraction control than a pressurized basket.",
                    "options": ["True", "False"],
                    "answer_index": 0,
                    "explanation": "True — single-wall baskets let your grind setting directly govern flow and flavor.",
                },
            ],
        },
    },
    {
        "slug": "l2-grinder-grind",
        "level": 2,
        "track": "beginner",
        "order": 10,
        "duration_min": 7,
        "defect_tags": ["unpleasant_sharp", "excessive_harsh"],
        "diagram_key": "grind_extraction",
        "suggested_origin_code": "CO",
        "fr": {
            "title": "Choix du moulin et importance de la mouture",
            "objective": "Comprendre pourquoi le moulin est le maillon n°1 de l'espresso, le rôle des meules et la non-comparabilité des réglages.",
            "summary": "Meules coniques vs plates, pas de réglage, distribution granulométrique et gestion des clics.",
            "sections": [
                {
                    "heading": "Pourquoi le moulin prime souvent sur la machine",
                    "body": "L'espresso exige des particules très fines (~200–400 µm) et suffisamment homogènes pour résister uniformément à la pression. Un moulin à lames hache irrégulièrement (poudre + gros morceaux) et rend le dial-in impossible. Un moulin à meules (manuel comme le Kingrinder K2 ou électrique single-dose) est donc l'investissement le plus déterminant.",
                },
                {
                    "heading": "Meules coniques vs meules plates & pas de réglage",
                    "body": "Les meules coniques produisent souvent une distribution bimodale favorisant texture crémeuse et rondeur ; les meules plates modernes tendent parfois vers plus de clarté aromatique, selon leur géométrie exacte. En espresso, un pas fin (ex. ~18 µm/clic sur un Kingrinder K2 ou un réglage micrométrique stepless) est crucial pour ajuster le débit précisément.",
                },
                {
                    "heading": "Chaque moulin parle sa propre langue",
                    "body": "Le chiffre « 42 clics » sur un Kingrinder K2 ne correspond jamais au « 42 » d'un autre moulin — ni même d'un second K2 calibré sur un point zéro différent ! C'est pourquoi BaristApp enregistre toujours le réglage avec le moulin exact utilisé et ne recopie jamais un chiffre d'un moulin à l'autre.",
                },
            ],
            "example": "Modifier votre mouture de seulement 2 à 3 clics sur un moulin manuel espresso peut faire varier un tirage de 5 à 8 secondes — faites donc de petits ajustements progressifs.",
            "common_mistakes": [
                "Copier un chiffre de mouture trouvé sur Internet pour un autre moulin (ou un autre café/âge de torréfaction).",
                "Oublier la rétention dans un moulin électrique après avoir changé le réglage (pensez à purger 1 à 2 g si nécessaire).",
            ],
            "exercise": "Lancez la mission pratique connectée « Expérience de mouture (3 espressos) » depuis l'onglet Missions de l'Academy pour sentir précisément l'effet d'un changement de mouture sur VOTRE moulin.",
            "takeaways": [
                "Un moulin à meules précis avec un pas fin est plus critique que le prix de la machine.",
                "Les réglages numériques ne sont jamais comparables entre deux moulins différents.",
                "Affiner augmente la résistance et l'extraction — jusqu'au seuil où le channeling inverse l'effet.",
            ],
            "sources": [
                "Jonathan Gagné — Grinder Particle Size Distributions",
                "Barista Hustle — Understanding Grinders",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "grinder_non_comparable",
                    "question": "Peut-on appliquer directement le chiffre de réglage d'un moulin (ex. 42 clics) sur un autre modèle de moulin ?",
                    "options": [
                        "Oui, les échelles sont normalisées par l'industrie",
                        "Non, chaque moulin possède sa propre géométrie de meules, son pas et son point zéro",
                        "Oui, si les deux moulins ont des meules coniques",
                    ],
                    "answer_index": 1,
                    "explanation": "Les graduations ne sont jamais transférables d'un moulin à un autre ; seule la dégustation et le débit sur votre propre moulin font foi.",
                },
                {
                    "type": "error_id",
                    "concept": "grinder_blade_error",
                    "question": "Un ami achète un moulin à lames pour faire de l'espresso non pressurisé et se plaint d'un café à la fois acide et très amer. Quelle est la cause principale ?",
                    "options": [
                        "Le moulin à lames produit simultanément des gros morceaux (sous-extraits/acides) et des fines extrêmes (surextraites/amères)",
                        "Les lames refroidissent trop les grains",
                        "Il faut simplement moudre 2 secondes de moins",
                    ],
                    "answer_index": 0,
                    "explanation": "Un hachage irrégulier crée une extraction hétérogène mêlant sous-extraction et surextraction dans la même tasse.",
                },
            ],
        },
        "en": {
            "title": "Choosing a Grinder & Why Grind Size Matters",
            "objective": "Understand why the grinder is the #1 espresso tool, how burrs differ, and why grind numbers never transfer across grinders.",
            "summary": "Conical vs. flat burrs, step resolution, particle distribution, and grinder-specific calibration.",
            "sections": [
                {
                    "heading": "Why the Grinder Often Matters More Than the Machine",
                    "body": "Espresso requires fine (~200–400 µm), uniform grounds to resist water pressure evenly. Blade grinders chop inconsistently, making real dial-in impossible. A burr grinder (hand grinder like a Kingrinder K2 or dedicated electric single-doser) is the biggest quality upgrade.",
                },
                {
                    "heading": "Conical vs. Flat Burrs & Step Size",
                    "body": "Conical burrs often lean toward creamy texture and blended sweetness; flat burrs can emphasize clarity depending on geometry. Fine adjustment increments (small micron steps per click or stepless dials) are essential for espresso.",
                },
                {
                    "heading": "Every Grinder Speaks Its Own Language",
                    "body": "'42 clicks' on a Kingrinder K2 has no numeric equivalence on another grinder — or even on another unit with a different zero point. BaristApp strictly pairs grind settings with the exact grinder used.",
                },
            ],
            "example": "Shifting just 2–3 clicks on an espresso hand grinder can move shot time by 5–8 seconds, so test small increments.",
            "common_mistakes": [
                "Copying grind numbers from online forums for a different grinder or bean age.",
                "Forgetting grinder retention when changing settings on hopper grinders.",
            ],
            "exercise": "Launch the connected hands-on mission 'Grind Size Experiment (3 espressos)' in the Academy Missions tab to map how YOUR grinder responds.",
            "takeaways": [
                "A burr grinder with fine adjustment steps is foundational for espresso.",
                "Numeric grind settings are never comparable between different grinders.",
                "Grinding finer increases resistance up to the point where channeling degrades extraction.",
            ],
            "sources": [
                "Jonathan Gagné — Grinder Particle Distributions",
                "Barista Hustle — Understanding Grinders",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "grinder_non_comparable",
                    "question": "Can a numeric grind setting from one grinder be copied directly onto another model?",
                    "options": [
                        "Yes, scales are standardized",
                        "No, every grinder has unique burr geometry, step size, and zero point",
                        "Only between conical grinders",
                    ],
                    "answer_index": 1,
                    "explanation": "Grind numbers are specific to an individual grinder and calibration.",
                },
                {
                    "type": "error_id",
                    "concept": "grinder_blade_error",
                    "question": "A friend uses a blade grinder for non-pressurized espresso and tastes both harsh sourness and bitter dryness. What is the root cause?",
                    "options": [
                        "Blade grinders produce boulders (under-extracted/sour) alongside excessive dust (over-extracted/bitter)",
                        "Blades cool the beans too much",
                        "They just need to pulse 2 seconds less",
                    ],
                    "answer_index": 0,
                    "explanation": "Uneven particle sizes cause simultaneous under- and over-extraction in the same cup.",
                },
            ],
        },
    },
    {
        "slug": "ratio-and-scale",
        "level": 2,
        "track": "beginner",
        "order": 11,
        "duration_min": 7,
        "defect_tags": ["watery", "unpleasant_sharp"],
        "diagram_key": None,
        "suggested_origin_code": "CO",
        "fr": {
            "title": "Dose, ratio et temps d'extraction",
            "objective": "Maîtriser la pesée en grammes, calculer un ratio d'extraction et comprendre pourquoi 1:2 et 25–30 s sont des repères, jamais des lois.",
            "summary": "Pourquoi peser dose et boisson transforme votre régularité, et comment piloter le ratio selon chaque café.",
            "sections": [
                {
                    "heading": "Poids en grammes vs volume en millilitres",
                    "body": "La crema d'un espresso frais contient beaucoup de gaz : 40 ml peuvent peser 26 g sur un grain très frais et 38 g deux semaines plus tard. Peser la dose sèche et le poids liquide en tasse à 0,1 g près élimine cette dérive.",
                },
                {
                    "heading": "Dose adaptée au panier et ratio créatif",
                    "body": "La dose dépend d'abord de la capacité de votre panier (ex. 14–16 g sur certains paniers 51 mm, 18–20 g sur des paniers 58 mm) pour laisser un léger espace libre sous la douchette. Le ratio (poids en tasse ÷ dose) gouverne force et extraction : 1:2 est un excellent point de départ, mais des torréfactions claires brillent souvent entre 1:2,3 et 1:3, tandis que des torréfactions foncées s'épanouissent parfois à 1:1,5–1:1,8.",
                },
                {
                    "heading": "Le temps d'extraction : repère de suivi, pas verdict",
                    "body": "Un espresso savoureux peut couler en 18 s (turbo shot) comme en 38 s (pré-infusion longue). Choisissez une convention de chronomètre constante dans BaristApp (démarrage pompe ou première goutte) pour comparer vos propres essais, mais jugez toujours au goût !",
                },
            ],
            "example": "Avec 18 g de dose : 36 g en tasse = ratio 1:2,0 ; 45 g en tasse = ratio 1:2,5 (souvent plus doux et fruité sur un café clair).",
            "common_mistakes": [
                "Traiter 1:2 en 25–30 secondes comme une règle absolue valable pour tous les cafés.",
                "Changer simultanément la dose, la mouture et le poids en tasse lors d'un réglage.",
            ],
            "exercise": "Utilisez la mission « Comparaison de ratio (1:1,8 vs 1:2,5) » : gardez dose et mouture identiques et arrêtez simplement la balance à deux poids différents pour goûter l'effet pur du ratio.",
            "takeaways": [
                "Pesez dose et poids liquide en tasse en grammes (balance au 0,1 g).",
                "Ratio = poids en tasse ÷ dose ; 1:2 est un point de départ, pas une règle universelle.",
                "Le chronomètre mesure la répétabilité (avec une convention fixe), jamais la qualité absolue.",
            ],
            "sources": [
                "Scott Rao — Espresso Extraction",
                "Barista Hustle — Espresso Recipes",
                "Cameron et al. (2020) — Systematically Improving Espresso",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "ratio_not_dogma",
                    "question": "Est-ce que le ratio 1:2 (en 25–30 s) est une règle absolue pour tout espresso ?",
                    "options": [
                        "Oui, tout espresso hors 1:2 est raté",
                        "Non, c'est un point de départ ; le meilleur ratio dépend du café, de la torréfaction et de vos goûts",
                        "Uniquement pour les cafés filtres",
                    ],
                    "answer_index": 1,
                    "explanation": "Le ratio et la durée idéaux varient fortement selon la solubilité du grain (clair vs foncé), le moulin et le profil gustatif recherché.",
                }
            ],
        },
        "en": {
            "title": "Dose, Brew Ratio & Extraction Time",
            "objective": "Weigh dose and yield accurately, calculate brew ratios, and understand why 1:2 in 25–30 s is a starting point, never an absolute rule.",
            "summary": "Why weighing beats volume and how dose, ratio, and shot time interact to steer espresso flavor.",
            "sections": [
                {
                    "heading": "Weight Beats Volume",
                    "body": "Fresh crema contains varying gas, so volumetric shot glasses swing wildly in actual mass. Weighing dry dose and liquid yield to 0.1 g gives immediate consistency.",
                },
                {
                    "heading": "Basket-Appropriate Dose & Ratio as a Lever",
                    "body": "Match dose to basket capacity (e.g., 14–16 g in many 51 mm baskets, 18–20 g in 58 mm baskets). Brew ratio (yield ÷ dose) steers strength and extraction: 1:2 is a helpful starting point, while light roasts often thrive at 1:2.3–1:3 and dark roasts at 1:1.5–1:1.8.",
                },
                {
                    "heading": "Time as a Telemetry Reference, Not a Judge",
                    "body": "Great espresso can pull in 18 s (turbo shots) or 38 s (long pre-infusion). Keep a consistent timer convention in BaristApp (pump start or first drop) so your logs stay comparable, and let taste decide.",
                },
            ],
            "example": "From 18 g dose: 36 g yield = 1:2.0; 45 g yield = 1:2.5 (often brighter, sweeter, and slightly lighter in body).",
            "common_mistakes": [
                "Treating 1:2 in 25–30 seconds as a rigid universal law.",
                "Changing dose, grind, and yield all at once.",
            ],
            "exercise": "Run the 'Ratio Comparison (1:1.8 vs 1:2.5)' mission: keep dose and grind fixed, stop at two target yields, and taste the pure effect of ratio.",
            "takeaways": [
                "Weigh dry dose and liquid output in grams to 0.1 g.",
                "Ratio = yield ÷ dose; 1:2 is a flexible starting benchmark.",
                "Shot duration tracks repeatability under one timer convention — never overrides taste.",
            ],
            "sources": [
                "Scott Rao — Espresso Extraction",
                "Barista Hustle — Espresso Recipes",
                "Cameron et al. (2020) — Matter",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "ratio_not_dogma",
                    "question": "Is a 1:2 brew ratio in 25–30 s a strict universal rule for all espresso?",
                    "options": [
                        "Yes, every espresso outside 1:2 is wrong",
                        "No, it is a starting point; ideal ratio and time depend on roast, bean, grinder, and taste",
                        "Only for filter coffee",
                    ],
                    "answer_index": 1,
                    "explanation": "Different roast levels, coffees, and burrs extract at different speeds; always let taste guide your target.",
                }
            ],
        },
    },
    {
        "slug": "l2-temp-pressure",
        "level": 2,
        "track": "intermediate",
        "order": 12,
        "duration_min": 6,
        "defect_tags": ["unpleasant_sharp", "excessive_harsh"],
        "diagram_key": None,
        "suggested_origin_code": "GT",
        "fr": {
            "title": "Température et pression en espresso",
            "objective": "Utiliser la température et la pression (y compris la pré-infusion) comme leviers de réglage fin.",
            "summary": "Influence thermique sur l'extraction, pression 6 à 9 bars et rôle de la pré-infusion.",
            "sections": [
                {
                    "heading": "La température : un accélérateur sélectif",
                    "body": "Une eau plus chaude (ex. 93–95 °C ou réglage « Haut » sur machine à paliers) augmente l'énergie thermique et aide à extraire des torréfactions claires et denses. Une eau plus douce (88–91 °C ou réglage « Bas ») calme l'amertume et les notes grillées sur les torréfactions plus foncées.",
                },
                {
                    "heading": "La pression : 9 bars est historique, 6–9 bars est efficace",
                    "body": "Les 9 bars viennent des machines à levier des années 1950. Les recherches récentes montrent que des pressions légèrement plus basses (6 à 8 bars) compressent moins la galette, réduisent le risque de channeling et donnent souvent des extractions plus homogènes et sucrées ! Ne renseignez une valeur en bar dans BaristApp que si votre machine possède un vrai manomètre.",
                },
                {
                    "heading": "La pré-infusion",
                    "body": "Humidifier doucement la galette à basse pression pendant quelques secondes permet au café moulu de gonfler et de combler les micro-fissures avant la pleine pression, améliorant la régularité.",
                },
            ],
            "example": "Sur une machine proposant 3 niveaux de température (ex. Bas / Moyen / Haut), gardez « Moyen » par défaut, passez sur « Haut » pour un Éthiopie clair trop vif, ou « Bas » pour un espresso foncé trop amer.",
            "common_mistakes": [
                "Modifier la température avant d'avoir stabilisé la mouture et le ratio.",
                "Croire que « 15 bars » inscrits sur le carton d'une machine grand public signifie que l'espresso doit s'extraire à 15 bars (c'est le maximum théorique de la pompe, pas la pression cible !).",
            ],
            "exercise": "Si votre machine dispose d'un réglage de température, comparez deux tirages identiques à deux niveaux de température et consignez votre ressenti dans BaristApp.",
            "takeaways": [
                "Eau plus chaude = extraction facilitée (torréfactions claires) ; eau plus basse = douceur accrue (torréfactions foncées).",
                "6 à 9 bars fonctionnent très bien ; trop de pression compacte la galette et favorise le channeling.",
                "La pré-infusion stabilise l'imprégnation homogène du lit de café.",
            ],
            "sources": [
                "Cameron et al. (2020) — Matter",
                "James Hoffmann — Espresso Temperature & Pressure",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "temp_roast",
                    "question": "Sur un café torréfié foncé qui paraît trop amer malgré un ratio court, quel ajustement de température est le plus cohérent ?",
                    "options": [
                        "Monter la température au maximum",
                        "Baisser la température d'extraction (ex. vers 89–90 °C ou niveau Bas)",
                        "La température n'a aucun effet sur le goût",
                    ],
                    "answer_index": 1,
                    "explanation": "Baisser la température limite l'extraction des composés amers les plus lourds sur les grains très poreux et foncés.",
                },
                {
                    "type": "true_false",
                    "concept": "pressure_15bar",
                    "question": "Vrai ou faux : plus la pression est élevée (ex. 15 bars), meilleur est automatiquement l'espresso.",
                    "options": ["Vrai", "Faux"],
                    "answer_index": 1,
                    "explanation": "Faux ! Au-delà de 9 bars, la galette se comprime excessivement, favorisant le channeling et l'astringence.",
                },
            ],
        },
        "en": {
            "title": "Temperature & Pressure in Espresso",
            "objective": "Use brew temperature, pressure (6–9 bar), and pre-infusion as fine-tuning levers.",
            "summary": "Thermal effects across roast levels, why 6–9 bar outperforms 15 bar, and how pre-infusion helps puck stability.",
            "sections": [
                {
                    "heading": "Temperature as a Precision Dial",
                    "body": "Hotter water (93–95 °C / High setting) helps extract dense light roasts; cooler water (88–91 °C / Low setting) tames harshness and roast bitterness on darker coffees.",
                },
                {
                    "heading": "Pressure: 6–9 Bar Beats Excess Pressure",
                    "body": "While 9 bar is traditional, research shows 6–8 bar often compresses the puck less, lowers channeling risk, and yields sweeter, more repeatable shots. Log pressure in BaristApp only when actually measured by a gauge.",
                },
                {
                    "heading": "Pre-Infusion",
                    "body": "Gently wetting the puck at low pressure lets grounds swell and seal micro-fissures before full pressure ramps up.",
                },
            ],
            "example": "On machines with 3 temperature presets (Low / Medium / High), start on Medium, try High for bright light roasts, and Low for dark espresso blends.",
            "common_mistakes": [
                "Chasing temperature tweaks before grind and ratio are dialed in.",
                "Assuming a '15-bar pump' label means espresso should extract at 15 bar.",
            ],
            "exercise": "If your machine has selectable temperature levels, compare two shots at different settings with identical grind and ratio.",
            "takeaways": [
                "Higher temperature aids light-roast extraction; lower temperature softens dark-roast bitterness.",
                "6–9 bar extracts more evenly than excessive pressure.",
                "Pre-infusion improves puck saturation uniformity.",
            ],
            "sources": [
                "Cameron et al. (2020) — Matter",
                "James Hoffmann — Espresso Temperature & Pressure",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "temp_roast",
                    "question": "A dark-roasted espresso still tastes overly bitter at a short ratio. Which temperature adjustment makes sense?",
                    "options": [
                        "Increase temperature to maximum",
                        "Lower brew temperature (e.g., ~89–90 °C or Low preset)",
                        "Temperature has no taste impact",
                    ],
                    "answer_index": 1,
                    "explanation": "Cooler water reduces extraction of harsh, bitter compounds in porous dark roasts.",
                },
                {
                    "type": "true_false",
                    "concept": "pressure_15bar",
                    "question": "True or False: Higher pressure (such as 15 bar) automatically makes better espresso.",
                    "options": ["True", "False"],
                    "answer_index": 1,
                    "explanation": "False — excessive pressure compacts the puck unevenly and promotes channeling.",
                },
            ],
        },
    },
    {
        "slug": "l2-puck-prep",
        "level": 2,
        "track": "beginner",
        "order": 13,
        "duration_min": 6,
        "defect_tags": ["puck_prep"],
        "diagram_key": None,
        "suggested_origin_code": "BR",
        "fr": {
            "title": "Préparation de la galette : distribution et tassage",
            "objective": "Construire une galette parfaitement homogène et plane afin d'éliminer les variations aléatoires entre deux tirages.",
            "summary": "WDT, égalisation, niveau de tassage et gestes simples pour une répétabilité irréprochable.",
            "sections": [
                {
                    "heading": "Pourquoi la distribution passe avant tout",
                    "body": "L'eau sous pression suit toujours le chemin de moindre résistance. Si votre mouture contient des grumeaux ou est plus dense d'un côté du panier que de l'autre, l'eau traversera les zones peu denses en délaissant le reste.",
                },
                {
                    "heading": "WDT (Weiss Distribution Technique)",
                    "body": "Remuer la mouture dans le panier avec de fines aiguilles (0,25 à 0,4 mm) du fond vers la surface brise les grumeaux et homogénéise la densité sur toute la hauteur du lit — c'est l'un des gestes les plus efficaces et économiques en home barista.",
                },
                {
                    "heading": "Tasser droit plutôt que « fort »",
                    "body": "Une fois le lit aplani (un léger tapotement vertical suffit), tassez parfaitement à l'horizontale jusqu'à sentir que le café ne se compresse plus. Appuyer avec 30 kg n'apporte rien de plus que 12–15 kg fermes : l'horizontalité et la régularité comptent bien davantage que la force brute ! Évitez aussi de cogner le porte-filtre contre le plan de travail après tassage (risque de décoller la galette des parois).",
                },
            ],
            "example": "Un anneau de dosage (dosing funnel) + un outil WDT à fines aiguilles permettent de préparer un panier 51 mm ou 58 mm proprement en 10 secondes sans renverser de café.",
            "common_mistakes": [
                "Tasser de travers (une moitié de galette plus mince que l'autre).",
                "Tapoter le côté du porte-filtre avec le tamper après avoir tassé, créant une fissure périphérique.",
            ],
            "exercise": "Sur vos 3 prochaines extractions, évaluez honnêtement la qualité de préparation de la galette dans BaristApp (médiocre → excellente) et observez l'impact sur la régularité du temps d'écoulement.",
            "takeaways": [
                "Cassez les grumeaux sur toute la profondeur (WDT fines aiguilles).",
                "Tassez bien droit jusqu'à compression complète — la régularité bat la force.",
                "Ne jamais choquer le porte-filtre après le tassage.",
            ],
            "sources": [
                "Lance Hedrick — Puck Prep Fundamentals",
                "Barista Hustle — Tamping & Distribution",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "tamp_level",
                    "question": "Lors du tassage de l'espresso, quel facteur est le plus critique pour éviter les écoulements déséquilibrés ?",
                    "options": [
                        "Exercer une force maximale de 35 kg",
                        "Tasser bien droit (à niveau) jusqu'à compression homogène de la galette",
                        "Tapoter vigoureusement le porte-filtre après tassage",
                    ],
                    "answer_index": 1,
                    "explanation": "Une galette inclinée offre moins de résistance du côté mince, provoquant un passage préférentiel de l'eau.",
                },
                {
                    "type": "error_id",
                    "concept": "puck_knock_error",
                    "question": "Après avoir tassé, un barista tape le porte-filtre sur le bord avec son tamper pour faire tomber quelques grains collés aux parois. Quel est le risque ?",
                    "options": [
                        "Aucun risque",
                        "Créer une micro-fissure entre la galette et la paroi du panier (channeling périphérique)",
                        "Augmenter la température de l'eau",
                    ],
                    "answer_index": 1,
                    "explanation": "Un choc après tassage peut décoller le bord de la galette et ouvrir un canal direct le long de la paroi.",
                },
            ],
        },
        "en": {
            "title": "Puck Preparation: Distribution & Tamping",
            "objective": "Build a uniform, level coffee bed to remove random shot-to-shot variability.",
            "summary": "WDT needle distribution, level tamping, and simple habits that deliver repeatable espresso.",
            "sections": [
                {
                    "heading": "Distribution Comes First",
                    "body": "Pressurized water always follows the path of least resistance. Clumps or uneven coffee density across the basket guarantee uneven extraction.",
                },
                {
                    "heading": "WDT (Weiss Distribution Technique)",
                    "body": "Stirring grounds from bottom to top with thin needles (0.25–0.4 mm) breaks clumps and evens out density throughout the entire puck depth.",
                },
                {
                    "heading": "Level Beats Heavy Tamping",
                    "body": "Once settled, tamp completely level until the bed stops compressing. Pressing harder adds no benefit once fully compressed — levelness and repeatability matter far more. Never knock the portafilter after tamping, as shock can fracture the puck edge.",
                },
            ],
            "example": "A magnetic dosing funnel plus a fine-needle WDT tool takes under 10 seconds and dramatically tightens shot time repeatability on 51 mm and 58 mm baskets alike.",
            "common_mistakes": [
                "Tamping at an angle, leaving one side thinner.",
                "Tapping the side of the portafilter with the tamper after tamping.",
            ],
            "exercise": "Rate your puck prep quality honestly across your next 3 BaristApp extractions and watch how shot time variance shrinks.",
            "takeaways": [
                "Use fine-needle WDT from bottom to top to break clumps.",
                "Tamp completely level until firm — consistency beats brute force.",
                "Avoid jarring the portafilter after tamping.",
            ],
            "sources": [
                "Lance Hedrick — Puck Prep Fundamentals",
                "Barista Hustle — Tamping & Distribution",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "tamp_level",
                    "question": "Which aspect of tamping matters most for even espresso extraction?",
                    "options": [
                        "Applying maximum brute force (35 kg)",
                        "Tamping completely level until the puck is fully compressed",
                        "Tapping the portafilter wall after tamping",
                    ],
                    "answer_index": 1,
                    "explanation": "A tilted puck creates a thin, low-resistance side where water rushes through unevenly.",
                },
                {
                    "type": "error_id",
                    "concept": "puck_knock_error",
                    "question": "A barista taps the portafilter side with the tamper after tamping to knock loose grounds down. What problem can this trigger?",
                    "options": [
                        "None",
                        "Unseating the puck from the basket wall, causing side channeling",
                        "Raising water temperature",
                    ],
                    "answer_index": 1,
                    "explanation": "Knocking after tamping can create a gap around the perimeter where water bypasses the coffee bed.",
                },
            ],
        },
    },
    {
        "slug": "l2-channeling",
        "level": 2,
        "track": "intermediate",
        "order": 14,
        "duration_min": 6,
        "defect_tags": ["puck_prep", "astringent_dry"],
        "diagram_key": None,
        "suggested_origin_code": "ET",
        "fr": {
            "title": "Comprendre et corriger le channeling",
            "objective": "Reconnaître les signes visuels et gustatifs du channeling et appliquer un diagnostic méthodique.",
            "summary": "Passages préférentiels de l'eau, paradoxe « acide + astringent » et solutions concrètes.",
            "sections": [
                {
                    "heading": "Qu'est-ce que le channeling ?",
                    "body": "Le channeling survient lorsque l'eau sous pression perce un ou plusieurs conduits préférentiels à travers la galette. La zone traversée par un torrent d'eau est massivement surextraite (libérant amertume et astringence sèche), tandis que le reste de la galette reste sous-extrait (acidité piquante et manque de douceur).",
                },
                {
                    "heading": "Comment le repérer (même sans porte-filtre sans fond)",
                    "body": "Avec un porte-filtre sans fond (bottomless), le channeling se traduit par des jets latéraux (spritzing), un écoulement décentré ou un blanchiment très précoce. Sans porte-filtre nu, les indices sont : un débit qui s'emballe soudainement en cours de tirage, des temps incohérents à réglages identiques, et surtout une sensation simultanée d'acidité vive et de bouche sèche/râpeuse.",
                },
                {
                    "heading": "Le piège du « toujours plus fin »",
                    "body": "Si une tasse paraît acide à cause du channeling, moudre encore plus fin aggrave souvent la fracture de la galette ! Parfois, ouvrir légèrement la mouture (de 1 à 2 crans) et soigner la distribution WDT augmente paradoxalement la douceur et la qualité d'extraction.",
                },
            ],
            "example": "Un tirage qui met 15 s avant la première goutte puis accélère brutalement et laisse une finale sèche et aigre indique souvent une mouture légèrement trop fine qui a fini par céder.",
            "common_mistakes": [
                "Moudre systématiquement plus fin dès qu'on perçoit de l'acidité, même en présence d'astringence sèche.",
                "Croire que l'aspect de la galette humide dans le bac à marc suffit toujours à diagnostiquer un channeling (la dépression de la vanne 3 voies marque souvent la surface).",
            ],
            "exercise": "Lors de votre prochain espresso présentant une sécheresse en bouche, essayez d'améliorer la distribution WDT et d'ouvrir la mouture d'un petit cran plutôt que de la resserrer.",
            "takeaways": [
                "Le channeling mélange sous-extraction (acide) et surextraction locale (astringent/amer) dans la même tasse.",
                "Une mouture trop fine peut provoquer du channeling et faire baisser la douceur.",
                "WDT, tassage droit, dose adaptée et pression raisonnable sont vos meilleurs alliés.",
            ],
            "sources": [
                "Cameron et al. (2020) — Matter",
                "Barista Hustle — Channeling",
            ],
            "quiz": [
                {
                    "type": "extraction_analysis",
                    "concept": "channeling_signature",
                    "question": "Un espresso coule de manière irrégulière (très lent puis brusque accélération) et laisse à la fois une acidité piquante et une sécheresse râpeuse en fin de bouche. Quel phénomène est le plus probable ?",
                    "options": [
                        "Un channeling dans la galette",
                        "Une eau trop froide uniquement",
                        "Un grain décaféiné",
                    ],
                    "answer_index": 0,
                    "explanation": "Le mélange d'acidité agressive et d'astringence sèche associé à un débit instable est la signature classique du channeling.",
                },
                {
                    "type": "true_false",
                    "concept": "channeling_finer_trap",
                    "question": "Vrai ou faux : moudre encore plus fin corrige toujours le channeling.",
                    "options": ["Vrai", "Faux"],
                    "answer_index": 1,
                    "explanation": "Faux ! Une mouture trop fine accroît la résistance au point de fracturer la galette ; ouvrir légèrement la mouture et soigner le WDT résout souvent le problème.",
                },
            ],
        },
        "en": {
            "title": "Understanding & Fixing Channeling",
            "objective": "Recognize visual and sensory signs of channeling and apply a calm, systematic fix.",
            "summary": "Preferential water paths, the simultaneous sour + astringent paradox, and why coarser can extract better.",
            "sections": [
                {
                    "heading": "What Is Channeling?",
                    "body": "Channeling happens when water carves high-flow shortcuts through the coffee puck. Grounds along the channel are severely over-extracted (bitter, dry astringency) while untouched areas stay under-extracted (sharp sourness).",
                },
                {
                    "heading": "Spotting Channeling (With or Without a Bottomless Portafilter)",
                    "body": "On a bottomless portafilter you may see spraying jets or off-center blonding. Even with a spouted portafilter, watch for erratic shot times at identical settings, sudden flow surges, and a cup that tastes simultaneously sour and dry/chalky.",
                },
                {
                    "heading": "The 'Always Grind Finer' Trap",
                    "body": "When channeling makes a shot taste sour, grinding finer often worsens puck fracturing! Opening the grind slightly while tightening WDT distribution can paradoxically raise sweetness and extraction uniformity.",
                },
            ],
            "example": "A shot taking 15 s to show its first drop before suddenly gushing and finishing dry/sour often signals a slightly too-fine grind that fractured under pressure.",
            "common_mistakes": [
                "Always grinding finer at the first sign of sourness even when dry astringency is present.",
                "Relying solely on spent puck appearance after 3-way solenoid release.",
            ],
            "exercise": "Next time a shot tastes dry and sharp at once, tighten your WDT routine and test going one small step coarser instead of finer.",
            "takeaways": [
                "Channeling mixes sour under-extraction and astringent over-extraction in one cup.",
                "Overly fine grinds can trigger channeling and reduce sweetness.",
                "Fine-needle WDT, level tamping, and proper basket fill prevent most channels.",
            ],
            "sources": [
                "Cameron et al. (2020) — Matter",
                "Barista Hustle — Channeling",
            ],
            "quiz": [
                {
                    "type": "extraction_analysis",
                    "concept": "channeling_signature",
                    "question": "An espresso starts sluggishly, suddenly surges, and tastes sharply sour with a dry, papery finish. What is the likeliest culprit?",
                    "options": ["Puck channeling", "Cool water only", "Decaf beans"],
                    "answer_index": 0,
                    "explanation": "Simultaneous sharp sourness and dry astringency paired with unstable flow strongly points to channeling.",
                },
                {
                    "type": "true_false",
                    "concept": "channeling_finer_trap",
                    "question": "True or False: Grinding even finer always fixes channeling.",
                    "options": ["True", "False"],
                    "answer_index": 1,
                    "explanation": "False — grinding past the puck's hydraulic limit creates fractures; slightly coarser plus thorough WDT often improves extraction.",
                },
            ],
        },
    },
    {
        "slug": "l2-under-over",
        "level": 2,
        "track": "intermediate",
        "order": 15,
        "duration_min": 6,
        "defect_tags": ["unpleasant_sharp", "excessive_harsh", "watery"],
        "diagram_key": "extraction_balance",
        "suggested_origin_code": "KE",
        "fr": {
            "title": "Sous-extraction, surextraction et équilibre gustatif",
            "objective": "Identifier au palais la sous-extraction et la surextraction, et savoir dans quel sens ajuster une seule variable.",
            "summary": "Ordre de dissolution des composés, acidité agréable vs piquante, amertume cacao vs astringence.",
            "sections": [
                {
                    "heading": "Ce qui s'extrait en premier… et en dernier",
                    "body": "Dans l'eau chaude, les acides organiques et certains arômes fruités se dissolvent très vite, suivis des sucres et composés équilibrants, puis en dernier des composés plus lourds, amers et astringents. L'équilibre se situe là où acidité, douceur et structure s'harmonisent.",
                },
                {
                    "heading": "Reconnaître la sous-extraction",
                    "body": "Une tasse sous-extraite manque de douceur, paraît courte en bouche, parfois salée ou marquée par une acidité piquante et creuse. Pistes d'ajustement (une seule à la fois) : allonger le ratio (ex. 1:2 → 1:2,4), affiner légèrement la mouture (si aucun channeling) ou augmenter légèrement la température.",
                },
                {
                    "heading": "Reconnaître la surextraction",
                    "body": "Une tasse surextraite perd sa fraîcheur aromatique, devient lourde, sèche (astringence qui tapisse la langue) et présente une amertume persistante désagréable. Pistes (une variable à la fois) : raccourcir le ratio (ex. 1:2,2 → 1:1,8), ouvrir légèrement la mouture ou baisser la température.",
                },
            ],
            "example": "Goûter un « salami shot » (séparer un espresso en 3 tasses : 0–10 s, 10–20 s, 20–30 s) est la meilleure expérience sensorielle pour mémoriser instantanément l'évolution acide → sucré → amer.",
            "common_mistakes": [
                "Confondre l'acidité fruitée naturelle d'un Kenya ou d'un Éthiopie avec une sous-extraction.",
                "Confondre une tasse simplement trop concentrée (forte) avec une surextraction.",
            ],
            "exercise": "Lors d'une dégustation, notez séparément la qualité d'acidité et la qualité d'amertume dans BaristApp, puis vérifiez la recommandation déterministe générée.",
            "takeaways": [
                "Sous-extrait = acide piquant, court, peu sucré → extraire davantage (ratio plus long ou mouture plus fine).",
                "Surextrait = amer sec, astringent, terne → extraire moins (ratio plus court ou mouture plus grossière).",
                "Distinguez toujours force/concentration (liée au ratio) et niveau d'extraction.",
            ],
            "sources": [
                "Barista Hustle — The Espresso Compass",
                "Matt Perger — Extracting Coffee",
            ],
            "quiz": [
                {
                    "type": "extraction_analysis",
                    "concept": "under_extraction_fix",
                    "question": "Votre espresso (18 g → 30 g en 20 s) est très vif, piquant, salé et court en bouche, sans astringence. Que tester en priorité ?",
                    "options": [
                        "Allonger le ratio vers 36–40 g ou affiner légèrement la mouture (une seule variable à la fois)",
                        "Raccourcir le ratio à 24 g",
                        "Ouvrir la mouture de 5 crans",
                    ],
                    "answer_index": 0,
                    "explanation": "Un ratio court (1:1,67) et une acidité piquante sans sécheresse indiquent une sous-extraction ; augmenter l'extraction (ratio plus long ou mouture plus fine) apportera douceur et équilibre.",
                },
                {
                    "type": "extraction_analysis",
                    "concept": "over_extraction_fix",
                    "question": "Un espresso torréfié medium-dark (18 g → 45 g en 38 s) est terne, très amer et laisse la bouche sèche. Quelle action tester d'abord ?",
                    "options": [
                        "Raccourcir le ratio (ex. vers 34–36 g) ou ouvrir légèrement la mouture",
                        "Monter la température au maximum",
                        "Affiner encore la mouture",
                    ],
                    "answer_index": 0,
                    "explanation": "Un ratio long sur une torréfaction développée tire des composés secs et amers en fin de tirage ; réduire le ratio ou ouvrir légèrement la mouture redonne de la rondeur.",
                },
            ],
        },
        "en": {
            "title": "Under-Extraction, Over-Extraction & Taste Balance",
            "objective": "Identify under- and over-extraction by taste and choose a clean single-variable adjustment.",
            "summary": "Dissolution order, pleasant acidity vs. sourness, cocoa bitterness vs. dry astringency.",
            "sections": [
                {
                    "heading": "What Dissolves First — and Last",
                    "body": "Bright organic acids and volatile fruit notes extract quickly, followed by sweet balancing compounds, and finally heavier bitter/astringent molecules. Sweet spot balance harmonizes all three.",
                },
                {
                    "heading": "Spotting Under-Extraction",
                    "body": "Under-extracted cups taste sharply sour, salty, hollow, and short-finished. Single-variable fixes: pull a longer ratio (e.g., 1:2 → 1:2.4), grind slightly finer (if no channeling), or raise brew temperature slightly.",
                },
                {
                    "heading": "Spotting Over-Extraction",
                    "body": "Over-extracted cups taste muted, heavily bitter, and dry/astringent on the tongue. Single-variable fixes: shorten ratio (e.g., 1:2.2 → 1:1.8), grind slightly coarser, or lower temperature.",
                },
            ],
            "example": "Pulling a 'salami shot' (splitting one extraction across 3 cups: first, middle, and final thirds) teaches the sour → sweet → bitter progression in a single tasting.",
            "common_mistakes": [
                "Mistaking lively fruit acidity in a Kenyan or Ethiopian lot for under-extraction.",
                "Confusing high brew strength (concentration) with over-extraction.",
            ],
            "exercise": "Log acidity quality and bitterness quality on your next BaristApp extraction and compare your own diagnosis with BaristApp's deterministic recommendation.",
            "takeaways": [
                "Under-extracted = sharp, sour, short → extract more (longer yield or finer grind).",
                "Over-extracted = bitter, dry, dull → extract less (shorter yield or coarser grind).",
                "Separate strength (concentration) from extraction quality.",
            ],
            "sources": [
                "Barista Hustle — The Espresso Compass",
                "Matt Perger — Coffee Extraction",
            ],
            "quiz": [
                {
                    "type": "extraction_analysis",
                    "concept": "under_extraction_fix",
                    "question": "Your shot (18 g → 30 g in 20 s) tastes sharply sour, slightly salty, and short with no dryness. What should you test first?",
                    "options": [
                        "Lengthen yield to 36–40 g or grind slightly finer (one variable at a time)",
                        "Shorten yield to 24 g",
                        "Grind much coarser",
                    ],
                    "answer_index": 0,
                    "explanation": "Short ratio + sharp sourness points to under-extraction; increasing extraction brings sweetness and balance.",
                },
                {
                    "type": "extraction_analysis",
                    "concept": "over_extraction_fix",
                    "question": "A medium-dark espresso (18 g → 45 g in 38 s) tastes muted, harsh, and dry. What is the best single-variable move?",
                    "options": [
                        "Shorten yield (e.g., 34–36 g) or grind slightly coarser",
                        "Increase temperature to maximum",
                        "Grind even finer",
                    ],
                    "answer_index": 0,
                    "explanation": "Cutting the tail of a long shot on a soluble roast removes late bitter/astringent compounds.",
                },
            ],
        },
    },
    {
        "slug": "l2-dial-in",
        "level": 2,
        "track": "intermediate",
        "order": 16,
        "duration_min": 7,
        "defect_tags": ["unpleasant_sharp", "excessive_harsh"],
        "diagram_key": None,
        "suggested_origin_code": "CO",
        "fr": {
            "title": "Méthodologie de Dial-in : régler un café en 3 à 4 tasses",
            "objective": "Appliquer un protocole rigoureux (une variable à la fois) pour régler rapidement n'importe quel nouveau paquet.",
            "summary": "Fixer la dose, choisir un ratio de départ adapté à la torréfaction, régler mouture puis ratio, et sauvegarder sa recette de référence.",
            "sections": [
                {
                    "heading": "Étape 1 : Verrouiller le socle",
                    "body": "Choisissez une dose adaptée à votre panier et gardez-la constante tout au long du dial-in. Choisissez un ratio de départ cohérent avec la torréfaction (ex. 1:1,8 pour foncé, 1:2 pour medium, 1:2,4 pour clair) et une préparation de galette identique.",
                },
                {
                    "heading": "Étape 2 : Trouver la zone de mouture",
                    "body": "Tirez une première tasse, goûtez-la et ajustez uniquement la mouture pour trouver une extraction propre sans channeling, ni trop rapide ni étouffée. Ne cherchez pas un chiffre magique de secondes : cherchez la propreté et la douceur.",
                },
                {
                    "heading": "Étape 3 : Peaufiner le ratio et sauvegarder la référence",
                    "body": "Une fois la mouture dans la bonne fenêtre, affinez le ratio par paliers de 3 à 5 g en tasse pour équilibrer acidité, douceur et texture. Dès que la tasse vous plaît, marquez-la comme « Recette de référence » dans BaristApp : vous retrouverez ces réglages instantanément au prochain rachat !",
                },
            ],
            "example": "Avec le module Dial-in guidé de BaristApp, chaque itération garde la trace exacte de la variable modifiée et calcule l'ajustement recommandé pour la tasse suivante.",
            "common_mistakes": [
                "Modifier à la fois la dose, la mouture et le poids liquide entre deux tirages.",
                "Oublier de noter le réglage qui a fonctionné et devoir tout recommencer au paquet suivant.",
            ],
            "exercise": "Lancez une session dans l'onglet Dial-in de BaristApp sur votre café actif et marquez votre meilleur tirage comme Recette de référence.",
            "takeaways": [
                "Une seule variable modifiée à la fois : c'est la règle d'or du dial-in.",
                "Ordre efficace : Dose fixe → Mouture → Ratio → Température.",
                "Marquez vos réglages gagnants comme Recette de référence pour les retrouver au rachat.",
            ],
            "sources": [
                "Barista Hustle — Dialing In",
                "James Hoffmann — How to Dial In Espresso",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "dialin_one_variable",
                    "question": "Pourquoi est-il fondamental de ne changer qu'une seule variable à la fois lors d'un dial-in ?",
                    "options": [
                        "Pour user moins vite la machine",
                        "Pour identifier clairement la cause exacte de l'amélioration ou de la dégradation en tasse",
                        "Parce que la balance ne peut mesurer qu'une variable",
                    ],
                    "answer_index": 1,
                    "explanation": "Changer plusieurs paramètres en même temps rend impossible de savoir quel levier a produit l'effet gustatif observé.",
                },
                {
                    "type": "ratio_calc",
                    "concept": "dialin_ratio_math",
                    "question": "Vous dosez 16 g dans un panier 51 mm et visez un ratio de 1:2,5 pour un café clair. Quel poids liquide devez-vous viser sur la balance ?",
                    "options": ["32 g", "36 g", "40 g", "45 g"],
                    "answer_index": 2,
                    "explanation": "16 g × 2,5 = 40 g de boisson en tasse.",
                },
            ],
        },
        "en": {
            "title": "Dial-In Methodology: Mastering Any New Bag in 3–4 Shots",
            "objective": "Follow a disciplined single-variable workflow to dial in new coffees quickly with minimal waste.",
            "summary": "Lock dose, pick a roast-aware starting ratio, dial grind then ratio, and save your reference shot.",
            "sections": [
                {
                    "heading": "Step 1: Lock Your Foundation",
                    "body": "Pick a basket-appropriate dose and keep it fixed. Choose a starting ratio aligned with roast level (e.g., 1:1.8 dark, 1:2 medium, 1:2.4 light) and keep puck prep identical.",
                },
                {
                    "heading": "Step 2: Dial In Grind First",
                    "body": "Taste your opening shot and adjust only grind until flow is clean and free of channeling — chasing clarity and sweetness rather than an arbitrary second count.",
                },
                {
                    "heading": "Step 3: Fine-Tune Ratio & Save Reference",
                    "body": "Once grind is in range, nudge yield by 3–5 g increments to polish sweetness and body. Mark your winning shot as a Reference Recipe in BaristApp so it's ready whenever you rebuy that coffee.",
                },
            ],
            "example": "BaristApp's Guided Dial-In tracks every step and isolates the single recommended adjustment for your next pull.",
            "common_mistakes": [
                "Changing dose, grind, and yield all at once.",
                "Forgetting to save winning recipes for future bags of the same coffee.",
            ],
            "exercise": "Start a Guided Dial-In session in BaristApp on your active coffee and mark your best cup as a Reference Recipe.",
            "takeaways": [
                "Change only one variable at a time.",
                "Reliable order: Fixed dose → Grind → Ratio → Temperature.",
                "Save reference recipes so rebuying a coffee is effortless.",
            ],
            "sources": [
                "Barista Hustle — Dialing In",
                "James Hoffmann — How to Dial In Espresso",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "dialin_one_variable",
                    "question": "Why should you change only one variable at a time when dialing in?",
                    "options": [
                        "To save electricity",
                        "So you know with certainty which adjustment improved or worsened the cup",
                        "Because scales only measure one metric",
                    ],
                    "answer_index": 1,
                    "explanation": "Changing multiple variables simultaneously hides cause and effect.",
                },
                {
                    "type": "ratio_calc",
                    "concept": "dialin_ratio_math",
                    "question": "You dose 16 g in a 51 mm basket and target a 1:2.5 ratio for a light roast. What liquid yield should you stop at?",
                    "options": ["32 g", "36 g", "40 g", "45 g"],
                    "answer_index": 2,
                    "explanation": "16 g × 2.5 = 40 g liquid yield.",
                },
            ],
        },
    },
    # =========================================================================
    # LEVEL 3 — LES BOISSONS LACTÉES / MILK DRINKS (6 lessons)
    # =========================================================================
    {
        "slug": "l3-milk-composition",
        "level": 3,
        "track": "beginner",
        "order": 17,
        "duration_min": 6,
        "defect_tags": [],
        "diagram_key": None,
        "suggested_origin_code": "BR",
        "fr": {
            "title": "Composition et choix du lait",
            "objective": "Comprendre le rôle des protéines, des lipides et du lactose dans la mousse, la texture et la douceur d'une boisson lactée.",
            "summary": "Pourquoi le lait entier offre une texture soyeuse, comment la température révèle le lactose et comment choisir son lait.",
            "sections": [
                {
                    "heading": "Protéines, lipides et lactose : le trio magique",
                    "body": "Les protéines (caséine et lactosérum, ~3,2–3,5 %) stabilisent les micro-bulles d'air injectées par la vapeur. Les matières grasses (lipides, ~3,5 % dans le lait entier) apportent l'onctuosité en bouche et l'aspect brillant. Le lactose, un sucre naturellement présent, est perçu comme nettement plus sucré entre 55 et 65 °C qu'à froid.",
                },
                {
                    "heading": "Lait entier, demi-écrémé ou frais ?",
                    "body": "Le lait entier (frais microfiltré ou UHT de qualité) offre le meilleur équilibre entre facilité de micro-mousse, brillance et gourmandise. Le lait écrémé mousse très vite mais donne une mousse plus sèche et moins veloutée. Un lait bien froid (~4 °C) en sortie de réfrigérateur vous offre plus de temps de texturation avant d'atteindre 60 °C.",
                },
                {
                    "heading": "Ne jamais dépasser ~65 °C",
                    "body": "Au-delà de 68–70 °C, les protéines du lait se dénaturent excessivement, la texture casse, la douceur perçue chute et une odeur d'œuf/lait bouilli apparaît.",
                },
            ],
            "example": "Un cappuccino texturé à 58–62 °C avec du lait entier froid paraît naturellement sucré sans aucun ajout de sucre.",
            "common_mistakes": [
                "Chauffer le lait jusqu'à ce que le pichet soit brûlant (> 70 °C), détruisant douceur et micro-mousse.",
                "Réchauffer plusieurs fois le même lait déjà monté.",
            ],
            "exercise": "Lors de votre prochaine boisson lactée, arrêtez la vapeur dès que le pichet devient juste trop chaud pour garder la paume posée plus d'une seconde (~60 °C) et comparez la douceur avec un lait plus chaud.",
            "takeaways": [
                "Protéines = structure de la mousse ; lipides = velouté ; lactose = douceur naturelle à 55–65 °C.",
                "Démarrez toujours avec un lait bien froid (~4 °C) dans un pichet propre.",
                "Zone cible idéale : 55–65 °C (jamais > 70 °C).",
            ],
            "sources": [
                "Barista Hustle — Milk Science",
                "Steven Abbott & Maxwell Colonna-Dashwood — Milk Foam Physics",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "milk_protein_role",
                    "question": "Quel composant du lait stabilise principalement les bulles d'air pour former la micro-mousse ?",
                    "options": ["Les protéines", "L'eau minérale", "Le sel uniquement"],
                    "answer_index": 0,
                    "explanation": "Les protéines se déplient autour des bulles d'air sous l'effet de la vapeur et créent un film élastique stable.",
                },
                {
                    "type": "mcq",
                    "concept": "milk_temperature",
                    "question": "Quelle plage de température maximise la douceur naturelle et la brillance du lait de vache ?",
                    "options": ["35–40 °C", "55–65 °C", "80–90 °C"],
                    "answer_index": 1,
                    "explanation": "Entre 55 et 65 °C, le lactose est perçu comme très doux sans dénaturer excessivement les protéines.",
                },
            ],
        },
        "en": {
            "title": "Milk Composition & Selection",
            "objective": "Understand how proteins, fat, and lactose govern foam stability, texture, and natural sweetness.",
            "summary": "Why cold whole milk builds glossy microfoam and why 55–65 °C is the sweetness sweet spot.",
            "sections": [
                {
                    "heading": "Proteins, Fats & Lactose",
                    "body": "Milk proteins (~3.2–3.5%) wrap and stabilize air bubbles. Milk fat (~3.5% in whole milk) creates velvety mouthfeel and glossy sheen. Natural lactose tastes noticeably sweeter between 55 and 65 °C than when cold.",
                },
                {
                    "heading": "Choosing and Chilling Your Milk",
                    "body": "Cold whole milk (~4 °C) gives you the longest window to stretch and vortex before hitting target temperature, yielding silky texture. Skim milk foams rapidly but feels stiffer and less creamy.",
                },
                {
                    "heading": "Never Overheat Past ~65 °C",
                    "body": "Above 68–70 °C, milk proteins denature excessively, foam collapses, perceived sweetness drops, and sulfurous cooked notes appear.",
                },
            ],
            "example": "A cappuccino steamed to 58–62 °C with cold whole milk tastes noticeably sweet with zero added sugar.",
            "common_mistakes": [
                "Steaming until the pitcher is scorching hot (> 70 °C).",
                "Re-steaming leftover milk multiple times.",
            ],
            "exercise": "On your next milk drink, stop steaming the moment the pitcher feels too hot to hold comfortably (~60 °C) and taste the natural sweetness.",
            "takeaways": [
                "Proteins stabilize bubbles; fats add silkiness; lactose peaks in perceived sweetness at 55–65 °C.",
                "Always start with fridge-cold milk (~4 °C).",
                "Target 55–65 °C and never boil milk.",
            ],
            "sources": [
                "Barista Hustle — Milk Science",
                "Lance Hedrick — Milk Steaming Fundamentals",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "milk_protein_role",
                    "question": "Which component in milk primarily stabilizes air bubbles to create microfoam?",
                    "options": ["Proteins", "Minerals", "Salt alone"],
                    "answer_index": 0,
                    "explanation": "Milk proteins form an elastic film around micro-bubbles during steaming.",
                },
                {
                    "type": "mcq",
                    "concept": "milk_temperature",
                    "question": "Which temperature window maximizes perceived sweetness and microfoam gloss in dairy milk?",
                    "options": ["35–40 °C", "55–65 °C", "80–90 °C"],
                    "answer_index": 1,
                    "explanation": "55–65 °C delivers peak sweetness without scalding proteins.",
                },
            ],
        },
    },
    {
        "slug": "l3-plant-milks",
        "level": 3,
        "track": "intermediate",
        "order": 18,
        "duration_min": 5,
        "defect_tags": [],
        "diagram_key": None,
        "suggested_origin_code": "CO",
        "fr": {
            "title": "Alternatives végétales (avoine, soja, amande, pois)",
            "objective": "Choisir et texturer efficacement les boissons végétales sans caillage ni séparation de mousse.",
            "summary": "Versions « Barista », rôle des tampons d'acidité, températures cibles plus basses et accord avec le café.",
            "sections": [
                {
                    "heading": "Pourquoi les versions « Barista » fonctionnent mieux",
                    "body": "Les boissons végétales classiques manquent souvent de protéines émulsifiantes ou caillent au contact d'un espresso acide et chaud. Les formules « Barista » ajoutent généralement un peu d'huile végétale (texture), des protéines et des régulateurs d'acidité (ex. phosphate dipotassique) pour prévenir le caillage.",
                },
                {
                    "heading": "Avoine, soja, amande et pois",
                    "body": "L'avoine Barista est la référence polyvalente : douce, neutre et très proche du lait de vache en micro-mousse. Le soja offre une excellente tenue de mousse grâce à sa richesse en protéines, mais supporte mal la surchauffe et les cafés très acides. L'amande donne une mousse plus fine qui retombe plus vite.",
                },
                {
                    "heading": "Adapter température et geste",
                    "body": "Secouez toujours la brique avant usage, incorporez un peu moins d'air qu'avec le lait entier, arrêtez la chauffe plus tôt (55–60 °C max, surtout soja et amande) et laissez reposer 10 secondes avant de tourbillonner et verser.",
                },
            ],
            "example": "Pour éviter qu'un lait de soja ne caille dans un Éthiopie très acidulé, versez d'abord un filet de boisson végétale froide ou tiède dans l'espresso ou limitez la température de chauffe à 55 °C.",
            "common_mistakes": [
                "Chauffer le lait de soja ou d'avoine à 65–70 °C comme du lait de vache.",
                "Oublier de secouer la brique (les émulsifiants se déposent au fond).",
            ],
            "exercise": "Testez une boisson végétale Barista (avoine ou soja) en arrêtant la vapeur vers 55–58 °C et enregistrez votre coût d'ingrédient laitier dans BaristApp.",
            "takeaways": [
                "Les versions Barista contiennent tampons d'acidité et lipides pour une micro-mousse stable.",
                "L'avoine Barista est la plus polyvalente ; le soja est riche en protéines mais sensible à la chaleur et à l'acidité.",
                "Chauffez légèrement moins chaud (55–60 °C) et secouez toujours la brique.",
            ],
            "sources": [
                "Barista Hustle — Plant-Based Milks",
                "SCA — Non-Dairy Steaming Techniques",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "plant_curdling",
                    "question": "Pourquoi un lait de soja standard caille-t-il parfois au contact d'un espresso clair très acide ?",
                    "options": [
                        "À cause du manque de sucre",
                        "La combinaison chaleur élevée + acidité basse en pH déstabilise les protéines de soja sans tampon d'acidité",
                        "Parce que le soja contient du lactose",
                    ],
                    "answer_index": 1,
                    "explanation": "L'acidité du café et la température élevée font coaguler les protéines de soja ; les versions Barista et une chauffe à ~55 °C limitent ce phénomène.",
                },
                {
                    "type": "true_false",
                    "concept": "plant_temp",
                    "question": "Vrai ou faux : les boissons végétales doivent être chauffées plus chaud que le lait de vache pour bien mousser.",
                    "options": ["Vrai", "Faux"],
                    "answer_index": 1,
                    "explanation": "Faux ! Elles s'expriment mieux légèrement plus bas (55–60 °C) pour préserver texture et éviter la séparation.",
                },
            ],
        },
        "en": {
            "title": "Plant-Based Milk Alternatives",
            "objective": "Select and steam oat, soy, almond, and pea milks smoothly without curdling or foam separation.",
            "summary": "Why Barista blends work, lower target temperatures, and pairing plant milks with specialty espresso.",
            "sections": [
                {
                    "heading": "Why 'Barista' Blends Perform Better",
                    "body": "Standard plant milks often split when poured into hot, acidic espresso. Barista formulations balance proteins, neutral oils, and acidity buffers to stabilize microfoam.",
                },
                {
                    "heading": "Oat, Soy, Almond & Pea",
                    "body": "Barista oat is the all-rounder for glossy microfoam and balanced sweetness. Soy has strong protein foam structure but curdles more easily at high heat or high coffee acidity. Almond produces lighter foam that separates sooner.",
                },
                {
                    "heading": "Adjusting Technique and Temperature",
                    "body": "Always shake the carton first, inject slightly less air than with whole dairy milk, stop steaming slightly cooler (55–60 °C), and swirl gently before pouring.",
                },
            ],
            "example": "Stopping soy milk around 55 °C prevents splitting even with brighter single-origin espressos.",
            "common_mistakes": [
                "Overheating soy or oat milk past 65 °C.",
                "Forgetting to shake the carton before pouring into the pitcher.",
            ],
            "exercise": "Steam a Barista oat or soy milk to 55–58 °C and log the milk ingredient cost in your BaristApp extraction.",
            "takeaways": [
                "Barista plant milks add buffers and texture stabilizers.",
                "Oat is the most versatile; soy foams well but dislikes high heat and high acidity.",
                "Shake well and steam slightly cooler (55–60 °C).",
            ],
            "sources": [
                "Barista Hustle — Plant-Based Milks",
                "Lance Hedrick — Steaming Alternative Milks",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "plant_curdling",
                    "question": "Why can standard soy milk curdle in a bright light-roast espresso?",
                    "options": [
                        "Lack of lactose",
                        "High heat combined with coffee acidity destabilizes unbuffered soy proteins",
                        "Too much calcium",
                    ],
                    "answer_index": 1,
                    "explanation": "Acidity + high temperature coagulate soy proteins; Barista blends and stopping near 55 °C prevent splitting.",
                },
                {
                    "type": "true_false",
                    "concept": "plant_temp",
                    "question": "True or False: Plant-based milks should be steamed hotter than dairy milk.",
                    "options": ["True", "False"],
                    "answer_index": 1,
                    "explanation": "False — plant milks hold microfoam best when stopped slightly cooler (55–60 °C).",
                },
            ],
        },
    },
    {
        "slug": "l3-steaming-microfoam",
        "level": 3,
        "track": "intermediate",
        "order": 19,
        "duration_min": 7,
        "defect_tags": [],
        "diagram_key": "milk_steaming",
        "suggested_origin_code": "BR",
        "fr": {
            "title": "Technique de texturation et micro-mousse",
            "objective": "Réussir une micro-mousse lisse, brillante et homogène (aspect peinture humide) en maîtrisant les 2 phases : étirement et vortex.",
            "summary": "Purge, positionnement de la buse, bruit de papier déchiré, tourbillon et nettoyage immédiat.",
            "sections": [
                {
                    "heading": "Préparation et purge de la buse",
                    "body": "Remplissez un pichet froid juste sous la base interne du bec (~1/3 à 1/2). Ouvrez la vapeur 2 secondes dans un chiffon pour purger l'eau condensée avant de plonger la buse.",
                },
                {
                    "heading": "Phase 1 : L'étirement (incorporation d'air, jusqu'à ~37 °C)",
                    "body": "Placez l'embout juste sous la surface, légèrement décentré (à « 2 heures » ou « 10 heures ») et inclinez le pichet pour lancer un tourbillon. Ouvrez la vapeur à fond : abaissez d'un millimètre pour entendre de petits « tss-tss » réguliers (comme du papier qu'on déchire doucement). Visez +20 % de volume pour un flat white/latte, +35–45 % pour un cappuccino.",
                },
                {
                    "heading": "Phase 2 : Le vortex (lissage, de 37 °C à ~60 °C)",
                    "body": "Dès que le pichet atteint la température de votre main (~37 °C), remontez le pichet de quelques millimètres pour immerger la buse et stopper l'entrée d'air : le tourbillon puissant casse les grosses bulles en micro-mousse soyeuse et brillante. Coupez la vapeur buse immergée, essuyez et purgez immédiatement la buse !",
                },
            ],
            "example": "Astuce économique pour s'entraîner sans gaspiller de lait : mettez de l'eau froide + 1 seule goutte de liquide vaisselle dans votre pichet ! La texture produite imite remarquablement la micro-mousse pour travailler le vortex.",
            "common_mistakes": [
                "Continuer à injecter de l'air alors que le lait dépasse déjà 45 °C (création de grosses bulles sèches impossibles à incorporer).",
                "Oublier de purger et d'essuyer la buse immédiatement après coupure (hygiène et bouchage).",
            ],
            "exercise": "Entraînez-vous d'abord 2 fois avec de l'eau froide + 1 goutte de liquide vaisselle pour positionner votre buse et déclencher un vortex silencieux dès la première seconde.",
            "takeaways": [
                "Phase 1 (< 37 °C) : incorporer doucement l'air (« papier déchiré »).",
                "Phase 2 (37 → 60 °C) : immerger la buse et maintenir un vortex rapide pour polir la micro-mousse.",
                "Toujours purger avant et essuyer + purger immédiatement après.",
            ],
            "sources": [
                "Lance Hedrick — Complete Milk Steaming Guide",
                "Emilee Bryant — Microfoam Fundamentals",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "microfoam_phases",
                    "question": "À quel moment faut-il arrêter d'incorporer de l'air (immerger la buse) pour passer en phase de vortex/polissage ?",
                    "options": [
                        "Quand le pichet atteint ~37 °C (tiède à la main) et le volume souhaité",
                        "À 65 °C juste avant de couper la vapeur",
                        "Avant même d'ouvrir la vapeur",
                    ],
                    "answer_index": 0,
                    "explanation": "Incorporer l'air tant que le lait est encore froid/tiède (~37 °C) laisse toute la montée jusqu'à 60 °C au vortex pour transformer l'air en micro-mousse homogène.",
                },
                {
                    "type": "error_id",
                    "concept": "microfoam_screech",
                    "question": "Pendant la texturation, la buse émet un sifflement aigu strident et le lait ne tourne pas. Quelle est l'erreur la plus probable ?",
                    "options": [
                        "La buse est trop profondément immergée et mal orientée, empêchant l'air d'entrer et le vortex de se former",
                        "Le lait est trop froid",
                        "Le pichet est en inox",
                    ],
                    "answer_index": 0,
                    "explanation": "Un sifflement aigu signifie souvent que la vapeur chauffe un lait immobile sans aération ni vortex : rapprochez la buse de la surface et décentrez-la pour lancer la rotation.",
                },
            ],
        },
        "en": {
            "title": "Steaming Technique & Silky Microfoam",
            "objective": "Create glossy, wet-paint microfoam by mastering the two-phase method: stretching and vortexing.",
            "summary": "Purging, wand angle, paper-tearing aeration, spinning vortex, and immediate hygiene.",
            "sections": [
                {
                    "heading": "Prep and Steam Wand Purge",
                    "body": "Fill a chilled pitcher just below the internal spout base. Purge the wand for 2 seconds into a cloth to clear condensed water before steaming.",
                },
                {
                    "heading": "Phase 1: Stretching (Aeration up to ~37 °C)",
                    "body": "Submerge the tip just below the surface, slightly off-center, and tilt the pitcher to establish a whirlpool. Open steam fully and listen for soft 'paper-tearing' chirps until volume expands ~20% (flat white/latte) or ~35–45% (cappuccino).",
                },
                {
                    "heading": "Phase 2: Vortex Polishing (37 °C to ~60 °C)",
                    "body": "Once the pitcher reaches body temperature (~37 °C), raise it slightly to bury the tip and stop adding air. Keep a vigorous swirl to fold bubbles into glossy wet-paint microfoam. Shut off steam before lifting out, then wipe and purge immediately.",
                },
            ],
            "example": "Practice zero-waste steaming with cold water plus 1 single drop of dish soap — it behaves remarkably like real milk for learning wand angle and vortex control.",
            "common_mistakes": [
                "Adding air above 45 °C, leaving dry macro-bubbles on top.",
                "Forgetting to wipe and purge the steam wand immediately.",
            ],
            "exercise": "Practice twice with cold water + 1 drop of dish soap to dial in a smooth, quiet vortex before steaming your next real milk drink.",
            "takeaways": [
                "Phase 1 (< 37 °C): gentle stretching ('paper-tearing' sound).",
                "Phase 2 (37 → 60 °C): submerge tip and spin a vigorous vortex to polish bubbles.",
                "Always purge before, and wipe + purge immediately after.",
            ],
            "sources": [
                "Lance Hedrick — Milk Steaming Guide",
                "Emilee Bryant — Microfoam Fundamentals",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "microfoam_phases",
                    "question": "When should you submerge the steam tip to finish aeration and focus on vortex polishing?",
                    "options": [
                        "Once the pitcher reaches ~37 °C (hand-warm) and your target volume",
                        "At 65 °C right before shutting off steam",
                        "Before turning on steam",
                    ],
                    "answer_index": 0,
                    "explanation": "Finishing aeration while the milk is still hand-warm gives the vortex ample time to polish bubbles into microfoam.",
                },
                {
                    "type": "error_id",
                    "concept": "microfoam_screech",
                    "question": "The steam wand emits a loud high-pitched screech and the milk sits still. What is wrong?",
                    "options": [
                        "The tip is buried too deep without proper angle to introduce air or spin a vortex",
                        "The milk is too cold",
                        "Stainless steel pitchers always screech",
                    ],
                    "answer_index": 0,
                    "explanation": "Screeching signals stagnant milk with no aeration or swirl; bring the tip near the surface and angle off-center.",
                },
            ],
        },
    },
    {
        "slug": "l3-classic-drinks",
        "level": 3,
        "track": "beginner",
        "order": 20,
        "duration_min": 5,
        "defect_tags": [],
        "diagram_key": None,
        "suggested_origin_code": "BR",
        "fr": {
            "title": "Cappuccino, Latte, Flat White et Cortado",
            "objective": "Distinguer les grands classiques lactés par leurs proportions espresso/lait, leur volume et leur épaisseur de mousse.",
            "summary": "Repères de proportions clairs pour reproduire les boissons de coffee shop à la maison.",
            "sections": [
                {
                    "heading": "Cortado (~100–120 ml)",
                    "body": "Proportions proches de 1:1 entre un double espresso (~36–40 ml) et une quantité équivalente de lait chaud très faiblement moussé (~0,5 cm). Le café reste nettement au premier plan, adouci juste ce qu'il faut.",
                },
                {
                    "heading": "Flat White (~150–170 ml)",
                    "body": "Originaire d'Australie et de Nouvelle-Zélande : double espresso (ou double ristretto) complété de lait à micro-mousse très fine et fluide (~0,5 cm de mousse). Très intense en café et d'une texture veloutée homogène de la première à la dernière gorgée.",
                },
                {
                    "heading": "Cappuccino (~150–180 ml) vs Caffè Latte (~240–300 ml)",
                    "body": "Le cappuccino moderne de spécialité associe un espresso (simple ou double) dans une tasse de 150–180 ml avec une micro-mousse plus généreuse (~1,2 à 1,5 cm), équilibrant force café et onctuosité. Le latte utilise un grand verre ou mug (240–300 ml) avec davantage de lait et une fine couche de mousse (~0,5–1 cm), offrant une boisson plus douce et lactée.",
                },
            ],
            "example": "Avec BaristApp Coffee Budget, renseigner le type de boisson (cappuccino, latte, flat white) permet de comparer exactement votre coût maison au tarif équivalent en coffee shop !",
            "common_mistakes": [
                "Confondre mousse sèche à la cuillère et vraie micro-mousse intégrée dans un cappuccino moderne.",
                "Utiliser un espresso sous-extrait en pensant que le lait cachera le défaut (une acidité piquante perce souvent le lait).",
            ],
            "exercise": "Consultez les recettes Cappuccino, Flat White et Cortado dans l'onglet Recettes de BaristApp et préparez votre favorite en enregistrant le type de boisson.",
            "takeaways": [
                "Cortado : ~1:1 espresso/lait, mousse très fine.",
                "Flat White : ~160 ml, double espresso, micro-mousse très fine (~0,5 cm).",
                "Cappuccino : ~160–180 ml, mousse généreuse (~1,2–1,5 cm) ; Latte : ~250–300 ml, plus doux et lacté.",
            ],
            "sources": [
                "SCA Beverage Standards",
                "James Hoffmann — Milk Coffee Ratios",
            ],
            "quiz": [
                {
                    "type": "matching",
                    "concept": "milk_drinks_ratios",
                    "question": "Quelle boisson associe typiquement un volume d'environ 100–120 ml à proportions quasi égales (1:1) entre espresso et lait chaud ?",
                    "options": ["Caffè Latte", "Cortado", "Cappuccino"],
                    "answer_index": 1,
                    "explanation": "Le Cortado (« coupé » en espagnol) marie espresso et lait à parts sensiblement égales.",
                },
                {
                    "type": "mcq",
                    "concept": "flat_white_vs_cappuccino",
                    "question": "Dans un coffee shop de spécialité, qu'est-ce qui distingue principalement un Flat White d'un Cappuccino de même taille (~160–180 ml) ?",
                    "options": [
                        "Le Flat White se sert froid",
                        "Le Flat White possède une couche de micro-mousse plus fine (~0,5 cm) que le Cappuccino (~1,2–1,5 cm)",
                        "Le Cappuccino ne contient pas d'espresso",
                    ],
                    "answer_index": 1,
                    "explanation": "À volume comparable, le Flat White est plus lisse et finement texturé, tandis que le Cappuccino offre une mousse plus généreuse et aérienne.",
                },
            ],
        },
        "en": {
            "title": "Cappuccino, Latte, Flat White & Cortado",
            "objective": "Distinguish classic espresso milk drinks by cup volume, espresso-to-milk ratio, and foam depth.",
            "summary": "Clear specialty coffee benchmarks so you can recreate café classics cleanly at home.",
            "sections": [
                {
                    "heading": "Cortado (~100–120 ml)",
                    "body": "Roughly equal parts (1:1) double espresso and lightly textured warm milk (~0.5 cm foam). Coffee flavor stays front and center with softened edges.",
                },
                {
                    "heading": "Flat White (~150–170 ml)",
                    "body": "Born in Australia/New Zealand: double espresso (or ristretto) topped with thin, glossy microfoam (~0.5 cm). Bold coffee presence with seamless velvety integration.",
                },
                {
                    "heading": "Cappuccino (~150–180 ml) vs. Caffè Latte (~240–300 ml)",
                    "body": "A modern specialty cappuccino balances espresso with thicker, plush microfoam (~1.2–1.5 cm) in a 150–180 ml cup. A latte stretches into 240–300 ml with more milk and thin foam (~0.5–1 cm) for a creamier, milder cup.",
                },
            ],
            "example": "Tagging your drink type (cappuccino, flat white, latte) in BaristApp powers accurate coffee-shop savings comparisons in Coffee Budget!",
            "common_mistakes": [
                "Scooping dry stiff foam instead of pouring integrated microfoam.",
                "Assuming milk hides a poorly dialed espresso — sharp sourness still cuts through.",
            ],
            "exercise": "Open the Recipes tab in BaristApp, pick Cappuccino, Flat White, or Cortado, and log your drink type.",
            "takeaways": [
                "Cortado: ~1:1 espresso to milk, thin foam.",
                "Flat White: ~160 ml, bold espresso, thin glossy microfoam (~0.5 cm).",
                "Cappuccino: ~160–180 ml, plush foam (~1.2–1.5 cm); Latte: ~250–300 ml, milk-forward.",
            ],
            "sources": [
                "SCA Beverage Standards",
                "James Hoffmann — Milk Drinks Explained",
            ],
            "quiz": [
                {
                    "type": "matching",
                    "concept": "milk_drinks_ratios",
                    "question": "Which drink pairs roughly equal parts (1:1) of espresso and lightly steamed milk in ~100–120 ml?",
                    "options": ["Caffè Latte", "Cortado", "Cappuccino"],
                    "answer_index": 1,
                    "explanation": "A Cortado cuts espresso with roughly an equal volume of warm milk.",
                },
                {
                    "type": "mcq",
                    "concept": "flat_white_vs_cappuccino",
                    "question": "In specialty cafés, what mainly separates a Flat White from a similar-sized Cappuccino?",
                    "options": [
                        "Flat Whites are served iced",
                        "Flat Whites feature thinner microfoam (~0.5 cm) vs. a Cappuccino's thicker foam (~1.2–1.5 cm)",
                        "Cappuccinos contain no espresso",
                    ],
                    "answer_index": 1,
                    "explanation": "Foam thickness and integration distinguish the velvety Flat White from the plush Cappuccino.",
                },
            ],
        },
    },
    {
        "slug": "l3-latte-art-basics",
        "level": 3,
        "track": "intermediate",
        "order": 21,
        "duration_min": 6,
        "defect_tags": [],
        "diagram_key": None,
        "suggested_origin_code": "CO",
        "fr": {
            "title": "Introduction au Latte Art : physique du versement",
            "objective": "Comprendre les 3 paramètres physiques qui font apparaître un motif net : hauteur, débit et inclinaison de la tasse.",
            "summary": "Préparer la toile de crema, intégrer le lait en hauteur, puis rapprocher le bec pour dessiner.",
            "sections": [
                {
                    "heading": "La règle d'or : la texture avant le poignet",
                    "body": "90 % de la réussite en latte art se joue avant même de verser : si la micro-mousse est trop épaisse (yaourt), elle forme des pâtés blancs ; si elle est trop fluide, elle disparaît sous la crema. Tourbillonnez le pichet juste avant de verser pour garder la mousse homogène et brillante.",
                },
                {
                    "heading": "Phase d'intégration (haut & fin)",
                    "body": "Inclinez une tasse large à fond rond vers vous (~45°). Versez un fin filet depuis 4–5 cm de hauteur : la gravité fait plonger le lait SOUS la crema sans la tacher, créant une base noisette uniforme jusqu'aux deux tiers de la tasse.",
                },
                {
                    "heading": "Phase de dessin (bas & fluide)",
                    "body": "Lorsque la tasse approche les 2/3, abaissez le bec du pichet jusqu'à presque toucher la surface du liquide au centre, accélérez légèrement le débit et redressez progressivement la tasse : la micro-mousse glisse désormais EN SURFACE et dessine un contraste blanc net sur la crema !",
                },
            ],
            "example": "Une tasse large à fond arrondi (type bol cappuccino 180–220 ml) facilite énormément le rapprochement du bec comparé à un mug haut et étroit.",
            "common_mistakes": [
                "Essayer de dessiner alors que le bec du pichet reste à 3 cm de la surface (le lait continue de couler sous la crema).",
                "Laisser le pichet posé 30 secondes sur le comptoir sans le remuer : la mousse se sépare alors du lait liquide.",
            ],
            "exercise": "Lors de vos 3 prochaines boissons lactées, concentrez-vous uniquement sur une base noisette propre (versement haut) puis une simple boule blanche centrée (bec collé à la surface).",
            "takeaways": [
                "Versement haut et fin = intégration sous la crema (toile homogène).",
                "Bec collé à la surface + débit un peu plus franc = dessin blanc en surface.",
                "Inclinez la tasse au début et redressez-la au fur et à mesure du remplissage.",
            ],
            "sources": [
                "Emilee Bryant — Latte Art Basics",
                "Lance Hedrick — Pouring Physics",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "latte_art_height",
                    "question": "Pourquoi verse-t-on d'abord d'un peu plus haut (4–5 cm) avant d'approcher le bec tout près de la surface ?",
                    "options": [
                        "Pour refroidir le lait",
                        "Pour que le filet plonge sous la crema et crée une toile uniforme, puis glisse en surface une fois le bec abaissé",
                        "Pour faire plus de bulles",
                    ],
                    "answer_index": 1,
                    "explanation": "La hauteur contrôle si le lait plonge sous la crema (intégration) ou glisse dessus (motif blanc).",
                },
                {
                    "type": "error_id",
                    "concept": "latte_art_no_white",
                    "question": "Votre micro-mousse est bonne, mais aucune tache blanche n'apparaît lorsque vous essayez de dessiner. Quelle est la cause la plus fréquente ?",
                    "options": [
                        "Le bec du pichet est resté trop haut par rapport à la surface du liquide",
                        "La tasse est trop propre",
                        "L'espresso est trop chaud",
                    ],
                    "answer_index": 0,
                    "explanation": "Dès que le bec est à plus de 1–2 cm de la surface, le lait perce la crema au lieu de flotter dessus : inclinez davantage la tasse pour coller le bec.",
                },
            ],
        },
        "en": {
            "title": "Introduction to Latte Art: Pouring Physics",
            "objective": "Master the three physical levers behind crisp latte art: pour height, flow rate, and cup tilt.",
            "summary": "Canvas setup, high-pour integration, and low-spout surface gliding.",
            "sections": [
                {
                    "heading": "Texture First, Wrist Second",
                    "body": "90% of latte art happens before you pour. Keep microfoam glossy and swirling so foam and milk stay unified.",
                },
                {
                    "heading": "Integration Phase (High & Thin)",
                    "body": "Tilt a wide, round-bottomed cup ~45°. Pour a thin stream from 4–5 cm high so milk dives beneath the crema, building an even hazelnut canvas up to ~2/3 full.",
                },
                {
                    "heading": "Design Phase (Low & Steady)",
                    "body": "Drop the pitcher spout right onto the liquid surface at center, increase flow slightly, and gradually level the cup: microfoam now glides across the surface to draw crisp white contrast.",
                },
            ],
            "example": "Wide bowl-shaped 180–220 ml cappuccino cups let your spout get much closer to the liquid than narrow tall mugs.",
            "common_mistakes": [
                "Hovering the spout 3 cm above the cup while trying to draw.",
                "Letting steamed milk sit still on the counter so foam separates.",
            ],
            "exercise": "Focus your next 3 milk drinks purely on a clean brown canvas followed by one centered white monk's head.",
            "takeaways": [
                "High thin pour = sinks below crema to set the canvas.",
                "Spout touching surface + fuller flow = draws crisp white patterns.",
                "Tilt the cup early and level smoothly as it fills.",
            ],
            "sources": [
                "Emilee Bryant — Latte Art Basics",
                "Lance Hedrick — Pouring Physics",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "latte_art_height",
                    "question": "Why do baristas pour from higher up initially before dropping the spout close to the surface?",
                    "options": [
                        "To cool the milk",
                        "High pouring dives under crema to create an even canvas; low pouring lets foam glide on top to draw",
                        "To add giant bubbles",
                    ],
                    "answer_index": 1,
                    "explanation": "Spout proximity governs whether milk sinks beneath or glides across the crema.",
                },
                {
                    "type": "error_id",
                    "concept": "latte_art_no_white",
                    "question": "Your microfoam looks glossy, yet no white pattern appears on the surface while pouring. What is the likeliest reason?",
                    "options": [
                        "The pitcher spout stayed too far above the liquid surface",
                        "The cup is too clean",
                        "The espresso was too fresh",
                    ],
                    "answer_index": 0,
                    "explanation": "Tilt the cup more so the pitcher spout nearly kisses the liquid surface during the design phase.",
                },
            ],
        },
    },
    {
        "slug": "l3-latte-art-patterns",
        "level": 3,
        "track": "advanced",
        "order": 22,
        "duration_min": 7,
        "defect_tags": [],
        "diagram_key": None,
        "suggested_origin_code": "BR",
        "fr": {
            "title": "Réaliser un cœur, une tulipe et une rosetta",
            "objective": "Décomposer la chorégraphie exacte des trois figures emblématiques du latte art.",
            "summary": "Du cœur symétrique aux étages empilés de la tulipe, jusqu'à l'oscillation fluide de la rosetta.",
            "sections": [
                {
                    "heading": "1. Le Cœur (la fondation de tout)",
                    "body": "Après avoir rempli aux 2/3 en hauteur, collez le bec au centre et versez régulièrement pour faire grandir un cercle blanc symétrique. Quand la tasse arrive presque à ras bord, relevez le pichet de 3–4 cm en réduisant le débit et traversez tout droit le cercle vers l'avant (« pull-through ») pour former la pointe du cœur.",
                },
                {
                    "heading": "2. La Tulipe (empilement de couches)",
                    "body": "Sur le même principe que le cœur, versez une première goutte blanche puis poussez-la doucement vers le fond de la tasse et stoppez net le filet. Répétez 2 ou 3 fois juste devant la couche précédente pour empiler les pétales, puis terminez par un petit cœur traversé d'un fin filet relevé.",
                },
                {
                    "heading": "3. La Rosetta (oscillation et recul)",
                    "body": "Collez le bec légèrement vers l'arrière du centre, ancrez une base blanche puis faites osciller doucement le poignet de gauche à droite (sans bouger tout le bras) en reculant progressivement vers le bord proche. Marquez une micro-pause au sommet pour former la pointe, relevez le pichet et coupez net à travers les feuilles.",
                },
            ],
            "example": "Ne passez à la tulipe qu'une fois votre cœur centré et symétrique 3 fois de suite : le pull-through propre du cœur est exactement le geste final de toutes les autres figures !",
            "common_mistakes": [
                "Oublier de relever le pichet lors du pull-through final, ce qui traîne une grosse bande blanche et déforme le motif.",
                "Osciller trop violemment pour la rosetta au lieu d'un petit mouvement souple du poignet.",
            ],
            "exercise": "Choisissez un seul motif (le cœur d'abord) pendant une semaine entière et photographiez vos progrès dans le journal BaristApp pour voir l'évolution.",
            "takeaways": [
                "Cœur = cercle centré + pull-through relevé et fin.",
                "Tulipe = 3 à 4 gouttes poussées et empilées + pull-through final.",
                "Rosetta = base ancrée + oscillation souple en reculant + coupe nette.",
            ],
            "sources": [
                "Lance Hedrick — Heart, Tulip & Rosetta Tutorials",
                "Emilee Bryant — Latte Art Progression",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "pull_through",
                    "question": "Lors du trait final (« pull-through ») d'un cœur ou d'une tulipe, comment faut-il positionner le pichet ?",
                    "options": [
                        "En gardant le bec collé à la surface avec un très fort débit",
                        "En relevant le pichet de quelques centimètres avec un fin filet pour couper proprement le motif",
                        "En inclinant la tasse encore plus fort",
                    ],
                    "answer_index": 1,
                    "explanation": "Relever le pichet et amincir le filet coupe net la mousse en tirant une pointe élégante sans laisser de traînée épaisse.",
                },
                {
                    "type": "true_false",
                    "concept": "tulip_stacking",
                    "question": "Vrai ou faux : pour dessiner une tulipe, on stoppe brièvement le filet entre chaque pétale empilé avant le trait final.",
                    "options": ["Vrai", "Faux"],
                    "answer_index": 0,
                    "explanation": "Vrai ! Ce sont les micro-arrêts et poussées successives qui créent la séparation nette entre les étages de la tulipe.",
                },
            ],
        },
        "en": {
            "title": "Pouring a Heart, Tulip & Rosetta",
            "objective": "Break down the exact pour sequence for the three foundational latte art patterns.",
            "summary": "Centered heart, stacked tulip layers, and rhythmic wrist-wiggled rosetta.",
            "sections": [
                {
                    "heading": "1. The Heart (Your Core Foundation)",
                    "body": "After setting a 2/3 canvas, drop the spout to center and pour steadily to grow a round white blob. Near the rim, lift the pitcher 3–4 cm, thin the stream, and slice straight through to pull a crisp tip.",
                },
                {
                    "heading": "2. The Tulip (Stacked Petals)",
                    "body": "Drop a first white base, nudge slightly forward, and pause the flow cleanly. Repeat 2–3 times right in front of the previous layer so each petal wraps around the last, finishing with a clean high pull-through.",
                },
                {
                    "heading": "3. The Rosetta (Gentle Wiggle & Retreat)",
                    "body": "Anchor a base slightly past center, start a relaxed side-to-side wrist wiggle as you slowly glide backward toward the near rim, pause briefly at the top tip, then lift and cut cleanly through the leaves.",
                },
            ],
            "example": "Master a centered, symmetrical heart 3 times in a row before moving to tulips — the final pull-through is identical across all three pours.",
            "common_mistakes": [
                "Forgetting to lift the pitcher on the pull-through, dragging a thick white smudge across the pattern.",
                "Shaking the entire arm instead of gently oscillating the wrist for rosettas.",
            ],
            "exercise": "Focus on just the heart for a full week and snap a photo on your BaristApp extractions to track visual progress.",
            "takeaways": [
                "Heart = centered blob + lifted thin pull-through.",
                "Tulip = 3–4 paused push-stacks + lifted pull-through.",
                "Rosetta = anchored base + gentle wrist wiggle while retreating + clean cut.",
            ],
            "sources": [
                "Lance Hedrick — Heart, Tulip & Rosetta Tutorials",
                "Emilee Bryant — Latte Art Progression",
            ],
            "quiz": [
                {
                    "type": "mcq",
                    "concept": "pull_through",
                    "question": "How should you adjust the pitcher during the final pull-through of a heart or tulip?",
                    "options": [
                        "Keep the spout touching the surface at high flow",
                        "Lift the pitcher a few centimeters with a thin stream to slice cleanly through",
                        "Tilt the cup steeper",
                    ],
                    "answer_index": 1,
                    "explanation": "Lifting and thinning the stream slices cleanly without dragging heavy foam across the design.",
                },
                {
                    "type": "true_false",
                    "concept": "tulip_stacking",
                    "question": "True or False: Pouring a tulip involves briefly stopping the stream between stacked layers before the final pull-through.",
                    "options": ["True", "False"],
                    "answer_index": 0,
                    "explanation": "True — clean pauses between pushes separate each petal distinctly.",
                },
            ],
        },
    },
]
