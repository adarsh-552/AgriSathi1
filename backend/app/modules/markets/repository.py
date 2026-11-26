from datetime import date, timedelta
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.markets.models import Commodity, Market, MarketPrice, PriceAlert


class MarketRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_markets(self, state: str | None = None) -> list[Market]:
        stmt = select(Market).where(Market.is_active.is_(True)).order_by(Market.name_en)
        if state:
            stmt = stmt.where(Market.state == state)
        return list(self.db.scalars(stmt).all())

    def list_commodities(self) -> list[Commodity]:
        return list(self.db.scalars(select(Commodity).order_by(Commodity.name_en)).all())

    def query_prices(
        self,
        commodity_id: int | None = None,
        market_id: int | None = None,
        days: int = 14,
        limit: int = 100,
    ) -> list[tuple[MarketPrice, Market, Commodity]]:
        cutoff = date.today() - timedelta(days=days)
        stmt = (
            select(MarketPrice, Market, Commodity)
            .join(Market, MarketPrice.market_id == Market.id)
            .join(Commodity, MarketPrice.commodity_id == Commodity.id)
            .where(MarketPrice.arrival_date >= cutoff)
            .order_by(MarketPrice.arrival_date.desc(), Market.name_en.asc())
            .limit(limit)
        )
        if commodity_id:
            stmt = stmt.where(MarketPrice.commodity_id == commodity_id)
        if market_id:
            stmt = stmt.where(MarketPrice.market_id == market_id)
        return list(self.db.execute(stmt).all())

    def get_latest_prices_by_commodity(
        self, commodity_id: int
    ) -> list[tuple[MarketPrice, Market]]:
        latest_date = self.db.scalar(
            select(func.max(MarketPrice.arrival_date)).where(
                MarketPrice.commodity_id == commodity_id
            )
        )
        if not latest_date:
            return []
        stmt = (
            select(MarketPrice, Market)
            .join(Market, MarketPrice.market_id == Market.id)
            .where(
                MarketPrice.commodity_id == commodity_id,
                MarketPrice.arrival_date == latest_date,
            )
            .order_by(MarketPrice.modal_price.desc())
        )
        return list(self.db.execute(stmt).all())

    def list_alerts(self, farmer_id: int) -> list[tuple[PriceAlert, Commodity, Market | None]]:
        stmt = (
            select(PriceAlert, Commodity, Market)
            .join(Commodity, PriceAlert.commodity_id == Commodity.id)
            .outerjoin(Market, PriceAlert.market_id == Market.id)
            .where(PriceAlert.farmer_id == farmer_id)
            .order_by(PriceAlert.created_at.desc())
        )
        return list(self.db.execute(stmt).all())
