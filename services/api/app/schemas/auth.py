"""Authentication, user profile, and RBAC Pydantic schemas."""

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.core.security import SkillLevel, UserRole


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    full_name: str = Field(min_length=2, max_length=150)
    role: Literal["tailor", "boutique_staff", "learner"] = "tailor"
    skill_level: SkillLevel = SkillLevel.COMPLETE_BEGINNER
    preferred_unit: Literal["in", "cm"] = "in"
    preferred_language: Literal["en", "hi", "hinglish"] = "en"
    business_name: str | None = Field(default=None, max_length=150)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, v: EmailStr) -> str:
        return str(v).strip().lower()

    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        if not any(ch.isalpha() for ch in v) or not any(ch.isdigit() for ch in v):
            raise ValueError("Password must include at least one letter and one number.")
        return v


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, v: EmailStr) -> str:
        return str(v).strip().lower()


class RefreshRequest(BaseModel):
    refresh_token: str = Field(min_length=10)


class UserProfileUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=150)
    skill_level: SkillLevel | None = None
    preferred_unit: Literal["in", "cm"] | None = None
    preferred_language: Literal["en", "hi", "hinglish"] | None = None
    business_name: str | None = Field(default=None, max_length=150)


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email: EmailStr
    full_name: str
    role: UserRole
    skill_level: SkillLevel
    preferred_unit: Literal["in", "cm"]
    preferred_language: Literal["en", "hi", "hinglish"]
    business_name: str | None
    is_active: bool
    created_at: datetime


class AuthTokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserResponse
