from typing import Annotated
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.common.schemas import MessageResponse
from app.core.deps import get_current_user
from app.db.session import get_db
from app.modules.auth.models import User
from app.modules.markets.schemas import (
    CommodityOut,
    MarketComparisonItem,
    MarketOut,
    MarketPriceOut,
    PriceAlertCreateRequest,
    PriceAlertOut,
    PriceTrendPoint,
)
from app.modules.markets.service import MarketService

router = APIRouter(prefix="/markets", tags=["Mandi Markets"])


@router.get("", response_model=list[MarketOut])
def list_markets(
    db: Annotated[Session, Depends(get_db)],
    state: str | None = Query(default=None),
):
    return MarketService(db).list_markets(state=state)


@router.get("/commodities", response_model=list[CommodityOut])
def list_commodities(db: Annotated[Session, Depends(get_db)]):
    return MarketService(db).list_commodities()


@router.get("/prices", response_model=list[MarketPriceOut])
def list_prices(
    db: Annotated[Session, Depends(get_db)],
    commodity_id: int | None = Query(default=None),
    market_id: int | None = Query(default=None),
    days: int = Query(default=14, ge=1, le=90),
):
    return MarketService(db).list_prices(
        commodity_id=commodity_id, market_id=market_id, days=days
    )


@router.get("/trends", response_model=list[PriceTrendPoint])
def get_price_trends(
    commodity_id: int,
    db: Annotated[Session, Depends(get_db)],
    market_id: int | None = Query(default=None),
    days: int = Query(default=14, ge=1, le=90),
):
    return MarketService(db).get_price_trends(
        commodity_id=commodity_id, market_id=market_id, days=days
    )


@router.get("/compare", response_model=list[MarketComparisonItem])
def compare_markets(
    commodity_id: int,
    db: Annotated[Session, Depends(get_db)],
):
    return MarketService(db).compare_markets(commodity_id=commodity_id)


@router.get("/alerts", response_model=list[PriceAlertOut])
def list_price_alerts(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    return MarketService(db).list_alerts(current_user)


@router.post("/alerts", response_model=PriceAlertOut, status_code=status.HTTP_201_CREATED)
def create_price_alert(
    payload: PriceAlertCreateRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    return MarketService(db).create_alert(current_user, payload)


@router.delete("/alerts/{alert_id}", response_model=MessageResponse)
def delete_price_alert(
    alert_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    MarketService(db).delete_alert(current_user, alert_id)
    return MessageResponse(message="Price alert deleted")
