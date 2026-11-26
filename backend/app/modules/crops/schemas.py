from pydantic import BaseModel, ConfigDict


class CropTaskOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    stage_id: int
    title_en: str
    title_te: str
    instructions_en: str | None
    instructions_te: str | None
    category: str
    offset_days: int
    is_critical: bool


class CropStageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    template_id: int
    stage_order: int
    name_en: str
    name_te: str
    start_day: int
    end_day: int
    description_en: str | None
    description_te: str | None
    tasks: list[CropTaskOut] = []


class CropRiskWindowOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    template_id: int
    pest_or_disease_en: str
    pest_or_disease_te: str
    start_day: int
    end_day: int
    severity: str
    symptoms_en: str
    symptoms_te: str
    mitigation_en: str
    mitigation_te: str


class CropTemplateOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    crop_id: int
    name_en: str
    name_te: str
    variety: str | None
    region: str
    season: str
    duration_days: int
    water_requirement: str
    soil_preference: str
    is_default: bool
    stages: list[CropStageOut] = []
    risk_windows: list[CropRiskWindowOut] = []


class CropOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    slug: str
    name_en: str
    name_te: str
    scientific_name: str | None
    category: str
    default_season: str
    description_en: str | None
    description_te: str | None
    is_active: bool
    templates: list[CropTemplateOut] = []
