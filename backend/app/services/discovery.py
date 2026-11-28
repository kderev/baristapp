"""Transparent Coffee Discovery engine grounded in user's taste profile.

Strictly distinguishes generic origin/process recommendations from verified commercial products:
NEVER fabricates roasters, prices, stock availability, or purchase links.
"""

from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session

from app.services.stats import compute_taste_profile

ORIGIN_PROFILES: list[dict[str, Any]] = [
    {
        "id": "ethiopia-yirgacheffe-washed",
        "origin_country": "Éthiopie",
        "origin_country_en": "Ethiopia",
        "region": "Yirgacheffe / Gedeb",
        "varietal": "Heirloom / 74110",
        "process": "Washed",
        "roast_level": "light_medium",
        "aroma_families": ["citrus", "floral", "stone_fruits"],
        "notes_fr": ["Bergamote", "Citron", "Jasmin", "Pêche blanche"],
        "notes_en": ["Bergamot", "Lemon", "Jasmine", "White peach"],
        "style": "bright_aromatic",
    },
    {
        "id": "kenya-nyeri-washed",
        "origin_country": "Kenya",
        "origin_country_en": "Kenya",
        "region": "Nyeri / Kirinyaga",
        "varietal": "SL28 / SL34",
        "process": "Washed",
        "roast_level": "light_medium",
        "aroma_families": ["citrus", "red_fruits"],
        "notes_fr": ["Pamplemousse", "Cassis", "Groseille"],
        "notes_en": ["Grapefruit", "Blackcurrant", "Redcurrant"],
        "style": "bright_aromatic",
    },
    {
        "id": "colombia-huila-pink-bourbon",
        "origin_country": "Colombie",
        "origin_country_en": "Colombia",
        "region": "Huila",
        "varietal": "Pink Bourbon",
        "process": "Washed / Honey",
        "roast_level": "light_medium",
        "aroma_families": ["citrus", "tropical_fruits", "caramel", "floral"],
        "notes_fr": ["Mandarine", "Mangue", "Miel", "Fleur d'oranger"],
        "notes_en": ["Mandarin", "Mango", "Honey", "Orange blossom"],
        "style": "balanced_fruity",
    },
    {
        "id": "costa-rica-tarrazu-honey",
        "origin_country": "Costa Rica",
        "origin_country_en": "Costa Rica",
        "region": "Tarrazú",
        "varietal": "Caturra / Catuai",
        "process": "Yellow / Red Honey",
        "roast_level": "medium",
        "aroma_families": ["caramel", "stone_fruits", "nutty"],
        "notes_fr": ["Abricot", "Caramel", "Amande douce"],
        "notes_en": ["Apricot", "Caramel", "Sweet almond"],
        "style": "sweet_balanced",
    },
    {
        "id": "ethiopia-guji-natural",
        "origin_country": "Éthiopie",
        "origin_country_en": "Ethiopia",
        "region": "Guji / Sidama",
        "varietal": "Heirloom",
        "process": "Natural",
        "roast_level": "light_medium",
        "aroma_families": ["red_fruits", "tropical_fruits", "fermented"],
        "notes_fr": ["Fraise mûre", "Myrtille", "Fruit de la passion"],
        "notes_en": ["Ripe strawberry", "Blueberry", "Passionfruit"],
        "style": "expressive_natural",
    },
    {
        "id": "guatemala-huehuetenango-washed",
        "origin_country": "Guatemala",
        "origin_country_en": "Guatemala",
        "region": "Huehuetenango",
        "varietal": "Bourbon / Caturra",
        "process": "Washed",
        "roast_level": "medium",
        "aroma_families": ["chocolate", "caramel", "citrus"],
        "notes_fr": ["Chocolat au lait", "Orange douce", "Sucre brun"],
        "notes_en": ["Milk chocolate", "Sweet orange", "Brown sugar"],
        "style": "sweet_balanced",
    },
    {
        "id": "brazil-mogiana-natural",
        "origin_country": "Brésil",
        "origin_country_en": "Brazil",
        "region": "Mogiana / Sul de Minas",
        "varietal": "Yellow Bourbon",
        "process": "Natural / Pulped Natural",
        "roast_level": "medium",
        "aroma_families": ["chocolate", "nutty", "caramel"],
        "notes_fr": ["Noisette", "Praliné", "Cacao"],
        "notes_en": ["Hazelnut", "Praline", "Cocoa"],
        "style": "comfort_chocolate",
    },
    {
        "id": "rwanda-nyamasheke-washed",
        "origin_country": "Rwanda",
        "origin_country_en": "Rwanda",
        "region": "Nyamasheke / Lac Kivu",
        "varietal": "Red Bourbon",
        "process": "Washed",
        "roast_level": "light_medium",
        "aroma_families": ["vegetal", "spices", "stone_fruits", "citrus"],
        "notes_fr": ["Thé noir", "Prune", "Mandarine", "Épices douces"],
        "notes_en": ["Black tea", "Plum", "Mandarin", "Sweet spice"],
        "style": "complex_tea_like",
    },
]


