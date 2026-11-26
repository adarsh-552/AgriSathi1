from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.modules.schemes.models import GovernmentScheme, SchemeApplication


class SchemeRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_schemes(
        self, scope: str | None = None, state: str | None = None
    ) -> list[GovernmentScheme]:
        stmt = (
            select(GovernmentScheme)
            .where(GovernmentScheme.is_active.is_(True))
            .options(selectinload(GovernmentScheme.eligibility_rules))
            .order_by(GovernmentScheme.scope.asc(), GovernmentScheme.title_en.asc())
        )
        if scope:
            stmt = stmt.where(GovernmentScheme.scope == scope)
        if state:
            stmt = stmt.where(
                (GovernmentScheme.state == state) | (GovernmentScheme.state.is_(None))
            )
        return list(self.db.scalars(stmt).all())

    def get_scheme(self, scheme_id: int) -> GovernmentScheme | None:
        stmt = (
            select(GovernmentScheme)
            .where(GovernmentScheme.id == scheme_id)
            .options(selectinload(GovernmentScheme.eligibility_rules))
        )
        return self.db.scalar(stmt)

    def list_applications(self, farmer_id: int) -> list[SchemeApplication]:
        return list(
            self.db.scalars(
                select(SchemeApplication).where(SchemeApplication.farmer_id == farmer_id)
            ).all()
        )
