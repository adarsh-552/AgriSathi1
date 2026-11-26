from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.common.enums import NotificationType
from app.common.exceptions import forbidden, not_found
from app.modules.auth.models import User
from app.modules.markets.models import Commodity, Market, MarketPrice, PriceAlert
from app.modules.markets.repository import MarketRepository
from app.modules.markets.schemas import (
    CommodityOut,
    MarketComparisonItem,
    MarketOut,
    MarketPriceOut,
    PriceAlertCreateRequest,
    PriceAlertOut,
    PriceTrendPoint,
)
from app.modules.notifications.models import Notification


class MarketService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = MarketRepository(db)

    def list_markets(self, state: str | None = None) -> list[MarketOut]:
        return [MarketOut.model_validate(m) for m in self.repo.list_markets(state=state)]

    def list_commodities(self) -> list[CommodityOut]:
        return [CommodityOut.model_validate(c) for c in self.repo.list_commodities()]

    def list_prices(
        self,
        commodity_id: int | None = None,
        market_id: int | None = None,
        days: int = 14,
    ) -> list[MarketPriceOut]:
        rows = self.repo.query_prices(
            commodity_id=commodity_id, market_id=market_id, days=days
        )
        return [
            MarketPriceOut(
                id=mp.id,
                market_id=m.id,
                market_name_en=m.name_en,
                market_name_te=m.name_te,
                state=m.state,
                district=m.district,
                commodity_id=c.id,
                commodity_name_en=c.name_en,
                commodity_name_te=c.name_te,
                unit=c.unit,
                arrival_date=mp.arrival_date,
                min_price=mp.min_price,
                max_price=mp.max_price,
                modal_price=mp.modal_price,
                source_name=mp.source_name,
                is_demo_data=mp.is_demo_data,
            )
            for mp, m, c in rows
        ]

    def get_price_trends(
        self, commodity_id: int, market_id: int | None = None, days: int = 14
    ) -> list[PriceTrendPoint]:
        rows = self.repo.query_prices(
            commodity_id=commodity_id, market_id=market_id, days=days, limit=200
        )
        points = [
            PriceTrendPoint(
                arrival_date=mp.arrival_date,
                min_price=mp.min_price,
                max_price=mp.max_price,
                modal_price=mp.modal_price,
                market_name_en=m.name_en,
                is_demo_data=mp.is_demo_data,
            )
            for mp, m, _ in reversed(rows)
        ]
        return points

    def compare_markets(self, commodity_id: int) -> list[MarketComparisonItem]:
        rows = self.repo.get_latest_prices_by_commodity(commodity_id)
        return [
            MarketComparisonItem(
                market_id=m.id,
                market_name_en=m.name_en,
                market_name_te=m.name_te,
                state=m.state,
                arrival_date=mp.arrival_date,
                min_price=mp.min_price,
                max_price=mp.max_price,
                modal_price=mp.modal_price,
                is_demo_data=mp.is_demo_data,
            )
            for mp, m in rows
        ]

    def list_alerts(self, user: User) -> list[PriceAlertOut]:
        rows = self.repo.list_alerts(user.id)
        return [
            PriceAlertOut(
                id=a.id,
                farmer_id=a.farmer_id,
                commodity_id=c.id,
                commodity_name_en=c.name_en,
                commodity_name_te=c.name_te,
                market_id=m.id if m else None,
                market_name_en=m.name_en if m else None,
                target_price=a.target_price,
                condition=a.condition,
                is_active=a.is_active,
                last_triggered_at=a.last_triggered_at,
                created_at=a.created_at,
            )
            for a, c, m in rows
        ]

    def create_alert(
        self, user: User, payload: PriceAlertCreateRequest
    ) -> PriceAlertOut:
        commodity = self.db.get(Commodity, payload.commodity_id)
        if not commodity:
            raise not_found("Commodity")
        market = None
        if payload.market_id is not None:
            market = self.db.get(Market, payload.market_id)
            if not market:
                raise not_found("Market")

        alert = PriceAlert(
            farmer_id=user.id,
            commodity_id=commodity.id,
            market_id=market.id if market else None,
            target_price=payload.target_price,
            condition=payload.condition,
            is_active=True,
        )
        self.db.add(alert)
        self.db.flush()

        # Check immediately if latest price already satisfies the alert
        latest_q = select(MarketPrice).where(MarketPrice.commodity_id == commodity.id)
        if market:
            latest_q = latest_q.where(MarketPrice.market_id == market.id)
        latest = self.db.scalar(latest_q.order_by(MarketPrice.arrival_date.desc()).limit(1))
        if latest:
            triggered = (
                (payload.condition == "above" and latest.modal_price >= payload.target_price)
                or (payload.condition == "below" and latest.modal_price <= payload.target_price)
            )
            if triggered:
                alert.last_triggered_at = datetime.now(timezone.utc)
                self.db.add(
                    Notification(
                        user_id=user.id,
                        type=NotificationType.PRICE_ALERT.value,
                        title_en=f"Price alert matched: {commodity.name_en}",
                        title_te=f"ధర హెచ్చరిక: {commodity.name_te}",
                        message_en=(
                            f"Latest modal price is Rs.{latest.modal_price}/{commodity.unit} "
                            f"(Target {payload.condition} Rs.{payload.target_price})."
                        ),
                        message_te=(
                            f"తాజా మార్కెట్ ధర క్వింటాల్‌కు రూ.{latest.modal_price} "
                            f"(లక్ష్యం రూ.{payload.target_price})."
                        ),
                        action_url="/markets",
                        is_read=False,
                        created_at=datetime.now(timezone.utc),
                    )
                )

        self.db.commit()
        self.db.refresh(alert)
        return PriceAlertOut(
            id=alert.id,
            farmer_id=alert.farmer_id,
            commodity_id=commodity.id,
            commodity_name_en=commodity.name_en,
            commodity_name_te=commodity.name_te,
            market_id=market.id if market else None,
            market_name_en=market.name_en if market else None,
            target_price=alert.target_price,
            condition=alert.condition,
            is_active=alert.is_active,
            last_triggered_at=alert.last_triggered_at,
            created_at=alert.created_at,
        )

    def delete_alert(self, user: User, alert_id: int) -> None:
        alert = self.db.get(PriceAlert, alert_id)
        if not alert:
            raise not_found("Price alert")
        if alert.farmer_id != user.id and user.role != "admin":
            raise forbidden()
        self.db.delete(alert)
        self.db.commit()
