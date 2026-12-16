"""Coffee Academy domain service: gamification (XP, ranks, badges, optional weekly goal),
SM-2 spaced repetition review queue, level final exams & internal completion certificates,
connected hands-on extraction missions, and equipment-aware AI/deterministic pedagogical coach.
"""

from __future__ import annotations

import hashlib
from datetime import UTC, datetime, timedelta
from statistics import mean
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.core.config import Settings
from app.models.ai import AIProviderConfig
from app.models.equipment import Grinder, Machine
from app.models.extraction import Extraction
from app.models.progression import (
    AcademyExerciseSession,
    AcademyLevelExam,
    AcademyProgress,
    AcademyUserSettings,
)
from app.models.user import User, UserProfile
from app.services.academy_content import (
    ACADEMY_EXERCISES,
    ACADEMY_LESSONS,
    ACADEMY_LEVEL_EXAMS,
    ACADEMY_LEVELS,
    EXERCISES_BY_ID,
    LESSONS_BY_SLUG,
    get_recommended_lesson_slugs_for_user,
)
from app.services.ai_usage import optional_chat
from app.services.passport import build_passport_overview
from app.services.passport_atlas import ATLAS_BY_CODE

ACADEMY_RANKS: list[dict[str, Any]] = [
    {"rank": 1, "min_xp": 0, "fr": "Apprenti Barista", "en": "Barista Apprentice"},
    {"rank": 2, "min_xp": 150, "fr": "Explorateur du Grain", "en": "Bean Explorer"},
    {"rank": 3, "min_xp": 400, "fr": "Home Barista", "en": "Home Barista"},
    {"rank": 4, "min_xp": 800, "fr": "Spécialiste Extraction", "en": "Extraction Specialist"},
    {"rank": 5, "min_xp": 1350, "fr": "Analyste Sensoriel", "en": "Sensory Analyst"},
    {"rank": 6, "min_xp": 2000, "fr": "Maître Home Barista", "en": "Master Home Barista"},
]


def _ensure_utc(dt: datetime) -> datetime:
    return dt.replace(tzinfo=UTC) if dt.tzinfo is None else dt


def get_or_create_academy_settings(db: Session, user_id: str) -> AcademyUserSettings:
    row = db.get(AcademyUserSettings, user_id)
    if row is None:
        row = AcademyUserSettings(user_id=user_id, total_xp=0)
        db.add(row)
        try:
            db.flush()
        except IntegrityError:
            db.rollback()
            row = db.get(AcademyUserSettings, user_id)
            assert row is not None
    return row


def recompute_total_xp(db: Session, user_id: str) -> int:
    """Compute exact total XP from lessons, level exams, and completed hands-on missions."""
    lesson_xp = sum(
        p.xp_earned
        for p in db.scalars(select(AcademyProgress).where(AcademyProgress.user_id == user_id))
    )
    exam_xp = sum(
        ex.xp_earned
        for ex in db.scalars(select(AcademyLevelExam).where(AcademyLevelExam.user_id == user_id))
    )
    mission_xp = sum(
        m.xp_earned
        for m in db.scalars(
            select(AcademyExerciseSession).where(AcademyExerciseSession.user_id == user_id)
        )
    )
    total = int(lesson_xp + exam_xp + mission_xp)
    settings = get_or_create_academy_settings(db, user_id)
    settings.total_xp = total
    db.add(settings)
    return total


def compute_rank_info(total_xp: int, locale: str = "fr") -> dict[str, Any]:
    lang = "en" if locale == "en" else "fr"
    current = ACADEMY_RANKS[0]
    next_rank: dict[str, Any] | None = None
    for idx, r in enumerate(ACADEMY_RANKS):
        if total_xp >= r["min_xp"]:
            current = r
            next_rank = ACADEMY_RANKS[idx + 1] if idx + 1 < len(ACADEMY_RANKS) else None
    progress_pct = 100.0
    if next_rank is not None:
        span = next_rank["min_xp"] - current["min_xp"]
        if span > 0:
            progress_pct = min(
                100.0, round(((total_xp - current["min_xp"]) / span) * 100.0, 1)
            )
    return {
        "rank": current["rank"],
        "title": current[lang],
        "total_xp": total_xp,
        "next_rank_title": next_rank[lang] if next_rank else None,
        "next_rank_xp": next_rank["min_xp"] if next_rank else None,
        "xp_to_next": max(0, next_rank["min_xp"] - total_xp) if next_rank else 0,
        "progress_pct": progress_pct,
    }


