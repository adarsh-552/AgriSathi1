from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.common.enums import ApplicationStatus
from app.common.exceptions import not_found
from app.modules.auth.models import User
from app.modules.schemes.models import SchemeApplication
from app.modules.schemes.repository import SchemeRepository
from app.modules.schemes.schemas import (
    EligibilityCheckRequest,
    EligibilityCheckResult,
    GovernmentSchemeOut,
    SchemeApplicationOut,
    SchemeApplicationRequest,
)


class SchemeService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = SchemeRepository(db)

    def list_schemes(
        self, scope: str | None = None, state: str | None = None
    ) -> list[GovernmentSchemeOut]:
        return [
            GovernmentSchemeOut.model_validate(s)
            for s in self.repo.list_schemes(scope=scope, state=state)
        ]

    def get_scheme(self, scheme_id: int) -> GovernmentSchemeOut:
        scheme = self.repo.get_scheme(scheme_id)
        if not scheme:
            raise not_found("Government scheme")
        return GovernmentSchemeOut.model_validate(scheme)

    def check_eligibility(
        self, payload: EligibilityCheckRequest
    ) -> list[EligibilityCheckResult]:
        schemes = self.repo.list_schemes()
        results: list[EligibilityCheckResult] = []
        for s in schemes:
            eligible = True
            reasons: list[str] = []

            if s.scope == "state" and s.state and s.state.lower() != payload.state.strip().lower():
                eligible = False
                reasons.append(f"Restricted to {s.state} residents")

            for rule in s.eligibility_rules:
                if (
                    rule.allowed_state
                    and rule.allowed_state.lower() != payload.state.strip().lower()
                ):
                    eligible = False
                    reasons.append(f"Requires state: {rule.allowed_state}")
                if rule.min_land_acres is not None and payload.land_size_acres < rule.min_land_acres:
                    eligible = False
                    reasons.append(f"Minimum land required: {rule.min_land_acres} acres")
                if rule.max_land_acres is not None and payload.land_size_acres > rule.max_land_acres:
                    eligible = False
                    reasons.append(f"Maximum land cap: {rule.max_land_acres} acres")
                if (
                    rule.farmer_category
                    and rule.farmer_category.lower() != payload.farmer_category.strip().lower()
                ):
                    reasons.append(f"Preferred category: {rule.farmer_category}")

            if eligible and not reasons:
                reasons.append("Matches state and landholding criteria")

            results.append(
                EligibilityCheckResult(
                    scheme=GovernmentSchemeOut.model_validate(s),
                    eligible=eligible,
                    reasons=reasons,
                )
            )
        return results

    def list_applications(self, user: User) -> list[SchemeApplicationOut]:
        return [
            SchemeApplicationOut.model_validate(a)
            for a in self.repo.list_applications(user.id)
        ]

    def upsert_application(
        self, user: User, scheme_id: int, payload: SchemeApplicationRequest
    ) -> SchemeApplicationOut:
        scheme = self.repo.get_scheme(scheme_id)
        if not scheme:
            raise not_found("Government scheme")

        app = self.db.scalar(
            select(SchemeApplication).where(
                SchemeApplication.farmer_id == user.id,
                SchemeApplication.scheme_id == scheme_id,
            )
        )
        now = datetime.now(timezone.utc)
        if not app:
            app = SchemeApplication(
                farmer_id=user.id,
                scheme_id=scheme_id,
                status=payload.status,
                reference_number=payload.reference_number,
                notes=payload.notes,
                applied_at=now if payload.status == ApplicationStatus.APPLIED.value else None,
            )
            self.db.add(app)
        else:
            app.status = payload.status
            if payload.reference_number is not None:
                app.reference_number = payload.reference_number
            if payload.notes is not None:
                app.notes = payload.notes
            if payload.status == ApplicationStatus.APPLIED.value and not app.applied_at:
                app.applied_at = now

        self.db.commit()
        self.db.refresh(app)
        return SchemeApplicationOut.model_validate(app)
