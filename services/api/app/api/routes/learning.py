# SPDX-License-Identifier: AGPL-3.0-or-later
"""14-Lesson Beginner Tailoring Academy API (Curriculum + Per-User Progress & Quizzes)."""

from datetime import UTC, datetime
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from navic_knowledge import get_lesson, grade_lesson_quiz, list_lessons_summary
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.learning_and_ai import LessonProgress
from app.models.user import User
from app.schemas.learning_and_ai import LessonProgressUpdate, LessonQuizSubmit

router = APIRouter(prefix="/learn", tags=["14-Lesson Learning Academy"])


def _serialize_progress(row: LessonProgress | None) -> dict[str, Any]:
    if row is None:
        return {
            "status": "not_started",
            "completed_drills": [],
            "quiz_score_pct": None,
            "quiz_passed": False,
            "notes": None,
            "completed_at": None,
        }
    return {
        "status": row.status,
        "completed_drills": row.completed_drills or [],
        "quiz_score_pct": row.quiz_score_pct,
        "quiz_passed": row.quiz_passed,
        "notes": row.notes,
        "completed_at": row.completed_at.isoformat() if row.completed_at else None,
    }


@router.get("/lessons")
def list_academy_lessons(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Return all 14 beginner lessons merged with the authenticated user's persistent progress."""
    rows = db.scalars(
        select(LessonProgress).where(LessonProgress.user_id == current_user.id)
    ).all()
    progress_by_num = {r.lesson_number: r for r in rows}

    lessons = []
    completed_count = 0
    for summary in list_lessons_summary():
        prog = _serialize_progress(progress_by_num.get(summary["lesson_number"]))
        if prog["status"] == "completed":
            completed_count += 1
        lessons.append({**summary, "progress": prog})

    return {
        "total_lessons": len(lessons),
        "completed_lessons": completed_count,
        "completion_pct": round((completed_count / len(lessons)) * 100) if lessons else 0,
        "lessons": lessons,
    }


@router.get("/lessons/{lesson_number}")
def get_academy_lesson(
    lesson_number: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Return full lesson content, SVG diagram, practice drills, quiz, and user progress."""
    try:
        lesson = get_lesson(lesson_number)
    except KeyError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from None

    row = db.scalar(
        select(LessonProgress).where(
            LessonProgress.user_id == current_user.id,
            LessonProgress.lesson_number == lesson_number,
        )
    )
    return {**lesson, "progress": _serialize_progress(row)}


@router.put("/lessons/{lesson_number}/progress")
def update_lesson_progress(
    lesson_number: int,
    payload: LessonProgressUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Persist user's practice drill checkboxes, status, and personal study notes."""
    try:
        get_lesson(lesson_number)
    except KeyError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from None

    row = db.scalar(
        select(LessonProgress).where(
            LessonProgress.user_id == current_user.id,
            LessonProgress.lesson_number == lesson_number,
        )
    )
    if row is None:
        row = LessonProgress(user_id=current_user.id, lesson_number=lesson_number)
        db.add(row)

    row.status = payload.status
    row.completed_drills = sorted(set(payload.completed_drills))
    if payload.notes is not None:
        row.notes = payload.notes
    if payload.status == "completed" and row.completed_at is None:
        row.completed_at = datetime.now(UTC)
    elif payload.status != "completed":
        row.completed_at = None

    db.commit()
    db.refresh(row)
    return {"lesson_number": lesson_number, "progress": _serialize_progress(row)}


@router.post("/lessons/{lesson_number}/quiz")
def submit_lesson_quiz(
    lesson_number: int,
    payload: LessonQuizSubmit,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Grade interactive self-check quiz, return explanations, and update lesson mastery."""
    try:
        graded = grade_lesson_quiz(lesson_number, payload.answers)
    except KeyError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from None

    row = db.scalar(
        select(LessonProgress).where(
            LessonProgress.user_id == current_user.id,
            LessonProgress.lesson_number == lesson_number,
        )
    )
    if row is None:
        row = LessonProgress(user_id=current_user.id, lesson_number=lesson_number)
        db.add(row)

    row.quiz_score_pct = graded["score_pct"]
    row.quiz_passed = graded["passed"]
    if graded["passed"]:
        row.status = "completed"
        if row.completed_at is None:
            row.completed_at = datetime.now(UTC)
    elif row.status == "not_started":
        row.status = "in_progress"

    db.commit()
    db.refresh(row)
    return {**graded, "progress": _serialize_progress(row)}
