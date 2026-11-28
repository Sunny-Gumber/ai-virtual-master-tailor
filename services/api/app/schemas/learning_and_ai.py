# SPDX-License-Identifier: AGPL-3.0-or-later
"""Pydantic schemas for the 14-Lesson Learning Academy & Optional AI Master Tailor."""

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class LessonProgressUpdate(BaseModel):
    status: Literal["not_started", "in_progress", "completed"] = "in_progress"
    completed_drills: list[int] = Field(default_factory=list)
    notes: str | None = Field(default=None, max_length=2000)


class LessonQuizSubmit(BaseModel):
    answers: dict[str, int] = Field(default_factory=dict)


class AISettingsUpdate(BaseModel):
    provider: Literal["offline", "ollama", "openai_compatible"] = "offline"
    base_url: str | None = Field(default=None, max_length=255)
    model_name: str | None = Field(default=None, max_length=120)
    api_key: str | None = Field(default=None, max_length=256)
    clear_api_key: bool = False


class AISettingsResponse(BaseModel):
    provider: Literal["offline", "ollama", "openai_compatible"]
    base_url: str | None
    model_name: str | None
    has_api_key: bool


class AssistantAskRequest(BaseModel):
    question: str = Field(min_length=2, max_length=2000)
    pattern_run_id: UUID | None = None


class AssistantMessageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    pattern_run_id: UUID | None
    role: str
    content: str
    provider_used: str
    model_used: str | None
    verified_facts_json: list[str]
    created_at: datetime
