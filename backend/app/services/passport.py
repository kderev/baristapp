"""Coffee Passport domain service: real-tasting stamps, blend origin parsing, achievements,
personal origin statistics (producing vs roasting), budget value-for-money link, and smart recommendations.
"""

from __future__ import annotations

import re
import unicodedata
from collections import Counter, defaultdict
from datetime import UTC, datetime
from statistics import mean
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.core.config import Settings
from app.models.ai import AIProviderConfig
from app.models.coffee import Coffee
from app.models.extraction import Extraction, TastingEvaluation
from app.services.ai_providers import extract_json_object
from app.services.ai_usage import optional_chat
from app.services.passport_atlas import ATLAS_BY_CODE, COFFEE_ORIGINS_ATLAS, CONTINENT_LABELS
from app.services.stats import compute_taste_profile


def _norm(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text.lower().strip())
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch))


# Precompute normalized alias lookup -> ISO-2 country code
_ALIAS_MAP: list[tuple[str, str]] = []
for _entry in COFFEE_ORIGINS_ATLAS:
    _code = _entry["code"]
    _candidates = {
        _norm(_code),
        _norm(_entry["fr"]["name"]),
        _norm(_entry["en"]["name"]),
        *(_norm(a) for a in _entry.get("aliases", [])),
    }
    for _alias in _candidates:
        if len(_alias) >= 2:
            _ALIAS_MAP.append((_alias, _code))
# Longest aliases first to avoid partial collisions
_ALIAS_MAP.sort(key=lambda x: -len(x[0]))


def parse_producing_country_codes(origin_country: str | None) -> list[str]:
    """Extract canonical ISO-2 producing country codes from a Coffee.origin_country field.

    - Supports single origins ("Éthiopie", "Ethiopia", "CO", "Colombia")
    - Supports explicit blends ("Éthiopie, Colombie", "Brazil / Guatemala", "Kenya + Rwanda")
    - NEVER invents or guesses origins for vague labels like "Blend", "Maison", or empty values.
    """
    if not origin_country or not origin_country.strip():
        return []

    raw_norm = _norm(origin_country)
    # Split on common separators used for blends
    tokens = [t.strip() for t in re.split(r"[,/;&+|]|\bet\b|\band\b", raw_norm) if t.strip()]
    matched: list[str] = []

    for tok in tokens:
        found_code: str | None = None
        # Exact match first
        for alias, code in _ALIAS_MAP:
            if tok == alias:
                found_code = code
                break
        # Word-boundary match for phrases like "ethiopie yirgacheffe" or "colombie huila"
        if found_code is None:
            for alias, code in _ALIAS_MAP:
                if len(alias) >= 4 and re.search(rf"\b{re.escape(alias)}\b", tok):
                    found_code = code
                    break
        if found_code and found_code not in matched:
            matched.append(found_code)

    return matched


def _ensure_utc(dt: datetime) -> datetime:
    return dt.replace(tzinfo=UTC) if dt.tzinfo is None else dt


def _classify_process(process_str: str | None) -> str | None:
    if not process_str:
        return None
    p = _norm(process_str)
    if "nature" in p or "natural" in p or "sec" in p or "dry" in p:
        return "natural"
    if "lave" in p or "washed" in p or "wet" in p:
        return "washed"
    if "honey" in p or "miel" in p or "pulped" in p:
        return "honey"
    if "anaerob" in p or "carbonic" in p or "ferment" in p:
        return "experimental"
    return "other"


