# SPDX-License-Identifier: CC-BY-SA-4.0
"""NAVIC Open Tailoring Curriculum (14 Lessons) & Offline/Optional AI Master Tailor."""

from navic_knowledge.curriculum import (
    LESSONS,
    get_lesson,
    grade_lesson_quiz,
    list_lessons_summary,
)
from navic_knowledge.master_tailor_ai import (
    AIProviderConfig,
    ask_master_tailor,
)

__all__ = [
    "AIProviderConfig",
    "LESSONS",
    "ask_master_tailor",
    "get_lesson",
    "grade_lesson_quiz",
    "list_lessons_summary",
]
