from datetime import date, datetime
from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class MarketOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    market_code: str
    name_en: str
    name_te: str
    state: str
    district: str
    is_active: bool


class CommodityOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    commodity_code: str
    name_en: str
    name_te: str
    variety: str | None
    unit: str


class MarketPriceOut(BaseModel):
    id: int
    market_id: int
    market_name_en: str
    market_name_te: str
    state: str
    district: str
    commodity_id: int
    commodity_name_en: str
    commodity_name_te: str
    unit: str
    arrival_date: date
    min_price: Decimal
    max_price: Decimal
    modal_price: Decimal
    source_name: str
    is_demo_data: bool


class PriceTrendPoint(BaseModel):
    arrival_date: date
    min_price: Decimal
    max_price: Decimal
    modal_price: Decimal
    market_name_en: str
    is_demo_data: bool


class MarketComparisonItem(BaseModel):
    market_id: int
    market_name_en: str
    market_name_te: str
    state: str
    arrival_date: date
    min_price: Decimal
    max_price: Decimal
    modal_price: Decimal
    is_demo_data: bool


class PriceAlertCreateRequest(BaseModel):
    commodity_id: int
    market_id: int | None = None
    target_price: Decimal = Field(gt=Decimal("0"), le=Decimal("999999"))
    condition: Literal["above", "below"] = "above"


class PriceAlertOut(BaseModel):
    id: int
    farmer_id: int
    commodity_id: int
    commodity_name_en: str
    commodity_name_te: str
    market_id: int | None
    market_name_en: str | None
    target_price: Decimal
    condition: str
    is_active: bool
    last_triggered_at: datetime | None
    created_at: datetime