def grade_lesson_quiz(
    db: Session,
    user_id: str,
    slug: str,
    answers: list[int],
    *,
    locale: str = "fr",
) -> dict[str, Any] | None:
    """Grade lesson quiz, update SM-2 spaced repetition schedule, weak concepts, and XP."""
    lesson = LESSONS_BY_SLUG.get(slug)
    if lesson is None:
        return None
    lang = "en" if locale == "en" else "fr"
    quiz = lesson[lang]["quiz"]
    if len(answers) != len(quiz):
        raise ValueError("Number of answers does not match quiz length.")

    score = 0
    feedback: list[dict[str, Any]] = []
    missed_concepts: list[str] = []

    for idx, q in enumerate(quiz):
        correct = answers[idx] == q["answer_index"]
        if correct:
            score += 1
        else:
            concept = q.get("concept") or f"{slug}_q{idx + 1}"
            missed_concepts.append(concept)
        feedback.append(
            {
                "question_index": idx,
                "question_type": q.get("type", "mcq"),
                "correct": correct,
                "correct_index": q["answer_index"],
                "explanation": q["explanation"],
            }
        )

    total = len(quiz)
    score_pct = round((score / total) * 100.0, 1) if total > 0 else 100.0
    passed = score == total
    now = datetime.now(UTC)

    prog = db.scalar(
        select(AcademyProgress).where(
            AcademyProgress.user_id == user_id,
            AcademyProgress.lesson_slug == slug,
        )
    )
    if prog is None:
        prog = AcademyProgress(user_id=user_id, lesson_slug=slug)

    prog.attempts_count = (prog.attempts_count or 0) + 1
    prog.quiz_score = max(score, prog.quiz_score or 0)
    prog.quiz_total = total
    prog.best_score_pct = max(score_pct, prog.best_score_pct or 0.0)
    prog.last_reviewed_at = now
    prog.weak_concepts = missed_concepts

    # SM-2 inspired spaced repetition scheduling
    if passed:
        prog.completed = True
        if prog.completed_at is None:
            prog.completed_at = now
        prev_interval = prog.review_interval_days or 1
        ef = max(1.3, (prog.ease_factor or 2.5) + 0.1)
        new_interval = 3 if prog.attempts_count <= 1 else min(60, round(prev_interval * ef))
        prog.review_interval_days = new_interval
        prog.ease_factor = round(ef, 2)
        prog.next_review_at = now + timedelta(days=new_interval)
        # Base XP = 50 per mastered lesson (+10 bonus for spaced review mastery)
        prog.xp_earned = max(prog.xp_earned or 0, 50)
    else:
        prog.review_interval_days = 1
        prog.ease_factor = round(max(1.3, (prog.ease_factor or 2.5) - 0.2), 2)
        prog.next_review_at = now + timedelta(days=1)
        prog.xp_earned = max(prog.xp_earned or 0, 15 if score > 0 else 0)

    db.add(prog)
    db.flush()
    total_xp = recompute_total_xp(db, user_id)
    db.commit()

    return {
        "slug": slug,
        "score": score,
        "total": total,
        "score_pct": score_pct,
        "passed": passed,
        "completed": prog.completed,
        "xp_earned": prog.xp_earned,
        "total_xp": total_xp,
        "next_review_at": prog.next_review_at.isoformat() if prog.next_review_at else None,
        "weak_concepts": prog.weak_concepts,
        "feedback": feedback,
    }


def grade_level_exam(
    db: Session,
    user_id: str,
    level_number: int,
    answers: list[int],
    *,
    locale: str = "fr",
) -> dict[str, Any] | None:
    """Grade a Level Final Exam and issue an internal BaristApp completion certificate if passed."""
    exam = ACADEMY_LEVEL_EXAMS.get(level_number)
    if exam is None:
        return None
    lang = "en" if locale == "en" else "fr"
    questions = exam[lang]["questions"]
    if len(answers) != len(questions):
        raise ValueError("Number of answers does not match exam length.")

    score = 0
    feedback = []
    for idx, q in enumerate(questions):
        correct = answers[idx] == q["answer_index"]
        if correct:
            score += 1
        feedback.append(
            {
                "question_index": idx,
                "question_type": q.get("type", "mcq"),
                "correct": correct,
                "correct_index": q["answer_index"],
                "explanation": q["explanation"],
            }
        )

    total = len(questions)
    score_pct = round((score / total) * 100.0, 1) if total > 0 else 0.0
    passed = score_pct >= exam["pass_threshold_pct"]
    now = datetime.now(UTC)

    record = db.scalar(
        select(AcademyLevelExam).where(
            AcademyLevelExam.user_id == user_id,
            AcademyLevelExam.level_number == level_number,
        )
    )
    if record is None:
        record = AcademyLevelExam(user_id=user_id, level_number=level_number)

    record.score = max(score, record.score or 0)
    record.total = total
    if passed:
        record.passed = True
        record.xp_earned = max(record.xp_earned or 0, exam["xp_reward"])
        if record.completed_at is None:
            record.completed_at = now
        if not record.certificate_code:
            digest = hashlib.sha256(f"{user_id}:{level_number}:baristapp".encode()).hexdigest()[:8].upper()
            record.certificate_code = f"BA-L{level_number}-{digest}"

    db.add(record)
    db.flush()
    total_xp = recompute_total_xp(db, user_id)
    db.commit()

    return {
        "level": level_number,
        "score": score,
        "total": total,
        "score_pct": score_pct,
        "pass_threshold_pct": exam["pass_threshold_pct"],
        "passed": passed,
        "certificate_code": record.certificate_code,
        "certificate_title": exam[lang]["certificate_title"] if record.passed else None,
        "certificate_disclaimer": (
            "Attestation interne de réussite personnelle BaristApp — ne constitue pas une certification professionnelle officielle."
            if lang == "fr"
            else "Internal BaristApp personal completion certificate — not an accredited professional certification."
        ),
        "xp_earned": record.xp_earned,
        "total_xp": total_xp,
        "feedback": feedback,
    }


