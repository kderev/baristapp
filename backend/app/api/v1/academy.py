"""Coffee Academy REST endpoints: 6-level curriculum, multi-type quizzes, level final exams,
connected hands-on extraction missions, gamification, spaced repetition, and pedagogical coach.
"""

from __future__ import annotations

from typing import Any, Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.config import Settings, get_settings
from app.core.database import get_db
from app.models.user import User, UserProfile
from app.schemas.progression import QuizSubmission
from app.services.academy_content import ACADEMY_LEVEL_EXAMS
from app.services.academy_service import (
    ask_academy_coach,
    build_academy_overview,
    complete_exercise_session,
    get_or_create_academy_settings,
    grade_lesson_quiz,
    grade_level_exam,
    start_exercise_session,
)

router = APIRouter(prefix="/academy", tags=["academy"])


class AcademySettingsUpdate(BaseModel):
    weekly_goal_lessons: int | None = Field(default=None, ge=1, le=20)


class ExerciseCompleteRequest(BaseModel):
    user_reflection: str | None = Field(default=None, max_length=3000)
    extraction_ids: list[str] = Field(default_factory=list, max_length=20)


class AcademyCoachRequest(BaseModel):
    mode: Literal[
        "ask_lesson",
        "alternative_explanation",
        "custom_exercise",
        "analyze_quiz_errors",
        "review_plan",
    ] = "ask_lesson"
    lesson_slug: str | None = Field(default=None, max_length=120)
    question: str | None = Field(default=None, max_length=2000)


def _user_locale(db: Session, user_id: str) -> str:
    profile = db.get(UserProfile, user_id)
    return "en" if (profile and profile.locale == "en") else "fr"


@router.get("/lessons")
@router.get("/overview")
def get_academy_overview(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    locale = _user_locale(db, user.id)
    data = build_academy_overview(db, user.id, locale=locale)
    db.commit()
    return data


@router.post("/lessons/{slug}/submit-quiz")
def submit_academy_quiz(
    slug: str,
    payload: QuizSubmission,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    locale = _user_locale(db, user.id)
    try:
        res = grade_lesson_quiz(db, user.id, slug, payload.answers, locale=locale)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if res is None:
        raise HTTPException(status_code=404, detail="Lesson not found.")
    return res


@router.get("/levels/{level_number}/exam")
def get_level_exam(
    level_number: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    exam = ACADEMY_LEVEL_EXAMS.get(level_number)
    if exam is None:
        raise HTTPException(status_code=404, detail="Level exam not found.")
    lang = _user_locale(db, user.id)
    content = exam[lang]
    return {
        "level": level_number,
        "title": content["title"],
        "pass_threshold_pct": exam["pass_threshold_pct"],
        "xp_reward": exam["xp_reward"],
        "questions": [
            {
                "type": q.get("type", "mcq"),
                "concept": q.get("concept"),
                "question": q["question"],
                "options": q["options"],
            }
            for q in content["questions"]
        ],
    }


@router.post("/levels/{level_number}/exam")
def submit_level_exam(
    level_number: int,
    payload: QuizSubmission,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    locale = _user_locale(db, user.id)
    try:
        res = grade_level_exam(db, user.id, level_number, payload.answers, locale=locale)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if res is None:
        raise HTTPException(status_code=404, detail="Level exam not found.")
    return res


@router.post("/exercises/{exercise_id}/start", status_code=201)
def start_academy_exercise(
    exercise_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    session = start_exercise_session(db, user.id, exercise_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Exercise not found.")
    return {
        "id": session.id,
        "exercise_id": session.exercise_id,
        "lesson_slug": session.lesson_slug,
        "status": session.status,
        "target_extractions": session.target_extractions,
        "started_at": session.started_at.isoformat(),
    }


@router.post("/exercises/sessions/{session_id}/complete")
def complete_academy_exercise(
    session_id: str,
    payload: ExerciseCompleteRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    locale = _user_locale(db, user.id)
    try:
        res = complete_exercise_session(
            db,
            user.id,
            session_id,
            user_reflection=payload.user_reflection,
            extra_extraction_ids=payload.extraction_ids,
            locale=locale,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if res is None:
        raise HTTPException(status_code=404, detail="Exercise session not found.")
    return res


@router.patch("/settings")
def update_academy_settings(
    payload: AcademySettingsUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    settings = get_or_create_academy_settings(db, user.id)
    settings.weekly_goal_lessons = payload.weekly_goal_lessons
    db.add(settings)
    db.commit()
    return {
        "weekly_goal_lessons": settings.weekly_goal_lessons,
        "total_xp": settings.total_xp,
    }


@router.post("/coach")
def academy_pedagogical_coach(
    payload: AcademyCoachRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> dict[str, Any]:
    return ask_academy_coach(
        db,
        user,
        mode=payload.mode,
        lesson_slug=payload.lesson_slug,
        question=payload.question,
        settings=settings,
    )
