from datetime import date, datetime
from typing import Literal
from pydantic import AnyHttpUrl, BaseModel, ConfigDict, Field


class AdminDashboardStats(BaseModel):
    total_farmers: int
    total_experts: int
    total_active_crops: int
    pending_articles: int
    total_questions: int
    answered_questions: int
    resolved_questions: int
    total_schemes: int


class AdminUserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    full_name: str
    phone: str | None
    role: str
    preferred_language: str
    is_active: bool
    is_verified: bool
    created_at: datetime


class AdminUserUpdateRequest(BaseModel):
    role: Literal["farmer", "expert", "admin"] | None = None
    is_active: bool | None = None
    is_verified: bool | None = None


class AdminCropTemplateCreate(BaseModel):
    crop_id: int
    name_en: str = Field(min_length=3, max_length=150)
    name_te: str = Field(min_length=2, max_length=150)
    variety: str | None = Field(default=None, max_length=100)
    region: str = Field(default="Telangana & AP", max_length=100)
    season: Literal["kharif", "rabi", "zaid", "perennial"]
    duration_days: int = Field(ge=15, le=400)
    water_requirement: str = Field(default="Moderate", max_length=80)
    soil_preference: str = Field(default="Loamy", max_length=120)


class AdminSchemeCreate(BaseModel):
    scheme_code: str = Field(min_length=3, max_length=64)
    title_en: str = Field(min_length=3, max_length=200)
    title_te: str = Field(min_length=2, max_length=200)
    scope: Literal["central", "state"]
    state: str | None = Field(default=None, max_length=100)
    department_en: str = Field(min_length=2, max_length=180)
    summary_en: str = Field(min_length=10, max_length=2000)
    summary_te: str = Field(min_length=5, max_length=2000)
    benefit_amount_desc: str = Field(min_length=2, max_length=200)
    required_documents_en: str = Field(min_length=3, max_length=1000)
    required_documents_te: str = Field(min_length=3, max_length=1000)
    application_instructions_en: str = Field(min_length=5, max_length=1500)
    application_instructions_te: str = Field(min_length=5, max_length=1500)
    official_url: AnyHttpUrl
    last_verified_date: date
    is_demo_data: bool = True


class DataSyncLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    provider: str
    status: str
    records_synced: int
    is_demo_fallback: bool
    message: str | None
    triggered_by: int | None
    started_at: datetime
    completed_at: datetime | None


class AuditLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    actor_id: int | None
    action: str
    entity_type: str
    entity_id: str | None
    details: str | None
    ip_address: str | None
    created_at: datetime