def build_coffee_discovery(
    db: Session,
    user_id: str,
    *,
    mode: str = "match",
    locale: str = "fr",
) -> dict[str, Any]:
    """Generate generic specialty coffee origin/process discovery recommendations."""
    is_fr = locale != "en"
    taste = compute_taste_profile(db, user_id)

    liked_aromas = {a["category"] for a in taste["preferred_aromas"]} | set(
        taste["declared_aroma_preferences"]
    )
    liked_roasts = {r["label"] for r in taste["preferred_roasts"]} | set(
        taste["declared_roast_preferences"]
    )
    liked_origins = {o["label"].lower() for o in taste["preferred_origins"]}

    scored: list[tuple[int, dict[str, Any], list[str]]] = []
    for item in ORIGIN_PROFILES:
        aroma_hits = [a for a in item["aroma_families"] if a in liked_aromas]
        roast_hit = item["roast_level"] in liked_roasts
        already_frequent_origin = (
            item["origin_country"].lower() in liked_origins
            or item["origin_country_en"].lower() in liked_origins
        )

        if mode == "explore":
            # Reward profiles outside the user's usual habits while staying approachable
            score = (
                (0 if already_frequent_origin else 3)
                + (0 if aroma_hits else 2)
                + (1 if not roast_hit else 0)
            )
            reasons = (
                [
                    "Hors de vos origines habituelles pour élargir votre palette."
                    if is_fr
                    else "Outside your usual origins to broaden your palate."
                ]
                if not already_frequent_origin
                else [
                    "Même pays mais profil de traitement/arômes différent à explorer."
                    if is_fr
                    else "Different processing/flavor angle to explore."
                ]
            )
        else:
            score = (
                len(aroma_hits) * 3
                + (2 if roast_hit else 0)
                + (1 if already_frequent_origin else 0)
            )
            reasons = []
            if aroma_hits:
                reasons.append(
                    f"Correspond à vos familles aromatiques appréciées ({', '.join(aroma_hits)})."
                    if is_fr
                    else f"Matches your preferred aroma families ({', '.join(aroma_hits)})."
                )
            if roast_hit:
                reasons.append(
                    "Correspond à votre niveau de torréfaction préféré."
                    if is_fr
                    else "Matches your preferred roast level."
                )
            if not reasons:
                reasons.append(
                    "Point d'entrée polyvalent recommandé en attendant davantage d'extractions notées."
                    if is_fr
                    else "Versatile specialty-coffee starting point while you log more rated extractions."
                )

        scored.append((score, item, reasons))

    scored.sort(key=lambda x: -x[0])

    recommendations = []
    for _score, item, reasons in scored[:5]:
        origin_name = item["origin_country"] if is_fr else item["origin_country_en"]
        recommendations.append(
            {
                "id": item["id"],
                "recommendation_kind": "generic_origin_profile",
                "title": f"{origin_name} — {item['region']} ({item['process']})",
                "origin_country": origin_name,
                "region": item["region"],
                "varietal": item["varietal"],
                "process": item["process"],
                "roast_level": item["roast_level"],
                "aroma_families": item["aroma_families"],
                "typical_notes": item["notes_fr"] if is_fr else item["notes_en"],
                "why": " ".join(reasons),
            }
        )

    return {
        "mode": mode,
        "based_on_rated_extractions": taste["sample_size"],
        "disclaimer": (
            "Recommandations génériques de profils de grains (origines, variétés, procédés) : aucun torréfacteur, prix ou lien commercial n'est inventé."
            if is_fr
            else "Generic bean profile recommendations (origins, varietals, processes): no commercial roaster, price, or store link is invented."
        ),
        "recommendations": recommendations,
    }
