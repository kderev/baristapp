"""Coffee Academy Curriculum Aggregator — 6 Levels (40 lessons), 6 Final Exams, 6 Hands-On Missions,
plus defect-to-lesson matcher and Passport origin cross-linking.
"""

from __future__ import annotations

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.extraction import Extraction
from app.services.academy_curriculum_l1_l3 import LEVELS_1_TO_3_LESSONS
from app.services.academy_curriculum_l4_l6 import (
    ACADEMY_EXERCISES,
    ACADEMY_LEVEL_EXAMS,
    LEVELS_4_TO_6_LESSONS,
)

ACADEMY_LEVELS: list[dict[str, Any]] = [
    {
        "level": 1,
        "slug": "fundamentals",
        "fr": {
            "title": "Niveau 1 — Les fondamentaux",
            "subtitle": "Histoire, botanique, terroirs, traitements, torréfaction, fraîcheur et arômes.",
        },
        "en": {
            "title": "Level 1 — Fundamentals",
            "subtitle": "History, botany, terroir, processing, roasting, freshness, and aromas.",
        },
    },
    {
        "level": 2,
        "slug": "espresso",
        "fr": {
            "title": "Niveau 2 — L'espresso",
            "subtitle": "Machine, moulin, mouture, ratio, pression, galette, channeling et dial-in.",
        },
        "en": {
            "title": "Level 2 — Espresso",
            "subtitle": "Machine, grinder, grind size, ratio, pressure, puck prep, channeling, and dial-in.",
        },
    },
    {
        "level": 3,
        "slug": "milk-drinks",
        "fr": {
            "title": "Niveau 3 — Les boissons lactées",
            "subtitle": "Science du lait, alternatives végétales, micro-mousse, classiques et latte art.",
        },
        "en": {
            "title": "Level 3 — Milk Drinks",
            "subtitle": "Milk science, plant alternatives, microfoam, classic drinks, and latte art.",
        },
    },
    {
        "level": 4,
        "slug": "filter-methods",
        "fr": {
            "title": "Niveau 4 — Les méthodes douces",
            "subtitle": "V60, Chemex, AeroPress, French Press, Moka, Cold Brew et variables d'extraction.",
        },
        "en": {
            "title": "Level 4 — Filter & Immersion Methods",
            "subtitle": "V60, Chemex, AeroPress, French Press, Moka, Cold Brew, and brew variables.",
        },
    },
    {
        "level": 5,
        "slug": "coffee-science",
        "fr": {
            "title": "Niveau 5 — Science du café",
            "subtitle": "Solubilité, TDS & EY%, chimie de l'eau, science de torréfaction, cupping et défauts.",
        },
        "en": {
            "title": "Level 5 — Coffee Science",
            "subtitle": "Solubility, TDS & EY%, water chemistry, roast science, cupping, and defects.",
        },
    },
    {
        "level": 6,
        "slug": "advanced-home-barista",
        "fr": {
            "title": "Niveau 6 — Home Barista avancé",
            "subtitle": "Workflow, turbo shots, expérimentation contrôlée, entretien, données et palais.",
        },
        "en": {
            "title": "Level 6 — Advanced Home Barista",
            "subtitle": "Workflow, turbo shots, controlled experiments, maintenance, analytics, and palate.",
        },
    },
]

ACADEMY_LESSONS: list[dict[str, Any]] = [*LEVELS_1_TO_3_LESSONS, *LEVELS_4_TO_6_LESSONS]
LESSONS_BY_SLUG: dict[str, dict[str, Any]] = {item["slug"]: item for item in ACADEMY_LESSONS}
EXERCISES_BY_ID: dict[str, dict[str, Any]] = {ex["id"]: ex for ex in ACADEMY_EXERCISES}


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
        hits = [tag for tag in lesson.get("defect_tags", []) if tag in defect_counts]
        if hits:
            matched.append({"slug": lesson["slug"], "reason_defect": hits[0]})
    return matched[:4]


__all__ = [
    "ACADEMY_EXERCISES",
    "ACADEMY_LESSONS",
    "ACADEMY_LEVELS",
    "ACADEMY_LEVEL_EXAMS",
    "EXERCISES_BY_ID",
    "LESSONS_BY_SLUG",
    "get_recommended_lesson_slugs_for_user",
]
