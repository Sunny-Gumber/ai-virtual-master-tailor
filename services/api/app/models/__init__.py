"""ORM model exports for Alembic metadata discovery."""

from app.models.audit_log import AuditLog
from app.models.base import Base
from app.models.customer import Customer
from app.models.learning_and_ai import AssistantMessage, LessonProgress, UserAISettings
from app.models.measurement import CustomFieldDefinition, MeasurementHistory, MeasurementRecord
from app.models.pattern_run import PatternRun
from app.models.user import User

__all__ = [
    "AssistantMessage",
    "AuditLog",
    "Base",
    "CustomFieldDefinition",
    "Customer",
    "LessonProgress",
    "MeasurementHistory",
    "MeasurementRecord",
    "PatternRun",
    "User",
    "UserAISettings",
]
