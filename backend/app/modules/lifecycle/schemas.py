from datetime import date, datetime
from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

from app.modules.crops.schemas import CropRiskWindowOut, CropStageOut


class FarmerCropCreateRequest(BaseModel):
    crop_id: int
    template_id: int
    plot_name: str = Field(min_length=2, max_length=120)
    area_acres: Decimal = Field(gt=Decimal("0"), le=Decimal("1000"))
    sowing_date: date
    notes: str | None = Field(default=None, max_length=1000)


class FarmerCropStatusUpdate(BaseModel):
    status: Literal["active", "harvested", "archived"]
    notes: str | None = Field(default=None, max_length=1000)


class FarmerCropTaskOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    farmer_crop_id: int
    stage_name_en: str
    stage_name_te: str
    title_en: str
    title_te: str
    instructions_en: str | None
    instructions_te: str | None
    category: str
    scheduled_date: date
    reminder_date: date | None
    completed_at: datetime | None
    status: str
    farmer_notes: str | None


class FarmerCropTaskUpdateRequest(BaseModel):
    status: Literal["pending", "completed", "skipped"]
    farmer_notes: str | None = Field(default=None, max_length=1000)


class FarmerCropOut(BaseModel):
    id: int
    farmer_id: int
    crop_id: int
    template_id: int
    crop_name_en: str
    crop_name_te: str
    template_name_en: str
    template_name_te: str
    plot_name: str
    area_acres: Decimal
    sowing_date: date
    expected_harvest_date: date
    status: str
    notes: str | None
    days_elapsed: int
    total_duration_days: int
    progress_percent: int
    current_stage_en: str
    current_stage_te: str
    completed_tasks: int
    total_tasks: int
    active_risks: list[CropRiskWindowOut] = []
    stages: list[CropStageOut] = []
    tasks: list[FarmerCropTaskOut] = []


class DashboardPriceSummary(BaseModel):
    commodity_name_en: str
    commodity_name_te: str
    market_name_en: str
    market_name_te: str
    arrival_date: date
    modal_price: Decimal
    unit: str
    is_demo_data: bool


class DashboardSchemeSummary(BaseModel):
    id: int
    title_en: str
    title_te: str
    scope: str
    benefit_amount_desc: str
    is_demo_data: bool


class DashboardQuestionSummary(BaseModel):
    id: int
    title: str
    category: str
    status: str
    created_at: datetime


class DashboardNotificationSummary(BaseModel):
    id: int
    type: str
    title_en: str
    title_te: str
    message_en: str
    message_te: str
    is_read: bool
    created_at: datetime


class FarmerDashboardResponse(BaseModel):
    active_crops: list[FarmerCropOut]
    todays_tasks: list[FarmerCropTaskOut]
    upcoming_reminders: list[FarmerCropTaskOut]
    latest_prices: list[DashboardPriceSummary]
    schemes: list[DashboardSchemeSummary]
    recent_questions: list[DashboardQuestionSummary]
    notifications: list[DashboardNotificationSummary]
    unread_notifications_count: int