def build_passport_summary(db: Session, user_id: str, *, locale: str) -> dict[str, Any]:
    first = func.min(Extraction.extracted_at)
    rows = db.execute(
        select(Coffee.origin_country, first)
        .join(Extraction, Extraction.coffee_id == Coffee.id)
        .where(Coffee.user_id == user_id, Extraction.user_id == user_id)
        .group_by(Coffee.origin_country).order_by(first)
    )
    seen: set[str] = set()
    latest = None
    for origin, at in rows:
        for code in parse_producing_country_codes(origin):
            if code in seen:
                continue
            seen.add(code)
            if latest is None or latest["discovered_at"] != _ensure_utc(at).isoformat():
                atlas = ATLAS_BY_CODE[code]
                latest = {"code": code, "country_name": atlas[locale]["name"],
                          "flag": atlas["flag"], "discovered_at": _ensure_utc(at).isoformat()}
    total = len(COFFEE_ORIGINS_ATLAS)
    return {"discovered_count": len(seen), "total_countries": total,
            "global_progress_pct": round(len(seen) * 100 / total, 1) if total else 0,
            "latest_discovery": latest}


def build_passport_overview(
    db: Session,
    user_id: str,
    *,
    locale: str = "fr",
) -> dict[str, Any]:
    """Compute the full Coffee Passport strictly from real tasted extractions (never purchases alone)."""
    is_fr = locale != "en"
    lang = "en" if locale == "en" else "fr"

    coffees = list(db.scalars(select(Coffee).where(Coffee.user_id == user_id)))
    coffee_by_id = {c.id: c for c in coffees}

    # Chronological order so the first real extraction sets first_tasted_at accurately
    extractions = list(
        db.scalars(
            select(Extraction)
            .options(selectinload(Extraction.tasting).selectinload(TastingEvaluation.aromas))
            .where(Extraction.user_id == user_id)
            .order_by(Extraction.extracted_at.asc())
        )
    )

    country_records: dict[str, dict[str, Any]] = {}
    discovery_timeline: list[dict[str, Any]] = []

    roaster_country_counts: Counter[str] = Counter()
    process_counts: Counter[str] = Counter()
    process_class_counts: Counter[str] = Counter()
    varietal_counts: Counter[str] = Counter()
    distinct_varietals: set[str] = set()

    for ex in extractions:
        if not ex.coffee_id or ex.coffee_id not in coffee_by_id:
            continue
        coffee = coffee_by_id[ex.coffee_id]

        if coffee.roaster_country and coffee.roaster_country.strip():
            roaster_country_counts[coffee.roaster_country.strip()] += 1
        if coffee.process and coffee.process.strip():
            process_counts[coffee.process.strip()] += 1
            p_cls = _classify_process(coffee.process)
            if p_cls:
                process_class_counts[p_cls] += 1
        if coffee.varietal and coffee.varietal.strip():
            for v in re.split(r"[,/&+]", coffee.varietal):
                cleaned_v = v.strip()
                if cleaned_v:
                    varietal_counts[cleaned_v] += 1
                    distinct_varietals.add(_norm(cleaned_v))

        codes = parse_producing_country_codes(coffee.origin_country)
        if not codes:
            continue

        ex_time = _ensure_utc(ex.extracted_at)
        rating = ex.tasting.overall_rating if ex.tasting else None
        cup_cost = ex.direct_cost if ex.direct_cost is not None else ex.estimated_cost

        for code in codes:
            atlas = ATLAS_BY_CODE[code]
            if code not in country_records:
                country_records[code] = {
                    "code": code,
                    "flag": atlas["flag"],
                    "name": atlas[lang]["name"],
                    "continent": atlas["continent"],
                    "stamp_motif": atlas["stamp_motif"],
                    "first_tasted_at": ex_time,
                    "first_coffee_id": coffee.id,
                    "first_coffee_name": coffee.name,
                    "extraction_count": 0,
                    "ratings": [],
                    "costs": [],
                    "coffee_ids": set(),
                    "coffees_tasted": {},
                }
                discovery_timeline.append(
                    {
                        "code": code,
                        "flag": atlas["flag"],
                        "country_name": atlas[lang]["name"],
                        "continent": atlas["continent"],
                        "discovered_at": ex_time.isoformat(),
                        "first_coffee_id": coffee.id,
                        "first_coffee_name": coffee.name,
                    }
                )

            rec = country_records[code]
            rec["extraction_count"] += 1
            rec["coffee_ids"].add(coffee.id)
            if rating is not None:
                rec["ratings"].append(float(rating))
            if cup_cost is not None:
                rec["costs"].append(float(cup_cost))
            if coffee.id not in rec["coffees_tasted"]:
                rec["coffees_tasted"][coffee.id] = {
                    "id": coffee.id,
                    "name": coffee.name,
                    "roaster": coffee.roaster,
                    "region": coffee.region,
                    "process": coffee.process,
                    "varietal": coffee.varietal,
                    "extractions": 0,
                    "ratings": [],
                }
            c_entry = rec["coffees_tasted"][coffee.id]
            c_entry["extractions"] += 1
            if rating is not None:
                c_entry["ratings"].append(float(rating))

    # Build interactive map dataset (all 25 producing countries)
    map_countries: list[dict[str, Any]] = []
    stamps: list[dict[str, Any]] = []

    for atlas in COFFEE_ORIGINS_ATLAS:
        code = atlas["code"]
        rec = country_records.get(code)
        tasted = rec is not None
        avg_r = round(mean(rec["ratings"]), 2) if (rec and rec["ratings"]) else None
        avg_c = round(mean(rec["costs"]), 2) if (rec and rec["costs"]) else None
        ext_count = rec["extraction_count"] if rec else 0
        coffees_count = len(rec["coffee_ids"]) if rec else 0

        map_countries.append(
            {
                "code": code,
                "name": atlas[lang]["name"],
                "flag": atlas["flag"],
                "continent": atlas["continent"],
                "continent_label": CONTINENT_LABELS[atlas["continent"]][lang],
                "lat": atlas["lat"],
                "lon": atlas["lon"],
                "status": "tasted" if tasted else "undiscovered",
                "extraction_count": ext_count,
                "coffees_count": coffees_count,
                "avg_rating": avg_r,
                "avg_cup_cost": avg_c,
                "first_tasted_at": rec["first_tasted_at"].isoformat() if rec else None,
            }
        )

        if rec is not None:
            stamps.append(
                {
                    "code": code,
                    "country_name": atlas[lang]["name"],
                    "flag": atlas["flag"],
                    "continent": atlas["continent"],
                    "stamp_motif": atlas["stamp_motif"],
                    "first_tasted_at": rec["first_tasted_at"].isoformat(),
                    "first_coffee_id": rec["first_coffee_id"],
                    "first_coffee_name": rec["first_coffee_name"],
                    "extraction_count": ext_count,
                    "coffees_count": coffees_count,
                    "avg_rating": avg_r,
                    "avg_cup_cost": avg_c,
                }
            )

    # Sort stamps newest first for passport display
    stamps.sort(key=lambda s: s["first_tasted_at"], reverse=True)
    discovery_timeline.sort(key=lambda d: d["discovered_at"], reverse=True)

    # Continent tallies
    discovered_by_continent: dict[str, int] = defaultdict(int)
    extractions_by_continent: Counter[str] = Counter()
    for code, rec in country_records.items():
        cont = ATLAS_BY_CODE[code]["continent"]
        discovered_by_continent[cont] += 1
        extractions_by_continent[cont] += rec["extraction_count"]

    discovered_count = len(country_records)
    total_countries = len(COFFEE_ORIGINS_ATLAS)
    global_progress_pct = round((discovered_count / total_countries) * 100.0, 1) if total_countries else 0.0

    # Achievements with explicit unlock criteria
    natural_cups = process_class_counts.get("natural", 0)
    washed_cups = process_class_counts.get("washed", 0)
    honey_cups = process_class_counts.get("honey", 0)
    varietal_count = len(distinct_varietals)

    def _ach(
        ach_id: str,
        title_fr: str,
        title_en: str,
        criteria_fr: str,
        criteria_en: str,
        current: int,
        target: int,
        icon: str,
    ) -> dict[str, Any]:
        unlocked = current >= target
        return {
            "id": ach_id,
            "title": title_fr if is_fr else title_en,
            "criteria": criteria_fr if is_fr else criteria_en,
            "current": current,
            "target": target,
            "progress_pct": min(100.0, round((current / target) * 100.0, 1)) if target > 0 else 100.0,
            "unlocked": unlocked,
            "icon": icon,
        }

    achievements = [
        _ach(
            "first_journey",
            "Premier voyage",
            "First Journey",
            "Déguster une première origine productrice (au moins 1 extraction).",
            "Taste your first coffee-producing origin (at least 1 logged extraction).",
            discovered_count,
            1,
            "compass",
        ),
        _ach(
            "explorer_5",
            "Explorateur",
            "Explorer",
            "Découvrir et déguster 5 pays producteurs différents.",
            "Discover and taste 5 distinct coffee-producing countries.",
            discovered_count,
            5,
            "map",
        ),
        _ach(
            "globetrotter_10",
            "Globe-trotter",
            "Globetrotter",
            "Découvrir et déguster 10 pays producteurs différents.",
            "Discover and taste 10 distinct coffee-producing countries.",
            discovered_count,
            10,
            "globe",
        ),
        _ach(
            "world_tour_20",
            "Tour du monde",
            "World Tour",
            "Découvrir et déguster 20 pays producteurs différents.",
            "Discover and taste 20 distinct coffee-producing countries.",
            discovered_count,
            20,
            "award",
        ),
        _ach(
            "african_explorer",
            "African Explorer",
            "African Explorer",
            "Déguster au moins 3 origines d'Afrique & Yémen.",
            "Taste at least 3 origins from Africa & Yemen.",
            discovered_by_continent["africa"],
            3,
            "sun",
        ),
        _ach(
            "latin_american_explorer",
            "Latin American Explorer",
            "Latin American Explorer",
            "Déguster au moins 4 origines d'Amérique latine & Caraïbes.",
            "Taste at least 4 origins from Latin America & Caribbean.",
            discovered_by_continent["latin_america"],
            4,
            "mountain",
        ),
        _ach(
            "asian_explorer",
            "Asian Explorer",
            "Asian Explorer",
            "Déguster au moins 2 origines d'Asie & Pacifique.",
            "Taste at least 2 origins from Asia & Pacific.",
            discovered_by_continent["asia_pacific"],
            2,
            "sparkles",
        ),
        _ach(
            "natural_lover",
            "Amateur de cafés naturels",
            "Natural Process Lover",
            "Enregistrer au moins 5 dégustations de cafés traités par voie naturelle.",
            "Log at least 5 tastings of natural-processed coffees.",
            natural_cups,
            5,
            "flame",
        ),
        _ach(
            "washed_lover",
            "Amateur de cafés lavés",
            "Washed Process Lover",
            "Enregistrer au moins 5 dégustations de cafés traités par voie lavée.",
            "Log at least 5 tastings of washed-processed coffees.",
            washed_cups,
            5,
            "droplet",
        ),
        _ach(
            "honey_explorer",
            "Curieux des cafés Honey",
            "Honey Process Explorer",
            "Enregistrer au moins 3 dégustations de cafés traités en Honey / Pulped Natural.",
            "Log at least 3 tastings of Honey or Pulped Natural coffees.",
            honey_cups,
            3,
            "hexagon",
        ),
        _ach(
            "varietal_explorer",
            "Explorateur des variétés",
            "Varietal Explorer",
            "Déguster au moins 5 variétés botaniques différentes (Bourbon, Caturra, SL28, Gesha…).",
            "Taste at least 5 distinct botanical varietals (Bourbon, Caturra, SL28, Gesha…).",
            varietal_count,
            5,
            "leaf",
        ),
    ]

    # Personal stats
    fav_continent_code = (
        extractions_by_continent.most_common(1)[0][0] if extractions_by_continent else None
    )
    fav_origin = (
        max(country_records.values(), key=lambda r: r["extraction_count"])
        if country_records
        else None
    )
    rated_origins = [r for r in country_records.values() if r["ratings"]]
    highest_rated_origin = (
        max(rated_origins, key=lambda r: (mean(r["ratings"]), len(r["ratings"])))
        if rated_origins
        else None
    )

    # Value-for-money by origin (interconnection with Coffee Budget!)
    origin_value_comparison = []
    for rec in country_records.values():
        if rec["ratings"] and rec["costs"]:
            avg_r = round(mean(rec["ratings"]), 2)
            avg_c = round(mean(rec["costs"]), 2)
            vfm = round(avg_r / avg_c, 2) if avg_c > 0 else None
            origin_value_comparison.append(
                {
                    "code": rec["code"],
                    "flag": rec["flag"],
                    "country_name": rec["name"],
                    "avg_rating": avg_r,
                    "avg_cup_cost": avg_c,
                    "value_score": vfm,
                    "extractions": rec["extraction_count"],
                }
            )
    origin_value_comparison.sort(key=lambda x: (-(x["value_score"] or 0), -x["avg_rating"]))

    return {
        "discovered_count": discovered_count,
        "total_countries": total_countries,
        "global_progress_pct": global_progress_pct,
        "latest_discovery": discovery_timeline[0] if discovery_timeline else None,
        "map_countries": map_countries,
        "stamps": stamps,
        "achievements": achievements,
        "unlocked_achievements_count": sum(1 for a in achievements if a["unlocked"]),
        "stats": {
            "favorite_continent": CONTINENT_LABELS[fav_continent_code][lang]
            if fav_continent_code
            else None,
            "favorite_origin": {
                "code": fav_origin["code"],
                "flag": fav_origin["flag"],
                "name": fav_origin["name"],
                "extractions": fav_origin["extraction_count"],
            }
            if fav_origin
            else None,
            "highest_rated_origin": {
                "code": highest_rated_origin["code"],
                "flag": highest_rated_origin["flag"],
                "name": highest_rated_origin["name"],
                "avg_rating": round(mean(highest_rated_origin["ratings"]), 2),
                "rated_count": len(highest_rated_origin["ratings"]),
            }
            if highest_rated_origin
            else None,
            "top_varietals": [{"name": k, "count": v} for k, v in varietal_counts.most_common(6)],
            "top_processes": [{"name": k, "count": v} for k, v in process_counts.most_common(6)],
            "roaster_countries": [
                {"country": k, "extractions": v} for k, v in roaster_country_counts.most_common(10)
            ],
            "producing_countries_count": discovered_count,
            "roaster_countries_count": len(roaster_country_counts),
            "discovery_timeline": discovery_timeline,
            "origin_value_comparison": origin_value_comparison,
        },
    }


