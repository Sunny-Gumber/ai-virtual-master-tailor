"""User account model with RBAC role, NAVIC skill level, and display preferences."""

from sqlalchemy import Boolean, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.security import SkillLevel, UserRole
from app.models.base import Base, TimestampUUIDMixin


class User(TimestampUUIDMixin, Base):
    __tablename__ = "users"

    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str] = mapped_column(String(150), nullable=False)
    role: Mapped[str] = mapped_column(String(32), default=UserRole.TAILOR.value, nullable=False)
    skill_level: Mapped[str] = mapped_column(
        String(32), default=SkillLevel.COMPLETE_BEGINNER.value, nullable=False
    )
    preferred_unit: Mapped[str] = mapped_column(String(4), default="in", nullable=False)
    preferred_language: Mapped[str] = mapped_column(String(16), default="en", nullable=False)
    business_name: Mapped[str | None] = mapped_column(String(150), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    customers = relationship("Customer", back_populates="owner", cascade="all, delete-orphan")
    custom_field_definitions = relationship(
        "CustomFieldDefinition", back_populates="owner", cascade="all, delete-orphan"
    )
