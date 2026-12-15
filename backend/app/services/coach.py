"""Barista Coach service grounded in real persisted user data with full AI-free fallback."""

from __future__ import annotations

import json
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.coffee import Coffee
from app.models.equipment import Grinder, Machine
from app.models.extraction import Extraction, TastingEvaluation
from app.models.user import User, UserProfile
from app.services.recommendations import recommend_for_extraction


def build_user_coffee_context(
    db: Session,
    user: User,
    coffee_id: str | None = None,
) -> dict[str, Any]:
    """Collect a compact, truthful snapshot of the user's real equipment, coffees, and recent shots."""
    profile = db.get(UserProfile, user.id)
    machines = list(
        db.scalars(
            select(Machine).where(Machine.user_id == user.id, Machine.is_archived.is_(False))
        )
    )
    grinders = list(
        db.scalars(
            select(Grinder).where(Grinder.user_id == user.id, Grinder.is_archived.is_(False))
        )
    )
    coffees = list(
        db.scalars(
            select(Coffee)
            .where(Coffee.user_id == user.id)
            .order_by(Coffee.updated_at.desc())
            .limit(8)
        )
    )
    ext_stmt = (
        select(Extraction)
        .options(selectinload(Extraction.tasting).selectinload(TastingEvaluation.aromas))
        .where(Extraction.user_id == user.id)
        .order_by(Extraction.extracted_at.desc(), Extraction.created_at.desc(), Extraction.id.desc())
        .limit(8)
    )
    if coffee_id:
        ext_stmt = (
            select(Extraction)
            .options(selectinload(Extraction.tasting).selectinload(TastingEvaluation.aromas))
            .where(Extraction.user_id == user.id, Extraction.coffee_id == coffee_id)
            .order_by(Extraction.extracted_at.desc(), Extraction.created_at.desc(), Extraction.id.desc())
            .limit(8)
        )
    extractions = list(db.scalars(ext_stmt))

    return {
        "profile": {
            "experience_level": profile.experience_level if profile else "beginner",
            "aroma_preferences": profile.aroma_preferences if profile else [],
            "preferred_roast_levels": profile.preferred_roast_levels if profile else [],
            "locale": profile.locale if profile else "fr",
        },
        "machines": [
            {
                "name": m.display_label,
                "portafilter_mm": m.portafilter_diameter_mm,
                "temperature_options": m.temperature_options,
                "has_preinfusion": m.has_preinfusion,
            }
            for m in machines
        ],
        "grinders": [
            {
                "name": g.display_label,
                "type": g.grinder_type,
                "unit": g.adjustment_unit,
                "burr_type": g.burr_type,
            }
            for g in grinders
        ],
        "coffees": [
            {
                "name": c.name,
                "roaster": c.roaster,
                "origin": c.origin_country,
                "process": c.process,
                "roast_level": c.roast_level,
                "status": c.status,
                "notes": c.advertised_notes,
            }
            for c in coffees
        ],
        "recent_extractions": [
            {
                "date": e.extracted_at.strftime("%Y-%m-%d %H:%M"),
                "coffee": e.coffee_name_snapshot,
                "grinder": e.grinder_name_snapshot,
                "grind_setting": e.grind_setting,
                "unit": e.grinder_unit_snapshot,
                "dose_g": e.dose_g,
                "yield_g": e.yield_g,
                "duration_s": e.duration_s,
                "ratio": e.brew_ratio,
                "rating": e.tasting.overall_rating if e.tasting else None,
                "acidity_quality": e.tasting.acidity_quality if e.tasting else None,
                "bitterness_quality": e.tasting.bitterness_quality if e.tasting else None,
                "mouthfeel": e.tasting.mouthfeel if e.tasting else None,
            }
            for e in extractions
        ],
    }


def build_coach_system_prompt(locale: str, context: dict[str, Any] | None) -> str:
    lang_instruction = (
        "Réponds en français clair, chaleureux et précis."
        if locale != "en"
        else "Reply in clear, warm, and precise English."
    )
    rules = (
        "You are BaristApp Coach, a specialty coffee expert assistant.\n"
        f"{lang_instruction}\n"
        "Strict domain rules:\n"
        "- NEVER treat 1:2 ratio or 25-30s as an absolute universal rule.\n"
        "- NEVER invent extraction yield (EY%) without a real TDS measurement.\n"
        "- NEVER invent machine/grinder specs or compare grind numbers across different grinders.\n"
        "- Recommend changing ONLY ONE variable at a time.\n"
        "- Structure your answer clearly distinguishing: Observed Facts, Hypotheses, Missing Info (if any), Concrete Recommendation, and Expected Result.\n"
        "- Never pretend to execute commands or mutate user data automatically."
    )
    if context is not None:
        rules += f"\n\nReal persisted user data (JSON):\n{json.dumps(context, ensure_ascii=False)}"
    else:
        rules += "\n\nUser chose not to share profile context for this question."
    return rules