def get_passport_country_detail(
    db: Session,
    user_id: str,
    code: str,
    *,
    locale: str = "fr",
) -> dict[str, Any] | None:
    """Return the full documented profile of a producing country plus the user's tasted coffees from it."""
    upper_code = code.strip().upper()
    atlas = ATLAS_BY_CODE.get(upper_code)
    if atlas is None:
        return None
    lang = "en" if locale == "en" else "fr"

    coffees = list(db.scalars(select(Coffee).where(Coffee.user_id == user_id)))
    matching_coffee_ids = {
        c.id for c in coffees if upper_code in parse_producing_country_codes(c.origin_country)
    }
    coffee_by_id = {c.id: c for c in coffees if c.id in matching_coffee_ids}

    tasted_coffees_map: dict[str, dict[str, Any]] = {}
    all_ratings: list[float] = []
    first_tasted_at: datetime | None = None
    total_extractions = 0

    if matching_coffee_ids:
        exts = list(
            db.scalars(
                select(Extraction)
                .options(selectinload(Extraction.tasting))
                .where(
                    Extraction.user_id == user_id,
                    Extraction.coffee_id.in_(matching_coffee_ids),
                )
                .order_by(Extraction.extracted_at.asc())
            )
        )
        for ex in exts:
            if not ex.coffee_id or ex.coffee_id not in coffee_by_id:
                continue
            total_extractions += 1
            ex_dt = _ensure_utc(ex.extracted_at)
            if first_tasted_at is None:
                first_tasted_at = ex_dt
            c = coffee_by_id[ex.coffee_id]
            entry = tasted_coffees_map.setdefault(
                c.id,
                {
                    "id": c.id,
                    "name": c.name,
                    "roaster": c.roaster,
                    "region": c.region,
                    "varietal": c.varietal,
                    "process": c.process,
                    "extractions": 0,
                    "ratings": [],
                },
            )
            entry["extractions"] += 1
            if ex.tasting and ex.tasting.overall_rating is not None:
                r = float(ex.tasting.overall_rating)
                entry["ratings"].append(r)
                all_ratings.append(r)

    tasted_coffees = [
        {
            "id": v["id"],
            "name": v["name"],
            "roaster": v["roaster"],
            "region": v["region"],
            "varietal": v["varietal"],
            "process": v["process"],
            "extractions": v["extractions"],
            "avg_rating": round(mean(v["ratings"]), 2) if v["ratings"] else None,
        }
        for v in tasted_coffees_map.values()
    ]
    tasted_coffees.sort(key=lambda x: -x["extractions"])

    content = atlas[lang]
    return {
        "code": upper_code,
        "flag": atlas["flag"],
        "name": content["name"],
        "continent": atlas["continent"],
        "continent_label": CONTINENT_LABELS[atlas["continent"]][lang],
        "lat": atlas["lat"],
        "lon": atlas["lon"],
        "stamp_motif": atlas["stamp_motif"],
        "culture": content["culture"],
        "history": content["history"],
        "regions": content["regions"],
        "varietals": content["varietals"],
        "altitude": content["altitude"],
        "processes": content["processes"],
        "aromatic_tendencies": content["aromatic_tendencies"],
        "terroir": content["terroir"],
        "harvest": content["harvest"],
        "sources": content["sources"],
        "tasted": total_extractions > 0,
        "extraction_count": total_extractions,
        "avg_rating": round(mean(all_ratings), 2) if all_ratings else None,
        "first_tasted_at": first_tasted_at.isoformat() if first_tasted_at else None,
        "tasted_coffees": tasted_coffees,
    }


