"""Barista Academy endpoints: localized curriculum, interactive quiz grading, progress, and defect-linked recommendations."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.progression import AcademyProgress
from app.models.user import User, UserProfile
from app.schemas.progression import QuizSubmission
from app.services.academy_content import (
    ACADEMY_LESSONS,
    get_recommended_lesson_slugs_for_user,
)

router = APIRouter(prefix="/academy", tags=["academy"])


@router.get("/lessons")
def list_academy_lessons(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    profile = db.get(UserProfile, user.id)
    locale = "en" if (profile and profile.locale == "en") else "fr"

    progress_rows = list(
        db.scalars(select(AcademyProgress).where(AcademyProgress.user_id == user.id))
    )
    progress_by_slug = {p.lesson_slug: p for p in progress_rows}
    recommended = get_recommended_lesson_slugs_for_user(db, user.id)
    rec_map = {r["slug"]: r["reason_defect"] for r in recommended}

    lessons = []
    completed_count = 0
    for item in ACADEMY_LESSONS:
        content = item[locale]
        prog = progress_by_slug.get(item["slug"])
        is_completed = bool(prog and prog.completed)
        if is_completed:
            completed_count += 1
        lessons.append(
            {
                "slug": item["slug"],
                "track": item["track"],
                "order": item["order"],
                "duration_min": item["duration_min"],
                "title": content["title"],
                "summary": content["summary"],
                "sections": content["sections"],
                "example": content["example"],
                "exercise": content["exercise"],
                "sources": content["sources"],
                "quiz": [
                    {
                        "question": q["question"],
                        "options": q["options"],
                        "explanation": q["explanation"],
                    }
                    for q in content["quiz"]
                ],
                "completed": is_completed,
                "quiz_score": prog.quiz_score if prog else None,
                "quiz_total": prog.quiz_total if prog else len(content["quiz"]),
                "recommended_reason": rec_map.get(item["slug"]),
            }
        )

    return {
        "total_lessons": len(lessons),
        "completed_lessons": completed_count,
        "recommended": recommended,
        "lessons": lessons,
    }


@router.post("/lessons/{slug}/submit-quiz")
def submit_academy_quiz(
    slug: str,
    payload: QuizSubmission,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    lesson = next((item for item in ACADEMY_LESSONS if item["slug"] == slug), None)
    if lesson is None:
        raise HTTPException(status_code=404, detail="Lesson not found.")

    profile = db.get(UserProfile, user.id)
    locale = "en" if (profile and profile.locale == "en") else "fr"
    quiz = lesson[locale]["quiz"]

    if len(payload.answers) != len(quiz):
        raise HTTPException(status_code=400, detail="Number of answers does not match quiz length.")

    score = 0
    feedback = []
    for idx, q in enumerate(quiz):
        correct = payload.answers[idx] == q["answer_index"]
        if correct:
            score += 1
        feedback.append(
            {
                "question_index": idx,
                "correct": correct,
                "correct_index": q["answer_index"],
                "explanation": q["explanation"],
            }
        )

    passed = score == len(quiz)
    prog = db.scalar(
        select(AcademyProgress).where(
            AcademyProgress.user_id == user.id, AcademyProgress.lesson_slug == slug
        )
    )
    if prog is None:
        prog = AcademyProgress(user_id=user.id, lesson_slug=slug)
    prog.quiz_score = max(score, prog.quiz_score or 0)
    prog.quiz_total = len(quiz)
    if passed:
        prog.completed = True
        prog.completed_at = datetime.now(UTC)
    db.add(prog)
    db.commit()

    return {
        "slug": slug,
        "score": score,
        "total": len(quiz),
        "passed": passed,
        "completed": prog.completed,
        "feedback": feedback,
    }
