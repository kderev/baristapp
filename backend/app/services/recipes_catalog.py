"""Curated built-in specialty coffee recipes (bilingual FR/EN starting points, never universal dogma)."""

from __future__ import annotations

from typing import Any


def get_builtin_recipes(locale: str = "fr") -> list[dict[str, Any]]:
    is_fr = locale != "en"
    raw = [
        {
            "id": "builtin-espresso",
            "title_fr": "Espresso classique (point de départ)",
            "title_en": "Classic Espresso (Starting Point)",
            "category": "espresso",
            "difficulty": "beginner",
            "desc_fr": "Une base équilibrée et adaptable pour débuter le réglage d'un café de torréfaction moyenne.",
            "desc_en": "An adaptable starting point for dialing in a medium-roast espresso.",
            "ingredients": [
                {"name": "Café moulu fin" if is_fr else "Finely ground coffee", "amount": "18 g"},
                {
                    "name": "Eau filtrée" if is_fr else "Filtered water",
                    "amount": "→ 36–40 g en tasse" if is_fr else "→ 36–40 g yield",
                },
            ],
            "steps": [
                {
                    "title": "Peser & moudre" if is_fr else "Weigh & grind",
                    "instruction": "Pesez votre dose selon la capacité de votre panier (ex. 16–18 g en 51 mm ou 18 g en 58 mm)."
                    if is_fr
                    else "Weigh a dose suited to your basket size (e.g. 16–18 g for 51 mm or 18 g for 58 mm).",
                    "duration_s": None,
                },
                {
                    "title": "Préparer la galette" if is_fr else "Prep the puck",
                    "instruction": "Distribuez uniformément (WDT si disponible) puis tassez bien droit."
                    if is_fr
                    else "Distribute evenly (WDT if available) and tamp level.",
                    "duration_s": None,
                },
                {
                    "title": "Extraire & goûter" if is_fr else "Brew & taste",
                    "instruction": "Lancez le chronomètre et arrêtez autour de votre poids cible (ratio ~1:2 à 1:2,2). Ajustez ensuite selon le goût, pas le chrono seul."
                    if is_fr
                    else "Start your timer and stop near your target yield (~1:2 to 1:2.2). Adjust next shot by taste, not clock alone.",
                    "duration_s": 28,
                },
            ],
            "equipment_needed": ["Machine espresso", "Moulin espresso", "Balance 0.1g"],
            "recommended_params": {
                "dose_g": 18,
                "yield_g": 38,
                "ratio": "1:2.1",
                "note": "Point de départ adaptable" if is_fr else "Adaptable starting point",
            },
            "tips": "Sur une torréfaction claire et fruitée, n'hésitez pas à explorer un ratio de 1:2,3 à 1:2,5."
            if is_fr
            else "For light, fruity roasts, try opening the ratio to 1:2.3–1:2.5.",
            "alternatives": "Ristretto (1:1,5) pour plus de sirop, ou Turbo shot (mouture plus grossière, 1:2,5–1:3 en ~15–20 s)."
            if is_fr
            else "Ristretto (1:1.5) for syrupier body, or Turbo shot (coarser grind, 1:2.5–1:3 in ~15–20 s).",
        },
        {
            "id": "builtin-ristretto",
            "title_fr": "Ristretto concentré",
            "title_en": "Concentrated Ristretto",
            "category": "ristretto",
            "difficulty": "intermediate",
            "desc_fr": "Extraction plus courte mettant l'accent sur la texture sirupeuse et les notes chocolat/caramel.",
            "desc_en": "Shorter yield highlighting syrupy texture and chocolate/caramel sweetness.",
            "ingredients": [
                {"name": "Café moulu fin" if is_fr else "Finely ground coffee", "amount": "18 g"},
                {"name": "Boisson cible" if is_fr else "Target yield", "amount": "24–28 g"},
            ],
            "steps": [
                {
                    "title": "Réglage légèrement plus fin" if is_fr else "Slightly finer grind",
                    "instruction": "Utilisez une mouture légèrement plus fine qu'un espresso classique sur des torréfactions moyennes à foncées."
                    if is_fr
                    else "Use a slightly finer grind than classic espresso on medium to dark roasts.",
                    "duration_s": None,
                },
                {
                    "title": "Arrêt court" if is_fr else "Stop short",
                    "instruction": "Arrêtez l'extraction autour de 25–28 g en tasse et dégustez chaud."
                    if is_fr
                    else "Stop around 25–28 g yield and taste immediately.",
                    "duration_s": 26,
                },
            ],
            "equipment_needed": ["Machine espresso", "Moulin espresso", "Balance 0.1g"],
            "recommended_params": {"dose_g": 18, "yield_g": 27, "ratio": "1:1.5"},
            "tips": "Excellent en base de flat white ou cappuccino pour garder du caractère dans le lait."
            if is_fr
            else "Great base for milk drinks like flat white or cappuccino.",
            "alternatives": "Sur un café très clair, préférez un espresso allongé pour éviter une acidité trop vive."
            if is_fr
            else "On very light roasts, prefer a longer ratio to avoid overly sharp acidity.",
        },
        {
            "id": "builtin-lungo",
            "title_fr": "Lungo aromatique",
            "title_en": "Aromatic Lungo",
            "category": "lungo",
            "difficulty": "beginner",
            "desc_fr": "Un espresso plus allongé (ratio ~1:3) qui révèle davantage de nuances aromatiques sur les cafés fruités.",
            "desc_en": "An extended espresso (~1:3 ratio) opening up aromatics on light and fruity coffees.",
            "ingredients": [
                {"name": "Café" if is_fr else "Coffee", "amount": "16–18 g"},
                {"name": "Boisson cible" if is_fr else "Target yield", "amount": "48–54 g"},
            ],
            "steps": [
                {
                    "title": "Mouture légèrement ouverte" if is_fr else "Slightly coarser grind",
                    "instruction": "Ouvrez légèrement la mouture par rapport à un espresso court pour éviter l'astringence."
                    if is_fr
                    else "Open grind slightly compared to short espresso to avoid dry astringency.",
                    "duration_s": None,
                },
                {
                    "title": "Extraction allongée" if is_fr else "Extended pull",
                    "instruction": "Laissez couler jusqu'au ratio 1:3 puis remuez la tasse avant de goûter."
                    if is_fr
                    else "Pull to ~1:3 ratio and stir before tasting.",
                    "duration_s": 30,
                },
            ],
            "equipment_needed": ["Machine espresso", "Balance 0.1g"],
            "recommended_params": {"dose_g": 17, "yield_g": 51, "ratio": "1:3"},
            "tips": "Remuer la tasse homogénéise les couches d'extraction."
            if is_fr
            else "Swirling or stirring homogenizes the layered extraction.",
            "alternatives": "Si l'amertume apparaît en fin de bouche, essayez plutôt un Americano."
            if is_fr
            else "If bitterness appears at the finish, try an Americano instead.",
        },
        {
            "id": "builtin-americano",
            "title_fr": "Americano / Long Black",
            "title_en": "Americano / Long Black",
            "category": "americano",
            "difficulty": "beginner",
            "desc_fr": "Un espresso allongé à l'eau chaude filtrée pour une tasse propre sans sur-extraire le café.",
            "desc_en": "Espresso diluted with hot filtered water for a clean, long cup without over-extracting.",
            "ingredients": [
                {"name": "Espresso double" if is_fr else "Double espresso", "amount": "36–40 g"},
                {
                    "name": "Eau chaude (~85°C)" if is_fr else "Hot water (~85°C)",
                    "amount": "90–120 ml",
                },
            ],
            "steps": [
                {
                    "title": "Eau chaude d'abord (Long Black)"
                    if is_fr
                    else "Hot water first (Long Black)",
                    "instruction": "Versez 100 ml d'eau chaude dans la tasse pour préserver la crema."
                    if is_fr
                    else "Pour 100 ml hot water into the cup first to preserve crema.",
                    "duration_s": None,
                },
                {
                    "title": "Ajouter l'espresso" if is_fr else "Pull espresso on top",
                    "instruction": "Extrayez directement votre espresso par-dessus l'eau chaude."
                    if is_fr
                    else "Extract your espresso gently on top of the hot water.",
                    "duration_s": 28,
                },
            ],
            "equipment_needed": ["Machine espresso", "Bouilloire"],
            "recommended_params": {"water_ml": 100, "espresso_g": 38},
            "tips": "Une eau légèrement moins brûlante (80–85°C) permet de déguster plus vite et perçoit mieux la douceur."
            if is_fr
            else "Using 80–85°C water lets you taste sweetness sooner without scalding.",
            "alternatives": "Version glacée (Iced Americano) avec glaçons et eau fraîche."
            if is_fr
            else "Iced Americano over fresh ice and cold water.",
        },
        {
            "id": "builtin-flat-white",
            "title_fr": "Flat White soyeux",
            "title_en": "Silky Flat White",
            "category": "flat_white",
            "difficulty": "intermediate",
            "desc_fr": "Équilibre intense entre un double espresso et une fine micromousse de lait veloutée (~160 ml).",
            "desc_en": "Coffee-forward harmony of double espresso and thin velvety microfoam (~160 ml).",
            "ingredients": [
                {"name": "Double espresso" if is_fr else "Double espresso", "amount": "36 g"},
                {
                    "name": "Lait entier ou avoine barista"
                    if is_fr
                    else "Whole or barista oat milk",
                    "amount": "120 ml",
                },
            ],
            "steps": [
                {
                    "title": "Extraire la base espresso" if is_fr else "Pull the espresso base",
                    "instruction": "Préparez votre double espresso dans une tasse préchauffée de 160–180 ml."
                    if is_fr
                    else "Brew a double espresso into a warmed 160–180 ml cup.",
                    "duration_s": 28,
                },
                {
                    "title": "Texturer une fine micromousse" if is_fr else "Steam thin microfoam",
                    "instruction": "Incorporez de l'air seulement 2–3 secondes au début puis créez un vortex jusqu'à ~60°C (pichet chaud au toucher sans brûler)."
                    if is_fr
                    else "Stretch milk for just 2–3 seconds, then roll a smooth vortex until ~60°C.",
                    "duration_s": 25,
                },
                {
                    "title": "Verser en intégrant" if is_fr else "Pour smoothly",
                    "instruction": "Versez d'abord de haut pour intégrer, puis approchez le bec pour dessiner."
                    if is_fr
                    else "Pour slightly higher to integrate, then drop close to the surface to finish.",
                    "duration_s": None,
                },
            ],
            "equipment_needed": ["Machine espresso + buse vapeur", "Pichet à lait"],
            "recommended_params": {"milk_temp_c": "58–62°C", "cup_ml": 170},
            "tips": "Purgez toujours la buse vapeur avant et après texturage."
            if is_fr
            else "Always purge the steam wand before and after steaming.",
            "alternatives": "Cortado (parts égales espresso et lait texturé)."
            if is_fr
            else "Cortado (equal parts espresso and steamed milk).",
        },
        {
            "id": "builtin-cappuccino",
            "title_fr": "Cappuccino équilibré",
            "title_en": "Balanced Cappuccino",
            "category": "cappuccino",
            "difficulty": "intermediate",
            "desc_fr": "Espresso, lait chaud et mousse onctueuse et brillante en tasse de 180 ml.",
            "desc_en": "Espresso topped with glossy, creamy steamed milk foam in a 180 ml cup.",
            "ingredients": [
                {"name": "Espresso" if is_fr else "Espresso", "amount": "32–36 g"},
                {"name": "Lait" if is_fr else "Milk", "amount": "130 ml"},
            ],
            "steps": [
                {
                    "title": "Extraire l'espresso" if is_fr else "Pull espresso",
                    "instruction": "Extrayez votre espresso dans une tasse large préchauffée."
                    if is_fr
                    else "Pull espresso into a wide pre-warmed cup.",
                    "duration_s": 28,
                },
                {
                    "title": "Texturer une mousse plus généreuse" if is_fr else "Steam richer foam",
                    "instruction": "Incorporez de l'air 4–5 secondes puis lissez le tourbillon jusqu'à ~60°C."
                    if is_fr
                    else "Stretch for 4–5 seconds then polish in a vortex until ~60°C.",
                    "duration_s": 30,
                },
            ],
            "equipment_needed": ["Machine espresso", "Pichet à lait"],
            "recommended_params": {"milk_temp_c": "60°C", "cup_ml": 180},
            "tips": "Tapotez doucement le pichet et faites tourner le lait pour obtenir une brillance miroir."
            if is_fr
            else "Tap and swirl the pitcher to keep the foam glossy like wet paint.",
            "alternatives": "Lait d'avoine ou pois édition barista."
            if is_fr
            else "Barista oat or pea milk.",
        },
        {
            "id": "builtin-latte",
            "title_fr": "Café Latte doux",
            "title_en": "Smooth Caffè Latte",
            "category": "latte",
            "difficulty": "beginner",
            "desc_fr": "Boisson lactée généreuse et douce (~260 ml) idéale pour les matins tranquilles.",
            "desc_en": "Generous, comforting milk drink (~260 ml) with delicate microfoam.",
            "ingredients": [
                {"name": "Double espresso" if is_fr else "Double espresso", "amount": "36 g"},
                {"name": "Lait" if is_fr else "Milk", "amount": "220 ml"},
            ],
            "steps": [
                {
                    "title": "Espresso" if is_fr else "Espresso",
                    "instruction": "Extrayez un double espresso dans un grand verre ou mug."
                    if is_fr
                    else "Pull a double espresso into a tall glass or mug.",
                    "duration_s": 28,
                },
                {
                    "title": "Lait chaud velouté" if is_fr else "Warm silky milk",
                    "instruction": "Chauffez le lait avec très peu d'air pour une texture fluide et sucrée (~60°C)."
                    if is_fr
                    else "Steam with minimal aeration for sweet fluid milk (~60°C).",
                    "duration_s": 30,
                },
            ],
            "equipment_needed": ["Machine espresso", "Pichet à lait"],
            "recommended_params": {"cup_ml": 260},
            "tips": "Ne dépassez pas 65°C pour préserver la douceur naturelle du lactose."
            if is_fr
            else "Stay below 65°C to keep natural milk sweetness intact.",
            "alternatives": "Iced Latte sur glaçons sans chauffage du lait."
            if is_fr
            else "Iced Latte over ice with cold milk.",
        },
        {
            "id": "builtin-iced-latte",
            "title_fr": "Iced Latte rafraîchissant",
            "title_en": "Refreshing Iced Latte",
            "category": "iced_latte",
            "difficulty": "beginner",
            "desc_fr": "Espresso fraîchement extrait versé sur lait froid et glaçons.",
            "desc_en": "Fresh espresso poured over cold milk and ice.",
            "ingredients": [
                {"name": "Glaçons" if is_fr else "Ice cubes", "amount": "120 g"},
                {"name": "Lait froid" if is_fr else "Cold milk", "amount": "160 ml"},
                {"name": "Espresso" if is_fr else "Espresso", "amount": "36 g"},
            ],
            "steps": [
                {
                    "title": "Remplir de glaçons et lait" if is_fr else "Add ice & milk",
                    "instruction": "Remplissez un grand verre de gros glaçons puis versez le lait froid."
                    if is_fr
                    else "Fill a tall glass with large ice cubes and pour in cold milk.",
                    "duration_s": None,
                },
                {
                    "title": "Verser l'espresso" if is_fr else "Top with espresso",
                    "instruction": "Versez l'espresso doucement sur le lait froid pour refroidir sans dilution excessive."
                    if is_fr
                    else "Pour fresh espresso gently over the cold milk.",
                    "duration_s": 28,
                },
            ],
            "equipment_needed": ["Machine espresso", "Grand verre"],
            "recommended_params": {"milk_ml": 160, "espresso_g": 36},
            "tips": "Verser l'espresso dans le lait (plutôt que directement sur la glace seule) évite une fonte brutale."
            if is_fr
            else "Pouring espresso into cold milk melts less ice than pouring onto bare ice.",
            "alternatives": "Ajoutez un trait de sirop d'érable ou vanille maison."
            if is_fr
            else "Optional dash of maple or vanilla syrup.",
        },
        {
            "id": "builtin-espresso-tonic",
            "title_fr": "Espresso Tonic agrumes",
            "title_en": "Citrus Espresso Tonic",
            "category": "espresso_tonic",
            "difficulty": "beginner",
            "desc_fr": "Mariage pétillant entre un espresso fruité/agrumes et un tonic peu sucré.",
            "desc_en": "Sparkling pairing of a fruity/citrus espresso with crisp tonic water.",
            "ingredients": [
                {"name": "Glaçons" if is_fr else "Ice", "amount": "120 g"},
                {"name": "Tonic artisanal" if is_fr else "Craft tonic water", "amount": "140 ml"},
                {"name": "Espresso fruité" if is_fr else "Fruity espresso", "amount": "36 g"},
                {
                    "name": "Zeste d'orange ou citron" if is_fr else "Orange or lemon twist",
                    "amount": "1",
                },
            ],
            "steps": [
                {
                    "title": "Préparer le verre" if is_fr else "Build the glass",
                    "instruction": "Mettez les glaçons et le tonic bien frais dans un verre haut."
                    if is_fr
                    else "Add ice and chilled tonic to a tall glass.",
                    "duration_s": None,
                },
                {
                    "title": "Verser lentement l'espresso" if is_fr else "Float the espresso",
                    "instruction": "Versez l'espresso très doucement sur un glaçon pour limiter la mousse et créer deux strates."
                    if is_fr
                    else "Pour espresso slowly over an ice cube to minimize foaming and layer cleanly.",
                    "duration_s": None,
                },
            ],
            "equipment_needed": ["Machine espresso", "Verre haut"],
            "recommended_params": {"tonic_ml": 140, "espresso_g": 36},
            "tips": "Les cafés lavés d'Éthiopie ou du Kenya aux notes d'agrumes subliment cette boisson."
            if is_fr
            else "Washed Ethiopian or Kenyan coffees with citrus notes shine in an Espresso Tonic.",
            "alternatives": "Remplacez le tonic par du jus de pamplemousse frais ou de l'eau pétillante."
            if is_fr
            else "Try sparkling yuzu or fresh grapefruit soda.",
        },
        {
            "id": "builtin-cold-brew",
            "title_fr": "Cold Brew infusion lente",
            "title_en": "Slow-Steeped Cold Brew",
            "category": "cold_brew",
            "difficulty": "beginner",
            "desc_fr": "Infusion à froid douce et peu acide, concentrée ou prête à boire.",
            "desc_en": "Smooth, low-acidity cold immersion brew.",
            "ingredients": [
                {
                    "name": "Café moulu grossier" if is_fr else "Coarsely ground coffee",
                    "amount": "60 g",
                },
                {
                    "name": "Eau filtrée fraîche" if is_fr else "Cold filtered water",
                    "amount": "600 ml",
                },
            ],
            "steps": [
                {
                    "title": "Mélanger café et eau" if is_fr else "Combine coffee & water",
                    "instruction": "Mélangez 60 g de café moulu grossièrement avec 600 ml d'eau filtrée (ratio 1:10)."
                    if is_fr
                    else "Combine 60 g coarsely ground coffee with 600 ml filtered water (1:10).",
                    "duration_s": None,
                },
                {
                    "title": "Infuser 14 à 18 heures au frais"
                    if is_fr
                    else "Steep 14–18 hours chilled",
                    "instruction": "Laissez infuser au réfrigérateur puis filtrez à travers un filtre papier."
                    if is_fr
                    else "Refrigerate for 14–18 hours, then strain through a paper filter.",
                    "duration_s": None,
                },
            ],
            "equipment_needed": ["Carafe", "Filtre papier ou French Press"],
            "recommended_params": {"ratio": "1:10", "steep_hours": "14–18h"},
            "tips": "Un filtre papier en fin de filtration retire les fines et garde le cold brew propre jusqu'à 4 jours au frais."
            if is_fr
            else "A final paper filtration removes sediment and keeps the brew clean for up to 4 days chilled.",
            "alternatives": "Allongez d'un trait d'eau ou de lait selon votre goût."
            if is_fr
            else "Dilute with water or milk to taste.",
        },
        {
            "id": "builtin-v60",
            "title_fr": "V60 — Méthode filtre en 3 versements",
            "title_en": "V60 — 3-Pour Filter Method",
            "category": "v60",
            "difficulty": "intermediate",
            "desc_fr": "Clarté aromatique exceptionnelle, idéale pour les cafés lavés, floraux et d'agrumes.",
            "desc_en": "High aromatic clarity, ideal for washed, floral, and citrus-forward coffees.",
            "ingredients": [
                {
                    "name": "Café moulu moyen-fin" if is_fr else "Medium-fine coffee",
                    "amount": "15 g",
                },
                {
                    "name": "Eau filtrée (~93–96°C)" if is_fr else "Filtered water (~93–96°C)",
                    "amount": "250 g",
                },
            ],
            "steps": [
                {
                    "title": "Rincer le filtre & préchauffer"
                    if is_fr
                    else "Rinse filter & preheat",
                    "instruction": "Rincez le filtre papier à l'eau chaude et videz l'eau de rinçage."
                    if is_fr
                    else "Rinse the paper filter with hot water and discard rinse water.",
                    "duration_s": None,
                },
                {
                    "title": "Bloom (pré-infusion)" if is_fr else "Bloom",
                    "instruction": "Versez 45 g d'eau, tourbillonnez doucement et laissez dégazer 45 secondes."
                    if is_fr
                    else "Pour 45 g water, gently swirl, and bloom for 45 seconds.",
                    "duration_s": 45,
                },
                {
                    "title": "Versement principal" if is_fr else "First main pour",
                    "instruction": "Versez en cercles réguliers jusqu'à 150 g d'eau."
                    if is_fr
                    else "Pour in steady concentric circles up to 150 g.",
                    "duration_s": 45,
                },
                {
                    "title": "Versement final & drawdown" if is_fr else "Final pour & drawdown",
                    "instruction": "Versez jusqu'à 250 g, un léger tourbillon pour aplanir le lit, puis laissez s'écouler."
                    if is_fr
                    else "Pour up to 250 g, give one gentle swirl to flatten the bed, and let draw down.",
                    "duration_s": 90,
                },
            ],
            "equipment_needed": ["V60 + filtre papier", "Bouilloire col de cygne", "Balance 0.1g"],
            "recommended_params": {
                "dose_g": 15,
                "water_g": 250,
                "ratio": "1:16.7",
                "temp_c": "93–96°C",
            },
            "tips": "Ajustez la mouture selon le goût : plus fin si aqueux/acide, plus grossier si amer/astringent."
            if is_fr
            else "Adjust grind by taste: finer if thin/sour, coarser if bitter/astringent.",
            "alternatives": "Version V60 glacée (Japanese Iced Coffee) : 100 g de glaçons en carafe + 150 g d'eau chaude."
            if is_fr
            else "Japanese Iced V60: 100 g ice in server + 150 g hot pour.",
        },
        {
            "id": "builtin-aeropress",
            "title_fr": "AeroPress — Infusion douce polyvalente",
            "title_en": "AeroPress — Smooth Versatile Brew",
            "category": "aeropress",
            "difficulty": "beginner",
            "desc_fr": "Méthode tolérante, voyage-friendly et très régulière combinant immersion et filtration papier.",
            "desc_en": "Forgiving, travel-friendly immersion brew with crisp paper filtration.",
            "ingredients": [
                {"name": "Café moulu moyen" if is_fr else "Medium-ground coffee", "amount": "14 g"},
                {"name": "Eau (~92–95°C)" if is_fr else "Water (~92–95°C)", "amount": "220 g"},
            ],
            "steps": [
                {
                    "title": "Verser toute l'eau" if is_fr else "Pour all water",
                    "instruction": "Versez 220 g d'eau sur 14 g de café puis insérez légèrement le piston pour créer le vide."
                    if is_fr
                    else "Pour 220 g water over 14 g coffee and insert the plunger slightly to create a seal.",
                    "duration_s": 120,
                },
                {
                    "title": "Tourbillonner & presser" if is_fr else "Swirl & press",
                    "instruction": "À 2:00, tourbillonnez doucement, attendez 30 s, puis pressez lentement sur 30 secondes."
                    if is_fr
                    else "At 2:00, swirl gently, wait 30 s, then press slowly over 30 seconds.",
                    "duration_s": 60,
                },
            ],
            "equipment_needed": ["AeroPress + filtre", "Balance"],
            "recommended_params": {"dose_g": 14, "water_g": 220, "ratio": "1:15.7"},
            "tips": "Pressez doucement sans forcer pour éviter de chasser les particules fines amères."
            if is_fr
            else "Press gently to avoid pushing bitter fines through the filter.",
            "alternatives": "Méthode concentrée (18 g / 90 g d'eau) pour une base lactée en voyage."
            if is_fr
            else "Concentrated style (18 g / 90 g water) for travel milk drinks.",
        },
        {
            "id": "builtin-chemex",
            "title_fr": "Chemex — Tasse cristalline",
            "title_en": "Chemex — Tea-Like Clarity",
            "category": "chemex",
            "difficulty": "intermediate",
            "desc_fr": "Grâce à son filtre papier épais, la Chemex produit une tasse d'une grande pureté pour 2 à 3 personnes.",
            "desc_en": "Thick bonded paper filters yield an exceptionally clean, tea-like carafe for sharing.",
            "ingredients": [
                {
                    "name": "Café moulu moyen-grossier" if is_fr else "Medium-coarse coffee",
                    "amount": "30 g",
                },
                {"name": "Eau (~94°C)" if is_fr else "Water (~94°C)", "amount": "500 g"},
            ],
            "steps": [
                {
                    "title": "Rincer abondamment le filtre" if is_fr else "Thoroughly rinse filter",
                    "instruction": "Placez les 3 plis côté bec verseur et rincez bien le filtre à l'eau chaude."
                    if is_fr
                    else "Place the 3-layer side toward the spout and rinse thoroughly with hot water.",
                    "duration_s": None,
                },
                {
                    "title": "Bloom" if is_fr else "Bloom",
                    "instruction": "Versez 90 g d'eau et laissez dégazer 45 s."
                    if is_fr
                    else "Pour 90 g water and bloom for 45 s.",
                    "duration_s": 45,
                },
                {
                    "title": "Versements réguliers" if is_fr else "Steady pours",
                    "instruction": "Montez jusqu'à 300 g puis 500 g en maintenant un niveau d'eau stable."
                    if is_fr
                    else "Pour to 300 g then 500 g maintaining a steady slurry level.",
                    "duration_s": 180,
                },
            ],
            "equipment_needed": ["Chemex + filtres Chemex", "Bouilloire col de cygne", "Balance"],
            "recommended_params": {"dose_g": 30, "water_g": 500, "ratio": "1:16.7"},
            "tips": "Moulez légèrement plus grossier qu'en V60 pour compenser l'épaisseur du filtre."
            if is_fr
            else "Grind slightly coarser than V60 to compensate for the thicker paper.",
            "alternatives": "Adaptez au ratio 1:15 pour un peu plus de corps."
            if is_fr
            else "Try 1:15 for slightly heavier body.",
        },
        {
            "id": "builtin-french-press",
            "title_fr": "French Press (Méthode douce sans boue)",
            "title_en": "French Press (Clean Cup Method)",
            "category": "french_press",
            "difficulty": "beginner",
            "desc_fr": "Infusion riche en corps tout en limitant les sédiments en tasse.",
            "desc_en": "Full-bodied immersion brew while minimizing silt in the cup.",
            "ingredients": [
                {"name": "Café moulu moyen" if is_fr else "Medium-ground coffee", "amount": "30 g"},
                {"name": "Eau (~94°C)" if is_fr else "Water (~94°C)", "amount": "500 g"},
            ],
            "steps": [
                {
                    "title": "Infuser 4 minutes" if is_fr else "Steep 4 minutes",
                    "instruction": "Versez 500 g d'eau sur 30 g de café et laissez infuser 4 minutes."
                    if is_fr
                    else "Pour 500 g water over 30 g coffee and steep 4 minutes.",
                    "duration_s": 240,
                },
                {
                    "title": "Casser la croûte & attendre" if is_fr else "Break crust & settle",
                    "instruction": "Remuez délicatement la surface, retirez la mousse si souhaité, puis laissez reposer 5 minutes."
                    if is_fr
                    else "Gently break the crust, skim surface foam if desired, and wait 5 minutes for grounds to sink.",
                    "duration_s": 300,
                },
                {
                    "title": "Verser doucement" if is_fr else "Pour gently",
                    "instruction": "Posez le filtre juste à la surface sans presser jusqu'au fond, puis versez délicatement."
                    if is_fr
                    else "Rest the mesh just at the surface without plunging to the bottom, then pour slowly.",
                    "duration_s": None,
                },
            ],
            "equipment_needed": ["Cafetière à piston", "Balance"],
            "recommended_params": {"dose_g": 30, "water_g": 500, "ratio": "1:16.7"},
            "tips": "Ne pas appuyer le piston jusqu'en bas laisse les particules fines au fond de la carafe."
            if is_fr
            else "Not plunging all the way keeps fine silt undisturbed at the bottom.",
            "alternatives": "Divisez par 2 (15 g / 250 g) pour une tasse solo."
            if is_fr
            else "Halve to 15 g / 250 g for a single mug.",
        },
        {
            "id": "builtin-kalita",
            "title_fr": "Filtre à fond plat (Kalita / Origami)",
            "title_en": "Flat-Bottom Pour-Over (Kalita)",
            "category": "filter_other",
            "difficulty": "intermediate",
            "desc_fr": "Une extraction très douce et homogène grâce au lit de café à fond plat.",
            "desc_en": "Sweet, forgiving extraction thanks to an even flat coffee bed.",
            "ingredients": [
                {"name": "Café moulu moyen" if is_fr else "Medium coffee", "amount": "15 g"},
                {"name": "Eau (~93°C)" if is_fr else "Water (~93°C)", "amount": "240 g"},
            ],
            "steps": [
                {
                    "title": "Bloom" if is_fr else "Bloom",
                    "instruction": "Versez 45 g d'eau et laissez dégazer 40 secondes."
                    if is_fr
                    else "Pour 45 g water and bloom 40 seconds.",
                    "duration_s": 40,
                },
                {
                    "title": "Versements pulsés" if is_fr else "Pulse pours",
                    "instruction": "Complétez en 3 petits versements jusqu'à 240 g pour un lit parfaitement plat."
                    if is_fr
                    else "Finish in 3 gentle pulse pours up to 240 g for a level bed.",
                    "duration_s": 130,
                },
            ],
            "equipment_needed": ["Dripper fond plat + filtres", "Balance"],
            "recommended_params": {"dose_g": 15, "water_g": 240, "ratio": "1:16"},
            "tips": "Les filtres à fond plat pardonnent mieux les petites irrégularités de versement."
            if is_fr
            else "Flat-bottom brewers are forgiving and tend to emphasize rounded sweetness.",
            "alternatives": "Essayez 1:15 pour davantage de rondeur."
            if is_fr
            else "Try 1:15 for extra roundness.",
        },
    ]

    return [
        {
            "id": item["id"],
            "title": item["title_fr"] if is_fr else item["title_en"],
            "category": item["category"],
            "difficulty": item["difficulty"],
            "description": item["desc_fr"] if is_fr else item["desc_en"],
            "ingredients": item["ingredients"],
            "steps": item["steps"],
            "equipment_needed": item["equipment_needed"],
            "recommended_params": item["recommended_params"],
            "tips": item["tips"],
            "alternatives": item["alternatives"],
            "is_favorite": False,
            "is_builtin": True,
        }
        for item in raw
    ]