def build_passport_recommendations(
    db: Session,
    user_id: str,
    *,
    locale: str = "fr",
    use_ai: bool = False,
    settings: Settings | None = None,
) -> dict[str, Any]:
    """Recommend undiscovered coffee origins based on real taste profile, with optional AI reasoning.

    Strictly NEVER invents commercial roasters, branded products, or prices.
    """
    is_fr = locale != "en"
    lang = "en" if locale == "en" else "fr"

    overview = build_passport_overview(db, user_id, locale=locale)
    discovered_codes = {s["code"] for s in overview["stamps"]}
    taste = compute_taste_profile(db, user_id)

    liked_aromas = {a["category"] for a in taste["preferred_aromas"]} | set(
        taste["declared_aroma_preferences"]
    )
    top_processes = {
        _classify_process(p["name"]) for p in overview["stats"]["top_processes"] if p.get("name")
    }
    top_varietals = {_norm(v["name"]) for v in overview["stats"]["top_varietals"]}

    candidates: list[tuple[int, dict[str, Any], list[str]]] = []
    for atlas in COFFEE_ORIGINS_ATLAS:
        if atlas["code"] in discovered_codes:
            continue
        score = 0
        reasons: list[str] = []

        aroma_hits = [a for a in atlas.get("aroma_families", []) if a in liked_aromas]
        if aroma_hits:
            score += len(aroma_hits) * 3
            reasons.append(
                f"Tendances aromatiques alignées avec votre profil ({', '.join(aroma_hits)})."
                if is_fr
                else f"Aromatic tendencies align with your taste profile ({', '.join(aroma_hits)})."
            )

        atlas_proc_classes = {
            _classify_process(p) for p in atlas.get("typical_processes", [])
        }
        proc_hits = [p for p in atlas_proc_classes if p and p in top_processes]
        if proc_hits:
            score += len(proc_hits) * 2
            reasons.append(
                "Propose des méthodes de traitement que vous appréciez déjà."
                if is_fr
                else "Features processing methods you already enjoy."
            )

        atlas_vars = {_norm(v) for v in atlas[lang]["varietals"]}
        var_hits = [v for v in top_varietals if any(v in av for av in atlas_vars)]
        if var_hits:
            score += 2
            reasons.append(
                f"Cultive des variétés proches de vos dégustations ({', '.join(var_hits[:2])})."
                if is_fr
                else f"Grows varietals related to your favorites ({', '.join(var_hits[:2])})."
            )

        if not reasons:
            reasons.append(
                "Origine emblématique encore absente de votre passeport pour élargir vos repères de terroir."
                if is_fr
                else "Iconic origin not yet stamped in your passport to broaden your terroir reference."
            )

        candidates.append((score, atlas, reasons))

    candidates.sort(key=lambda x: (-x[0], x[1]["code"]))
    top_recs = candidates[:4]

    recommendations = [
        {
            "code": atlas["code"],
            "flag": atlas["flag"],
            "country_name": atlas[lang]["name"],
            "continent_label": CONTINENT_LABELS[atlas["continent"]][lang],
            "regions": atlas[lang]["regions"][:3],
            "processes": atlas[lang]["processes"][:3],
            "aromatic_tendencies": atlas[lang]["aromatic_tendencies"],
            "why": " ".join(reasons),
            "source": "deterministic",
        }
        for _score, atlas, reasons in top_recs
    ]

    ai_used = False
    ai_note: str | None = None

    if use_ai and settings is not None and recommendations:
        cfg = db.scalar(select(AIProviderConfig).where(AIProviderConfig.user_id == user_id))
        if cfg and cfg.enabled and cfg.provider != "none":

            sys_prompt = (
                "You are BaristApp's Coffee Passport origin curator. "
                + ("Réponds en français." if is_fr else "Reply in English.")
                + " Explain why each suggested undiscovered coffee-producing country fits the user's real taste profile. "
                "STRICT RULES: Never invent commercial roasters, shop names, branded products, or prices. "
                "Frame flavor notes strictly as tendencies. Return JSON: {\"explanations\": {\"CODE\": \"short tailored explanation\"}}."
            )
            user_payload = {
                "discovered_countries": list(discovered_codes),
                "preferred_aromas": list(liked_aromas),
                "top_processes": [p["name"] for p in overview["stats"]["top_processes"][:4]],
                "top_varietals": [v["name"] for v in overview["stats"]["top_varietals"][:4]],
                "suggested_origins": [
                    {"code": r["code"], "name": r["country_name"], "regions": r["regions"]}
                    for r in recommendations
                ],
            }
            res = optional_chat(
                db, cfg, settings, sys_prompt, user_payload, public_keys={"suggested_origins"},
                temperature=0.3, max_tokens=450, timeout_s=20.0,
            )
            if res is not None:
                parsed = extract_json_object(res.content)
                explanations = parsed.get("explanations", {}) if isinstance(parsed, dict) else {}
                if isinstance(explanations, dict) and explanations:
                    for rec in recommendations:
                        if isinstance(explanations.get(rec["code"]), str) and explanations[rec["code"]].strip():
                            rec["why"] = explanations[rec["code"]].strip()
                            rec["source"] = f"ai:{res.provider}"
                            ai_used = True
                            ai_note = f"{res.provider} ({res.model})"

    return {
        "discovered_count": len(discovered_codes),
        "based_on_rated_extractions": taste["sample_size"],
        "ai_used": ai_used,
        "ai_provider": ai_note,
        "disclaimer": (
            "Recommandations d'origines et de terroirs génériques : aucun torréfacteur, produit commercial ou prix n'est inventé."
            if is_fr
            else "Generic origin and terroir recommendations: no commercial roasters, branded coffees, or prices are invented."
        ),
        "recommendations": recommendations,
    }
