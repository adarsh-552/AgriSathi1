from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class FarmerProfileOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    state: str
    district: str
    mandal_or_village: str | None
    land_size_acres: Decimal
    soil_type: str | None
    irrigation_source: str | None
    farmer_category: str


class ExpertProfileOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    specialization: str
    qualification: str | None
    experience_years: int
    organization: str | None
    bio: str | None
    verified_badge: bool


class ProfileResponse(BaseModel):
    id: int
    email: str
    full_name: str
    phone: str | None
    role: str
    preferred_language: str
    farmer_profile: FarmerProfileOut | None = None
    expert_profile: ExpertProfileOut | None = None


class ProfileUpdateRequest(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=150)
    phone: str | None = Field(default=None, max_length=20)
    preferred_language: Literal["en", "te"] | None = None
    state: str | None = Field(default=None, max_length=100)
    district: str | None = Field(default=None, max_length=100)
    mandal_or_village: str | None = Field(default=None, max_length=150)
    land_size_acres: Decimal | None = Field(default=None, ge=Decimal("0.01"), le=Decimal("10000"))
    soil_type: str | None = Field(default=None, max_length=80)
    irrigation_source: str | None = Field(default=None, max_length=80)
    farmer_category: str | None = Field(default=None, max_length=50)
    specialization: str | None = Field(default=None, max_length=150)
    qualification: str | None = Field(default=None, max_length=150)
    experience_years: int | None = Field(default=None, ge=0, le=70)
    organization: str | None = Field(default=None, max_length=200)
    bio: str | None = Field(default=None, max_length=2000)