def build_deterministic_coach_reply(
    db: Session,
    user: User,
    question: str,
    coffee_id: str | None = None,
) -> tuple[str, dict[str, Any]]:
    """Provide a genuinely useful, structured response even when external AI is disabled."""
    profile = db.get(UserProfile, user.id)
    locale = profile.locale if profile else "fr"
    is_fr = locale != "en"

    q_lower = question.lower()
    ext_stmt = (
        select(Extraction)
        .options(selectinload(Extraction.tasting).selectinload(TastingEvaluation.aromas))
        .where(Extraction.user_id == user.id)
        .order_by(Extraction.extracted_at.desc(), Extraction.created_at.desc(), Extraction.id.desc())
        .limit(1)
    )
    if coffee_id:
        ext_stmt = ext_stmt.where(Extraction.coffee_id == coffee_id)
    last_ext = db.scalar(ext_stmt)

    # Knowledge answers for general coffee questions when no AI provider is configured
    if any(k in q_lower for k in ("lavé", "washed", "nature", "natural", "procédé", "process")):
        text = (
            "**Faits généraux café de spécialité (mode sans IA)**\n"
            "- **Lavé (Washed)** : la pulpe est retirée avant séchage. Profil souvent plus propre, acidité vive (agrumes, floral) et grande clarté.\n"
            "- **Nature (Natural)** : la cerise entière sèche avec le grain. Profil souvent plus sucré, corps plus rond et notes de fruits mûrs ou fermentés.\n\n"
            "**Conseil pratique** : un café nature s'extrait souvent un peu plus facilement qu'un lavé de même torréfaction ; commencez avec une mouture légèrement plus ouverte si vous constatez de l'astringence."
            if is_fr
            else "**Specialty coffee reference (AI-free mode)**\n"
            "- **Washed**: fruit pulp removed before drying — tends to yield higher clarity, bright citrus/floral acidity, and a cleaner finish.\n"
            "- **Natural**: dried inside the whole cherry — tends to yield heavier body, jammy fruit sweetness, and sometimes winey notes.\n\n"
            "**Practical tip**: naturals can extract a bit faster than washed lots of similar roast; watch for astringency and adjust one variable at a time."
        )
        return text, {"mode": "deterministic_knowledge"}

    if last_ext is None:
        text = (
            "**Mode Coach déterministe (sans fournisseur IA configuré)**\n\n"
            "- **Faits observés** : aucune extraction n'est encore enregistrée dans votre journal.\n"
            "- **Informations manquantes** : dose, poids en tasse, durée, réglage de mouture et perception gustative.\n"
            "- **Prochaine étape concrète** : enregistrez votre première extraction avec une évaluation gustative rapide, puis revenez me demander un ajustement précis (ou activez un fournisseur IA optionnel dans *Paramètres*)."
            if is_fr
            else "**Deterministic Coach mode (no external AI provider enabled)**\n\n"
            "- **Observed facts**: no extractions are logged in your journal yet.\n"
            "- **Missing info**: dose, yield, brew time, grind setting, and tasting notes.\n"
            "- **Concrete next step**: log your first extraction with a quick tasting rating and ask again for a tailored single-variable adjustment (or configure an optional AI provider in *Settings*)."
        )
        return text, {"mode": "deterministic_empty"}

    rec = recommend_for_extraction(db, user.id, last_ext, profile=profile, locale=locale)

    if is_fr:
        lines = [
            "**Coach déterministe (sans IA externe — fondé sur votre dernière extraction réelle)**",
            "",
            f"- **Faits observés** : {rec.observed}",
            f"- **Hypothèse** : {rec.why}",
            f"- **Recommandation (1 variable)** : {rec.action}",
            f"- **Paramètres à garder constants** : {', '.join(rec.keep_constant)}",
            f"- **Résultat attendu** : {rec.expected_result}",
            f"- **Comment évaluer** : {rec.how_to_evaluate}",
        ]
        if rec.missing_info:
            lines.append(f"- **Informations manquantes** : {', '.join(rec.missing_info)}")
    else:
        lines = [
            "**Deterministic Coach (AI-free — grounded in your latest logged extraction)**",
            "",
            f"- **Observed facts**: {rec.observed}",
            f"- **Hypothesis**: {rec.why}",
            f"- **Recommendation (1 variable)**: {rec.action}",
            f"- **Keep constant**: {', '.join(rec.keep_constant)}",
            f"- **Expected result**: {rec.expected_result}",
            f"- **How to evaluate**: {rec.how_to_evaluate}",
        ]
        if rec.missing_info:
            lines.append(f"- **Missing info**: {', '.join(rec.missing_info)}")

    if rec.context_note:
        lines.insert(3, f"- {rec.context_note}")
    if rec.next_target and rec.next_target not in rec.action:
        label = "Cible" if is_fr else "Target"
        lines.append(f"- **{label}** {rec.next_target}")

    return "\n".join(lines), {"mode": "deterministic_rules", "recommendation": rec.model_dump()}
