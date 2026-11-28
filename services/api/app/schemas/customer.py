"""Customer profile Pydantic schemas."""

from datetime import datetime
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field

GenderPreference = Literal[
    "indian_womens",
    "western_womens",
    "mens",
    "children",
    "unisex",
]
AgeGroup = Literal["infant", "child", "teen", "adult", "senior"]
FittingPreference = Literal["snug", "fitted", "regular", "comfort", "loose"]


class CustomerCreate(BaseModel):
    full_name: str = Field(min_length=1, max_length=150)
    phone: str | None = Field(default=None, max_length=32)
    email: EmailStr | None = None
    gender_preference: GenderPreference = "indian_womens"
    age_group: AgeGroup = "adult"
    fitting_preference: FittingPreference = "regular"
    fitting_notes: str | None = Field(default=None, max_length=4000)
    extension_metadata: dict[str, Any] = Field(default_factory=dict)


class CustomerUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=1, max_length=150)
    phone: str | None = Field(default=None, max_length=32)
    email: EmailStr | None = None
    gender_preference: GenderPreference | None = None
    age_group: AgeGroup | None = None
    fitting_preference: FittingPreference | None = None
    fitting_notes: str | None = Field(default=None, max_length=4000)
    is_archived: bool | None = None
    extension_metadata: dict[str, Any] | None = None


class CustomerResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    owner_user_id: UUID
    full_name: str
    phone: str | None
    email: str | None
    gender_preference: str
    age_group: str
    fitting_preference: str
    fitting_notes: str | None
    extension_metadata: dict[str, Any]
    is_archived: bool
    measurement_count: int = 0
    latest_measurement_at: datetime | None = None
    created_at: datetime
    updated_at: datetime
