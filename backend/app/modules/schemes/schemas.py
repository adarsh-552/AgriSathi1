from datetime import date, datetime
from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class SchemeEligibilityRuleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    allowed_state: str | None
    min_land_acres: Decimal | None
    max_land_acres: Decimal | None
    farmer_category: str | None
    rule_description_en: str
    rule_description_te: str


class GovernmentSchemeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    scheme_code: str
    title_en: str
    title_te: str
    scope: str
    state: str | None
    department_en: str
    summary_en: str
    summary_te: str
    benefit_amount_desc: str
    required_documents_en: str
    required_documents_te: str
    application_instructions_en: str
    application_instructions_te: str
    official_url: str
    last_verified_date: date
    is_demo_data: bool
    is_active: bool
    eligibility_rules: list[SchemeEligibilityRuleOut] = []


class EligibilityCheckRequest(BaseModel):
    state: str = Field(min_length=2, max_length=100)
    land_size_acres: Decimal = Field(ge=Decimal("0"), le=Decimal("10000"))
    farmer_category: str = Field(default="small", max_length=64)


class EligibilityCheckResult(BaseModel):
    scheme: GovernmentSchemeOut
    eligible: bool
    reasons: list[str]


class SchemeApplicationRequest(BaseModel):
    status: Literal["interested", "applied", "approved", "rejected"] = "interested"
    reference_number: str | None = Field(default=None, max_length=100)
    notes: str | None = Field(default=None, max_length=1000)


class SchemeApplicationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    farmer_id: int
    scheme_id: int
    status: str
    reference_number: str | None
    notes: str | None
    applied_at: datetime | None
