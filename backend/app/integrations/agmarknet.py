from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation
import httpx
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.modules.markets.models import Commodity, DataSyncLog, Market, MarketPrice


class AgmarknetIntegrationClient:
    """
    Integration client for Government of India Open Government Data (data.gov.in)
    Agmarknet daily mandi prices API.

    When DATA_GOV_API_KEY is not configured or the upstream service is unavailable,
    this integration logs a transparent fallback notice and never fabricates live prices.
    """

    BASE_URL = "https://api.data.gov.in/resource"

    def __init__(self) -> None:
        self.settings = get_settings()

    async def sync_latest_prices(
        self,
        db: Session,
        triggered_by_user_id: int | None = None,
        limit: int = 50,
    ) -> DataSyncLog:
        started_at = datetime.now(timezone.utc)
        api_key = self.settings.DATA_GOV_API_KEY.strip()
        resource_id = self.settings.AGMARKNET_RESOURCE_ID.strip()

        if not api_key:
            log = DataSyncLog(
                provider="data.gov.in/agmarknet",
                status="demo_fallback",
                records_synced=0,
                is_demo_fallback=True,
                message=(
                    "DATA_GOV_API_KEY is not configured. Live Agmarknet fetch skipped; "
                    "existing clearly labeled demo dataset remains active."
                ),
                triggered_by=triggered_by_user_id,
                started_at=started_at,
                completed_at=datetime.now(timezone.utc),
            )
            db.add(log)
            db.commit()
            db.refresh(log)
            return log

        url = f"{self.BASE_URL}/{resource_id}"
        params = {
            "api-key": api_key,
            "format": "json",
            "limit": str(limit),
        }

        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                response = await client.get(url, params=params)
                response.raise_for_status()
                payload = response.json()

            records = payload.get("records", [])
            synced_count = 0

            for rec in records:
                market_name = (rec.get("market") or "").strip()
                state_name = (rec.get("state") or "Telangana").strip()
                district_name = (rec.get("district") or market_name).strip()
                comm_name = (rec.get("commodity") or "").strip()
                variety = (rec.get("variety") or "Standard").strip()
                if not market_name or not comm_name:
                    continue

                try:
                    min_p = Decimal(str(rec.get("min_price", "0")))
                    max_p = Decimal(str(rec.get("max_price", "0")))
                    mod_p = Decimal(str(rec.get("modal_price", "0")))
                except InvalidOperation:
                    continue

                arrival_str = rec.get("arrival_date", "")
                arrival_dt = self._parse_arrival_date(arrival_str)

                market_code = f"AG-{state_name[:3].upper()}-{market_name[:12].upper().replace(' ', '_')}"
                market = db.scalar(select(Market).where(Market.market_code == market_code))
                if not market:
                    market = Market(
                        market_code=market_code,
                        name_en=market_name,
                        name_te=market_name,
                        state=state_name,
                        district=district_name,
                    )
                    db.add(market)
                    db.flush()

                comm_code = f"AG-{comm_name[:16].upper().replace(' ', '_')}"
                commodity = db.scalar(
                    select(Commodity).where(Commodity.commodity_code == comm_code)
                )
                if not commodity:
                    commodity = Commodity(
                        commodity_code=comm_code,
                        name_en=comm_name,
                        name_te=comm_name,
                        variety=variety,
                        unit="Quintal",
                    )
                    db.add(commodity)
                    db.flush()

                existing = db.scalar(
                    select(MarketPrice).where(
                        MarketPrice.market_id == market.id,
                        MarketPrice.commodity_id == commodity.id,
                        MarketPrice.arrival_date == arrival_dt,
                    )
                )
                if existing:
                    existing.min_price = min_p
                    existing.max_price = max_p
                    existing.modal_price = mod_p
                    existing.source_name = "data.gov.in / Agmarknet"
                    existing.is_demo_data = False
                else:
                    db.add(
                        MarketPrice(
                            market_id=market.id,
                            commodity_id=commodity.id,
                            arrival_date=arrival_dt,
                            min_price=min_p,
                            max_price=max_p,
                            modal_price=mod_p,
                            source_name="data.gov.in / Agmarknet",
                            is_demo_data=False,
                        )
                    )
                synced_count += 1

            log = DataSyncLog(
                provider="data.gov.in/agmarknet",
                status="completed",
                records_synced=synced_count,
                is_demo_fallback=False,
                message=f"Synced {synced_count} live records from data.gov.in Agmarknet API.",
                triggered_by=triggered_by_user_id,
                started_at=started_at,
                completed_at=datetime.now(timezone.utc),
            )
            db.add(log)
            db.commit()
            db.refresh(log)
            return log
        except Exception as exc:
            db.rollback()
            log = DataSyncLog(
                provider="data.gov.in/agmarknet",
                status="failed",
                records_synced=0,
                is_demo_fallback=True,
                message=f"Agmarknet sync error: {str(exc)[:300]}",
                triggered_by=triggered_by_user_id,
                started_at=started_at,
                completed_at=datetime.now(timezone.utc),
            )
            db.add(log)
            db.commit()
            db.refresh(log)
            return log

    @staticmethod
    def _parse_arrival_date(raw: str) -> date:
        for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y"):
            try:
                return datetime.strptime(raw.strip(), fmt).date()
            except ValueError:
                continue
        return date.today()