def start_exercise_session(
    db: Session,
    user_id: str,
    exercise_id: str,
) -> AcademyExerciseSession | None:
    spec = EXERCISES_BY_ID.get(exercise_id)
    if spec is None:
        return None
    # Return active session if already open for this exercise
    existing = db.scalar(
        select(AcademyExerciseSession).where(
            AcademyExerciseSession.user_id == user_id,
            AcademyExerciseSession.exercise_id == exercise_id,
            AcademyExerciseSession.status == "active",
        )
    )
    if existing is not None:
        return existing

    session = AcademyExerciseSession(
        user_id=user_id,
        exercise_id=exercise_id,
        lesson_slug=spec["lesson_slug"],
        status="active",
        target_extractions=spec["target_extractions"],
        linked_extraction_ids=[],
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


def _analyze_exercise_extractions(
    extractions: list[Extraction],
    locale: str = "fr",
) -> dict[str, Any]:
    """Generate a real, data-grounded comparative analysis of the extractions logged in a mission."""
    is_fr = locale != "en"
    if not extractions:
        return {
            "count": 0,
            "summary": "Aucune extraction liée." if is_fr else "No linked extractions yet.",
            "highlights": [],
        }

    durations = [e.duration_s for e in extractions if e.duration_s is not None and e.duration_s > 0]
    ratios = [e.brew_ratio for e in extractions if e.brew_ratio is not None and e.brew_ratio > 0]
    flows = [
        e.avg_flow_rate_g_s
        for e in extractions
        if e.avg_flow_rate_g_s is not None and e.avg_flow_rate_g_s > 0
    ]
    rated = [
        e for e in extractions if e.tasting and e.tasting.overall_rating is not None
    ]
    grinds = [e.grind_setting for e in extractions if e.grind_setting]

    best_shot = (
        max(rated, key=lambda e: e.tasting.overall_rating or 0.0) if rated else None
    )

    highlights: list[str] = []
    if len(set(grinds)) >= 2:
        highlights.append(
            f"Moutures testées : {' → '.join(grinds)}."
            if is_fr
            else f"Grind settings tested: {' → '.join(grinds)}."
        )
    if len(durations) >= 2:
        span_s = round(max(durations) - min(durations), 1)
        highlights.append(
            f"Amplitude de durée mesurée : {min(durations):.1f} s à {max(durations):.1f} s (écart {span_s:.1f} s)."
            if is_fr
            else f"Duration range measured: {min(durations):.1f} s to {max(durations):.1f} s (spread {span_s:.1f} s)."
        )
    if len(ratios) >= 2:
        highlights.append(
            f"Ratios comparés : 1:{min(ratios):.2f} à 1:{max(ratios):.2f}."
            if is_fr
            else f"Ratios compared: 1:{min(ratios):.2f} to 1:{max(ratios):.2f}."
        )
    if len(flows) >= 2:
        flow_spread = round(max(flows) - min(flows), 2)
        highlights.append(
            f"Débit moyen : {min(flows):.2f} à {max(flows):.2f} g/s (écart {flow_spread:.2f} g/s)."
            if is_fr
            else f"Average flow rate: {min(flows):.2f} to {max(flows):.2f} g/s (spread {flow_spread:.2f} g/s)."
        )
    if best_shot is not None and best_shot.tasting:
        highlights.append(
            f"Meilleur essai : {best_shot.tasting.overall_rating:.1f}/10"
            + (f" (mouture {best_shot.grind_setting})" if best_shot.grind_setting else "")
            + (f", ratio 1:{best_shot.brew_ratio:.2f}" if best_shot.brew_ratio else "")
            + "."
            if is_fr
            else f"Top-rated pull: {best_shot.tasting.overall_rating:.1f}/10"
            + (f" (grind {best_shot.grind_setting})" if best_shot.grind_setting else "")
            + (f", ratio 1:{best_shot.brew_ratio:.2f}" if best_shot.brew_ratio else "")
            + "."
        )

    summary = (
        f"Mission analysée sur {len(extractions)} extractions réelles enregistrées dans votre journal."
        if is_fr
        else f"Mission analyzed across {len(extractions)} real extractions logged in your journal."
    )
    return {
        "count": len(extractions),
        "avg_rating": round(mean([e.tasting.overall_rating for e in rated if e.tasting and e.tasting.overall_rating is not None]), 2)
        if rated
        else None,
        "best_extraction_id": best_shot.id if best_shot else None,
        "summary": summary,
        "highlights": highlights,
    }


def complete_exercise_session(
    db: Session,
    user_id: str,
    session_id: str,
    *,
    user_reflection: str | None = None,
    extra_extraction_ids: list[str] | None = None,
    locale: str = "fr",
) -> dict[str, Any] | None:
    session = db.scalar(
        select(AcademyExerciseSession).where(
            AcademyExerciseSession.id == session_id,
            AcademyExerciseSession.user_id == user_id,
        )
    )
    if session is None:
        return None
    spec = EXERCISES_BY_ID.get(session.exercise_id)

    # Combine explicitly linked extractions + any extractions tagged with academy_exercise_id
    ids_set = list(dict.fromkeys([*(session.linked_extraction_ids or []), *(extra_extraction_ids or [])]))
    tagged_rows = list(
        db.scalars(
            select(Extraction)
            .options(selectinload(Extraction.tasting))
            .where(
                Extraction.user_id == user_id,
                Extraction.academy_exercise_id == session.exercise_id,
            )
            .order_by(Extraction.extracted_at.asc())
        )
    )
    for row in tagged_rows:
        if row.id not in ids_set:
            ids_set.append(row.id)

    # Load all owned linked extractions
    extractions: list[Extraction] = []
    if ids_set:
        extractions = list(
            db.scalars(
                select(Extraction)
                .options(selectinload(Extraction.tasting))
                .where(Extraction.user_id == user_id, Extraction.id.in_(ids_set))
                .order_by(Extraction.extracted_at.asc())
            )
        )

    if len(extractions) < session.target_extractions:
        raise ValueError(
            f"Need at least {session.target_extractions} logged extractions to validate this mission (currently {len(extractions)})."
        )

    analysis = _analyze_exercise_extractions(extractions, locale=locale)
    session.linked_extraction_ids = [e.id for e in extractions]
    if user_reflection is not None:
        session.user_reflection = user_reflection.strip() or None
    session.analysis_summary = analysis
    session.status = "completed"
    session.completed_at = datetime.now(UTC)
    session.xp_earned = max(session.xp_earned or 0, spec["xp_reward"] if spec else 80)

    db.add(session)
    db.flush()
    total_xp = recompute_total_xp(db, user_id)
    db.commit()

    return {
        "session_id": session.id,
        "exercise_id": session.exercise_id,
        "status": session.status,
        "xp_earned": session.xp_earned,
        "total_xp": total_xp,
        "analysis": analysis,
    }


def build_academy_summary(db: Session, user_id: str, *, locale: str) -> dict[str, Any]:
    """Only load data used by Today, without creating settings or persisting XP."""
    now = datetime.now(UTC)
    rows = list(db.scalars(select(AcademyProgress).where(AcademyProgress.user_id == user_id)))
    completed = {p.lesson_slug for p in rows if p.completed and p.lesson_slug in LESSONS_BY_SLUG}
    due = [p.lesson_slug for p in rows if p.lesson_slug in LESSONS_BY_SLUG and
           (p.weak_concepts or (p.next_review_at and _ensure_utc(p.next_review_at) <= now))]
    xp = sum(p.xp_earned for p in rows)
    for model in (AcademyLevelExam, AcademyExerciseSession):
        xp += db.scalar(select(func.sum(model.xp_earned)).where(model.user_id == user_id)) or 0
    ordered = [r["slug"] for r in get_recommended_lesson_slugs_for_user(db, user_id)]
    ordered.extend(item["slug"] for item in ACADEMY_LESSONS)
    lesson = next((LESSONS_BY_SLUG[slug] for slug in ordered if slug not in completed), None)
    return {
        "completed_lessons": len(completed), "total_lessons": len(ACADEMY_LESSONS),
        "rank": compute_rank_info(xp, locale), "due_reviews": due,
        "next_recommended_lesson": {
            "slug": lesson["slug"], "title": lesson[locale]["title"], "level": lesson["level"]
        } if lesson else None,
    }


def build_academy_overview(
    db: Session,
    user_id: str,
    *,
    locale: str = "fr",
) -> dict[str, Any]:
    """Build complete Academy dashboard: 6-level curriculum, XP/rank, achievements, spaced reviews,
    connected missions, certificates, weekly goal, learning history, and Passport origin cross-links.
    """
    is_fr = locale != "en"
    lang = "en" if locale == "en" else "fr"
    now = datetime.now(UTC)

    progress_rows = list(
        db.scalars(select(AcademyProgress).where(AcademyProgress.user_id == user_id))
    )
    progress_by_slug = {p.lesson_slug: p for p in progress_rows}

    exam_rows = list(
        db.scalars(select(AcademyLevelExam).where(AcademyLevelExam.user_id == user_id))
    )
    exam_by_level = {e.level_number: e for e in exam_rows}

    mission_rows = list(
        db.scalars(
            select(AcademyExerciseSession)
            .where(AcademyExerciseSession.user_id == user_id)
            .order_by(AcademyExerciseSession.updated_at.desc())
        )
    )
    mission_by_ex_id: dict[str, AcademyExerciseSession] = {}
    for m in mission_rows:
        if m.exercise_id not in mission_by_ex_id:
            mission_by_ex_id[m.exercise_id] = m

    # Passport undiscovered origins for cross-module lesson suggestions
    passport_ov = build_passport_overview(db, user_id, locale=locale)
    discovered_codes = {s["code"] for s in passport_ov["stamps"]}

    recommended = get_recommended_lesson_slugs_for_user(db, user_id)
    rec_map = {r["slug"]: r["reason_defect"] for r in recommended}

    settings = get_or_create_academy_settings(db, user_id)
    total_xp = recompute_total_xp(db, user_id)
    rank_info = compute_rank_info(total_xp, locale=locale)

    lessons_out: list[dict[str, Any]] = []
    due_reviews: list[dict[str, Any]] = []
    learning_history: list[dict[str, Any]] = []
    completed_count = 0
    week_ago = now - timedelta(days=7)
    completed_this_week = 0

    level_stats: dict[int, dict[str, int]] = {
        lvl["level"]: {"total": 0, "completed": 0} for lvl in ACADEMY_LEVELS
    }

    for item in ACADEMY_LESSONS:
        content = item[lang]
        prog = progress_by_slug.get(item["slug"])
        is_completed = bool(prog and prog.completed)
        lvl_num = item["level"]
        level_stats[lvl_num]["total"] += 1
        if is_completed:
            completed_count += 1
            level_stats[lvl_num]["completed"] += 1
            if prog and prog.completed_at and _ensure_utc(prog.completed_at) >= week_ago:
                completed_this_week += 1

        is_due = False
        if prog and prog.next_review_at and _ensure_utc(prog.next_review_at) <= now or prog and prog.weak_concepts:
            is_due = True

        if is_due and prog:
            due_reviews.append(
                {
                    "slug": item["slug"],
                    "level": lvl_num,
                    "title": content["title"],
                    "weak_concepts": prog.weak_concepts or [],
                    "next_review_at": prog.next_review_at.isoformat() if prog.next_review_at else None,
                    "best_score_pct": prog.best_score_pct,
                }
            )

        if prog and (prog.completed_at or prog.last_reviewed_at):
            ev_dt = _ensure_utc(prog.last_reviewed_at or prog.completed_at or prog.updated_at)
            learning_history.append(
                {
                    "kind": "lesson",
                    "slug": item["slug"],
                    "title": content["title"],
                    "level": lvl_num,
                    "score": prog.quiz_score,
                    "total": prog.quiz_total,
                    "xp": prog.xp_earned,
                    "at": ev_dt.isoformat(),
                }
            )

        # Suggested undiscovered origin from Passport
        suggested_origin = None
        orig_code = item.get("suggested_origin_code")
        if orig_code and orig_code in ATLAS_BY_CODE:
            atlas = ATLAS_BY_CODE[orig_code]
            suggested_origin = {
                "code": orig_code,
                "flag": atlas["flag"],
                "name": atlas[lang]["name"],
                "discovered": orig_code in discovered_codes,
            }

        # Related connected mission if any
        related_mission = next(
            (ex["id"] for ex in ACADEMY_EXERCISES if ex["lesson_slug"] == item["slug"]),
            None,
        )

        lessons_out.append(
            {
                "slug": item["slug"],
                "level": lvl_num,
                "track": item["track"],
                "order": item["order"],
                "duration_min": item["duration_min"],
                "diagram_key": item.get("diagram_key"),
                "title": content["title"],
                "objective": content["objective"],
                "summary": content["summary"],
                "sections": content["sections"],
                "example": content["example"],
                "common_mistakes": content.get("common_mistakes", []),
                "exercise": content["exercise"],
                "takeaways": content.get("takeaways", []),
                "sources": content["sources"],
                "suggested_origin": suggested_origin,
                "related_mission_id": related_mission,
                "quiz": [
                    {
                        "type": q.get("type", "mcq"),
                        "concept": q.get("concept"),
                        "question": q["question"],
                        "options": q["options"],
                        "explanation": q["explanation"],
                    }
                    for q in content["quiz"]
                ],
                "completed": is_completed,
                "quiz_score": prog.quiz_score if prog else None,
                "quiz_total": prog.quiz_total if prog else len(content["quiz"]),
                "best_score_pct": prog.best_score_pct if prog else None,
                "xp_earned": prog.xp_earned if prog else 0,
                "due_for_review": is_due,
                "next_review_at": prog.next_review_at.isoformat()
                if (prog and prog.next_review_at)
                else None,
                "recommended_reason": rec_map.get(item["slug"]),
            }
        )

    # Levels summary + exams + certificates
    levels_out = []
    certificates = []
    for lvl in ACADEMY_LEVELS:
        lnum = lvl["level"]
        st = level_stats[lnum]
        ex_rec = exam_by_level.get(lnum)
        exam_spec = ACADEMY_LEVEL_EXAMS[lnum]
        levels_out.append(
            {
                "level": lnum,
                "slug": lvl["slug"],
                "title": lvl[lang]["title"],
                "subtitle": lvl[lang]["subtitle"],
                "total_lessons": st["total"],
                "completed_lessons": st["completed"],
                "progress_pct": round((st["completed"] / st["total"]) * 100.0, 1)
                if st["total"] > 0
                else 0.0,
                "exam_passed": bool(ex_rec and ex_rec.passed),
                "exam_score": ex_rec.score if ex_rec else None,
                "exam_total": ex_rec.total if ex_rec else len(exam_spec[lang]["questions"]),
                "certificate_code": ex_rec.certificate_code if (ex_rec and ex_rec.passed) else None,
            }
        )
        if ex_rec and ex_rec.passed:
            certificates.append(
                {
                    "level": lnum,
                    "title": exam_spec[lang]["certificate_title"],
                    "certificate_code": ex_rec.certificate_code,
                    "score": ex_rec.score,
                    "total": ex_rec.total,
                    "completed_at": ex_rec.completed_at.isoformat() if ex_rec.completed_at else None,
                    "disclaimer": (
                        "Attestation interne personnelle BaristApp — non reconnue comme certification professionnelle."
                        if is_fr
                        else "Internal BaristApp personal achievement — not an accredited professional certification."
                    ),
                }
            )
            if ex_rec.completed_at:
                learning_history.append(
                    {
                        "kind": "exam",
                        "slug": f"level-{lnum}-exam",
                        "title": exam_spec[lang]["title"],
                        "level": lnum,
                        "score": ex_rec.score,
                        "total": ex_rec.total,
                        "xp": ex_rec.xp_earned,
                        "at": _ensure_utc(ex_rec.completed_at).isoformat(),
                    }
                )

    # Connected hands-on missions with live linked extractions count
    tagged_exts = list(
        db.scalars(
            select(Extraction)
            .options(selectinload(Extraction.tasting))
            .where(
                Extraction.user_id == user_id,
                Extraction.academy_exercise_id.is_not(None),
            )
            .order_by(Extraction.extracted_at.asc())
        )
    )
    tagged_by_ex: dict[str, list[Extraction]] = {}
    for ext in tagged_exts:
        if ext.academy_exercise_id:
            tagged_by_ex.setdefault(ext.academy_exercise_id, []).append(ext)

    missions_out = []
    completed_missions_count = 0
    for spec in ACADEMY_EXERCISES:
        sess = mission_by_ex_id.get(spec["id"])
        linked_list = tagged_by_ex.get(spec["id"], [])
        if sess and sess.status == "completed":
            completed_missions_count += 1
        missions_out.append(
            {
                "id": spec["id"],
                "lesson_slug": spec["lesson_slug"],
                "level": spec["level"],
                "target_extractions": spec["target_extractions"],
                "default_method": spec["default_method"],
                "xp_reward": spec["xp_reward"],
                "title": spec[lang]["title"],
                "goal": spec[lang]["goal"],
                "protocol": spec[lang]["protocol"],
                "focus_metric": spec[lang]["focus_metric"],
                "session": {
                    "id": sess.id,
                    "status": sess.status,
                    "started_at": sess.started_at.isoformat(),
                    "completed_at": sess.completed_at.isoformat() if sess.completed_at else None,
                    "user_reflection": sess.user_reflection,
                    "analysis": sess.analysis_summary,
                    "xp_earned": sess.xp_earned,
                }
                if sess
                else None,
                "logged_extractions": [
                    {
                        "id": e.id,
                        "extracted_at": e.extracted_at.isoformat(),
                        "coffee_name": e.coffee_name_snapshot,
                        "grind_setting": e.grind_setting,
                        "grinder_unit": e.grinder_unit_snapshot,
                        "dose_g": e.dose_g,
                        "yield_g": e.yield_g,
                        "duration_s": e.duration_s,
                        "brew_ratio": e.brew_ratio,
                        "avg_flow_rate_g_s": e.avg_flow_rate_g_s,
                        "water_type": e.water_type,
                        "rating": e.tasting.overall_rating if e.tasting else None,
                        "acidity_quality": e.tasting.acidity_quality if e.tasting else None,
                        "bitterness_quality": e.tasting.bitterness_quality if e.tasting else None,
                    }
                    for e in linked_list
                ],
            }
        )

    # Academy Achievements
    passed_exams = sum(1 for e in exam_rows if e.passed)

    def _badge(
        bid: str, t_fr: str, t_en: str, c_fr: str, c_en: str, cur: int, tgt: int
    ) -> dict[str, Any]:
        return {
            "id": bid,
            "title": t_fr if is_fr else t_en,
            "criteria": c_fr if is_fr else c_en,
            "current": cur,
            "target": tgt,
            "unlocked": cur >= tgt,
        }

    academy_achievements = [
        _badge("first_lesson", "Première leçon", "First Lesson", "Valider 1 leçon.", "Complete 1 lesson.", completed_count, 1),
        _badge("curious_5", "Esprit curieux", "Curious Mind", "Valider 5 leçons.", "Complete 5 lessons.", completed_count, 5),
        _badge("scholar_15", "Barista studieux", "Dedicated Scholar", "Valider 15 leçons.", "Complete 15 lessons.", completed_count, 15),
        _badge("full_curriculum", "Parcours complet", "Full Curriculum", "Valider les 40 leçons.", "Complete all 40 lessons.", completed_count, len(ACADEMY_LESSONS)),
        _badge("first_exam", "Premier examen réussi", "First Exam Passed", "Réussir 1 évaluation finale de niveau.", "Pass 1 level final exam.", passed_exams, 1),
        _badge("all_exams", "Diplômé 6 Niveaux", "6-Level Graduate", "Réussir les 6 évaluations de niveau.", "Pass all 6 level exams.", passed_exams, 6),
        _badge("first_lab", "Scientifique du comptoir", "Countertop Scientist", "Valider 1 mission pratique connectée.", "Complete 1 connected hands-on mission.", completed_missions_count, 1),
        _badge("lab_master", "Maître de l'expérimentation", "Lab Master", "Valider 3 missions pratiques connectées.", "Complete 3 connected hands-on missions.", completed_missions_count, 3),
    ]

    # Next recommended lesson (defect-linked incomplete lesson first, else first incomplete lesson in sequence)
    next_lesson = None
    for rec in recommended:
        l_obj = next((x for x in lessons_out if x["slug"] == rec["slug"] and not x["completed"]), None)
        if l_obj:
            next_lesson = {
                "slug": l_obj["slug"],
                "title": l_obj["title"],
                "level": l_obj["level"],
                "duration_min": l_obj["duration_min"],
                "reason": "defect_match",
            }
            break
    if next_lesson is None:
        first_todo = next((x for x in lessons_out if not x["completed"]), None)
        if first_todo:
            next_lesson = {
                "slug": first_todo["slug"],
                "title": first_todo["title"],
                "level": first_todo["level"],
                "duration_min": first_todo["duration_min"],
                "reason": "next_in_path",
            }

    learning_history.sort(key=lambda h: h["at"], reverse=True)

    return {
        "total_lessons": len(lessons_out),
        "completed_lessons": completed_count,
        "completion_pct": round((completed_count / len(lessons_out)) * 100.0, 1)
        if lessons_out
        else 0.0,
        "rank": rank_info,
        "weekly_goal": {
            "target_lessons": settings.weekly_goal_lessons,
            "completed_this_week": completed_this_week,
            "note": (
                "Objectif d'apprentissage optionnel (leçons lues/révisées — jamais d'incitation à boire plus de café)."
                if is_fr
                else "Optional study goal (lessons completed — never encourages drinking extra coffee)."
            ),
        },
        "next_recommended_lesson": next_lesson,
        "recommended": recommended,
        "due_reviews": due_reviews[:8],
        "levels": levels_out,
        "lessons": lessons_out,
        "missions": missions_out,
        "certificates": certificates,
        "achievements": academy_achievements,
        "learning_history": learning_history[:25],
    }


def ask_academy_coach(
    db: Session,
    user: User,
    *,
    mode: str = "ask_lesson",
    lesson_slug: str | None = None,
    question: str | None = None,
    settings: Settings | None = None,
) -> dict[str, Any]:
    """Equipment-aware pedagogical Coach with full AI-free deterministic fallback.

    Adapts advice to the user's real registered equipment (e.g., De'Longhi La Specialista Arte,
    Kingrinder K2, or any other registered machine/grinder).
    """
    profile = db.get(UserProfile, user.id)
    locale = "en" if (profile and profile.locale == "en") else "fr"
    is_fr = locale != "en"
    lang = "en" if locale == "en" else "fr"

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
    progress_rows = list(
        db.scalars(select(AcademyProgress).where(AcademyProgress.user_id == user.id))
    )
    weak_lessons = [p for p in progress_rows if p.weak_concepts]

    lesson = LESSONS_BY_SLUG.get(lesson_slug) if lesson_slug else None
    machine_names = [m.display_label for m in machines]
    grinder_names = [
        f"{g.display_label}" + (f" ({g.adjustment_unit})" if g.adjustment_unit else "")
        for g in grinders
    ]

    # Try optional configured external AI provider first
    if settings is not None:
        cfg = db.scalar(select(AIProviderConfig).where(AIProviderConfig.user_id == user.id))
        if cfg and cfg.enabled and cfg.provider != "none":

            sys_prompt = (
                "You are BaristApp Coffee Academy's pedagogical tutor. "
                + ("Réponds en français clair, structuré et pédagogique." if is_fr else "Reply in clear, structured pedagogical English.")
                + "\nStrict rules:\n"
                "- Never treat 1:2 or 25–30s as an absolute universal rule.\n"
                "- Never invent EY% without real TDS.\n"
                "- Never fabricate technical specs or compare grind numbers across different grinders.\n"
                "- Adapt practical tips specifically to the user's registered gear if present.\n"
                "- Never encourage excessive coffee consumption."
            )
            ctx = {
                "mode": mode,
                "lesson": {
                    "slug": lesson["slug"],
                    "title": lesson[lang]["title"],
                    "objective": lesson[lang]["objective"],
                    "takeaways": lesson[lang].get("takeaways", []),
                }
                if lesson
                else None,
                "user_equipment": {"machines": machine_names, "grinders": grinder_names},
                "weak_lessons": [
                    {"slug": p.lesson_slug, "weak_concepts": p.weak_concepts}
                    for p in weak_lessons[:5]
                ],
                "user_question": question or "",
            }
            res = optional_chat(
                db, cfg, settings, sys_prompt, ctx, public_keys={"mode", "lesson", "user_question"},
                temperature=0.4, max_tokens=600, timeout_s=25.0,
            )
            if res is not None:
                return {
                    "mode": mode,
                    "used_ai": True,
                    "provider": f"{res.provider} ({res.model})",
                    "equipment_referenced": [*machine_names, *grinder_names] if cfg.share_profile_context else [],
                    "reply": res.content.strip(),
                }

    # Deterministic, genuinely useful AI-free pedagogical tutor!
    gear_context_fr = []
    gear_context_en = []
    for m in machines:
        lbl = m.display_label
        low = lbl.lower()
        if "specialista" in low or "delonghi" in low or "de'longhi" in low:
            gear_context_fr.append(
                f"Avec votre **{lbl}** : privilégiez un panier simple paroi, préchauffez le porte-filtre par un court flush à vide et utilisez les paliers de température selon la clarté de torréfaction."
            )
            gear_context_en.append(
                f"With your **{lbl}**: use a single-wall basket, preheat the portafilter with a quick blank flush, and match temperature presets to roast level."
            )
        else:
            pf = f" (porte-filtre {m.portafilter_diameter_mm} mm)" if m.portafilter_diameter_mm else ""
            gear_context_fr.append(
                f"Avec votre machine **{lbl}**{pf} : gardez une routine de préchauffage et une dose constante adaptée à votre panier."
            )
            gear_context_en.append(
                f"With your **{lbl}**{pf}: keep warm-up routine and basket-appropriate dose consistent."
            )

    for g in grinders:
        lbl = g.display_label
        unit = g.adjustment_unit or ("clics" if is_fr else "clicks")
        if "k2" in lbl.lower() or "kingrinder" in lbl.lower():
            gear_context_fr.append(
                f"Avec votre moulin **{lbl}** ({unit}) : procédez par ajustements précis de 1 à 2 {unit} à la fois en gardant votre repère de point zéro constant, et nettoyez toujours les meules à sec."
            )
            gear_context_en.append(
                f"With your **{lbl}** ({unit}): adjust in small 1–2 {unit} increments relative to your zero point, and always brush burrs strictly dry."
            )
        else:
            gear_context_fr.append(
                f"Avec votre moulin **{lbl}** ({unit}) : n'ajustez que de petits incréments entre deux essais et ne comparez jamais ces chiffres à un autre modèle de moulin."
            )
            gear_context_en.append(
                f"With your **{lbl}** ({unit}): make small step changes between shots and never transfer numbers from another grinder model."
            )

    gear_block = (
        "\n".join(f"- {line}" for line in (gear_context_fr if is_fr else gear_context_en))
        if (gear_context_fr or gear_context_en)
        else (
            "- Ajoutez votre machine et votre moulin dans *Matériel* pour recevoir des exercices adaptés à votre équipement exact."
            if is_fr
            else "- Add your machine and grinder in *Equipment* to receive exercises tailored to your exact setup."
        )
    )

    if mode == "analyze_quiz_errors" or mode == "review_plan":
        if weak_lessons:
            items = []
            for p in weak_lessons[:5]:
                l_obj = LESSONS_BY_SLUG.get(p.lesson_slug)
                title = l_obj[lang]["title"] if l_obj else p.lesson_slug
                items.append(f"- **{title}** ({', '.join(p.weak_concepts)})")
            reply = (
                "**Plan de révision ciblé (mode tuteur local sans IA)**\n\n"
                "Notions à consolider d'après vos derniers quiz :\n" + "\n".join(items) + "\n\n"
                f"**Conseil pratique** : relisez la section « Erreurs fréquentes » de chaque leçon puis refaites le quiz après 24 h (répétition espacée).\n\n"
                f"**Application sur votre matériel :**\n{gear_block}"
                if is_fr
                else "**Targeted Review Plan (AI-free tutor mode)**\n\n"
                "Concepts to reinforce from your recent quizzes:\n" + "\n".join(items) + "\n\n"
                f"**Study tip**: revisit each lesson's 'Common mistakes' box, then retake the quiz after 24 hours (spaced repetition).\n\n"
                f"**Applied to your gear:**\n{gear_block}"
            )
        else:
            reply = (
                f"**Bilan révision (mode tuteur local sans IA)**\n\n"
                f"Aucune erreur en attente dans vos quiz récents ! Poursuivez votre parcours niveau par niveau ou lancez une mission pratique connectée.\n\n"
                f"**Votre matériel actif :**\n{gear_block}"
                if is_fr
                else f"**Review Check-in (AI-free tutor mode)**\n\n"
                f"No pending quiz mistakes right now! Continue your curriculum path or launch a connected hands-on mission.\n\n"
                f"**Your active gear:**\n{gear_block}"
            )
    elif mode == "custom_exercise" and lesson is not None:
        reply = (
            f"**Exercice personnalisé — {lesson['fr']['title']}**\n\n"
            f"- **Objectif** : {lesson['fr']['objective']}\n"
            f"- **Protocole conseillé** : {lesson['fr']['exercise']}\n"
            f"- **Adaptation à votre matériel** :\n{gear_block}\n\n"
            f"*Astuce : espacez vos essais sur plusieurs moments de la journée pour déguster sans excès de caféine.*"
            if is_fr
            else f"**Tailored Exercise — {lesson['en']['title']}**\n\n"
            f"- **Objective**: {lesson['en']['objective']}\n"
            f"- **Recommended protocol**: {lesson['en']['exercise']}\n"
            f"- **Adapted to your gear**:\n{gear_block}\n\n"
            f"*Tip: space tasting tests naturally across your day rather than pulling extra drinks all at once.*"
        )
    elif mode == "alternative_explanation" and lesson is not None:
        takeaways = "\n".join(f"- {b}" for b in lesson[lang].get("takeaways", []))
        mistakes = "\n".join(f"- {m}" for m in lesson[lang].get("common_mistakes", []))
        reply = (
            f"**Explication simplifiée — {lesson['fr']['title']}**\n\n"
            f"**L'essentiel en 3 points :**\n{takeaways}\n\n"
            f"**Pièges à éviter :**\n{mistakes}\n\n"
            f"**Exemple concret** : {lesson['fr']['example']}\n\n"
            f"**Sur votre matériel :**\n{gear_block}"
            if is_fr
            else f"**Alternative Breakdown — {lesson['en']['title']}**\n\n"
            f"**Core ideas in 3 points:**\n{takeaways}\n\n"
            f"**Pitfalls to avoid:**\n{mistakes}\n\n"
            f"**Concrete example**: {lesson['en']['example']}\n\n"
            f"**On your gear:**\n{gear_block}"
        )
    else:
        lesson_ref = (
            f"À propos de **{lesson[lang]['title']}** :\n{lesson[lang]['summary']}\n\n"
            + (f"**Exemple concret** : {lesson[lang]['example']}\n\n" if is_fr else f"**Concrete example**: {lesson[lang]['example']}\n\n")
            if lesson
            else ""
        )
        reply = (
            f"**Tuteur Coffee Academy (mode déterministe sans IA externe)**\n\n"
            f"{lesson_ref}"
            f"**Repères adaptés à votre matériel :**\n{gear_block}\n\n"
            f"*Vous pouvez activer un fournisseur IA optionnel (Ollama local, OpenAI, Anthropic, Gemini…) dans Paramètres pour des réponses conversationnelles libres.*"
            if is_fr
            else f"**Coffee Academy Tutor (deterministic AI-free mode)**\n\n"
            f"{lesson_ref}"
            f"**Notes tailored to your gear:**\n{gear_block}\n\n"
            f"*You can optionally enable an AI provider (local Ollama, OpenAI, Anthropic, Gemini…) in Settings for open-ended tutoring.*"
        )

    return {
        "mode": mode,
        "used_ai": False,
        "provider": "deterministic",
        "equipment_referenced": [*machine_names, *grinder_names],
        "reply": reply,
    }
