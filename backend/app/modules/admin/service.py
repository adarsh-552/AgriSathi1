from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.common.exceptions import bad_request, not_found
from app.modules.admin.models import AuditLog
from app.modules.admin.repository import AdminRepository
from app.modules.admin.schemas import (
    AdminCropTemplateCreate,
    AdminDashboardStats,
    AdminSchemeCreate,
    AdminUserOut,
    AdminUserUpdateRequest,
    AuditLogOut,
    DataSyncLogOut,
)
from app.modules.auth.models import User
from app.modules.crops.models import Crop, CropTemplate
from app.modules.crops.schemas import CropTemplateOut
from app.modules.schemes.models import GovernmentScheme
from app.modules.schemes.schemas import GovernmentSchemeOut


class AdminService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = AdminRepository(db)

    def get_stats(self) -> AdminDashboardStats:
        return AdminDashboardStats(**self.repo.get_counts())

    def list_users(self, role: str | None = None) -> list[AdminUserOut]:
        return [AdminUserOut.model_validate(u) for u in self.repo.list_users(role=role)]

    def update_user(
        self, actor: User, user_id: int, payload: AdminUserUpdateRequest
    ) -> AdminUserOut:
        target = self.db.get(User, user_id)
        if not target:
            raise not_found("User")
        if payload.role is not None:
            target.role = payload.role
        if payload.is_active is not None:
            if target.id == actor.id and not payload.is_active:
                raise bad_request("Administrators cannot deactivate their own account")
            target.is_active = payload.is_active
        if payload.is_verified is not None:
            target.is_verified = payload.is_verified

        self.db.add(
            AuditLog(
                actor_id=actor.id,
                action="admin_user_updated",
                entity_type="user",
                entity_id=str(target.id),
                details=f"role={target.role}, is_active={target.is_active}, is_verified={target.is_verified}",
                created_at=datetime.now(timezone.utc),
            )
        )
        self.db.commit()
        self.db.refresh(target)
        return AdminUserOut.model_validate(target)

    def create_crop_template(
        self, actor: User, payload: AdminCropTemplateCreate
    ) -> CropTemplateOut:
        crop = self.db.get(Crop, payload.crop_id)
        if not crop:
            raise not_found("Crop")

        tpl = CropTemplate(
            crop_id=crop.id,
            name_en=payload.name_en.strip(),
            name_te=payload.name_te.strip(),
            variety=payload.variety,
            region=payload.region,
            season=payload.season,
            duration_days=payload.duration_days,
            water_requirement=payload.water_requirement,
            soil_preference=payload.soil_preference,
            is_default=False,
        )
        self.db.add(tpl)
        self.db.flush()
        self.db.add(
            AuditLog(
                actor_id=actor.id,
                action="crop_template_created",
                entity_type="crop_template",
                entity_id=str(tpl.id),
                details=f"crop_id={crop.id}, name={tpl.name_en}",
                created_at=datetime.now(timezone.utc),
            )
        )
        self.db.commit()
        self.db.refresh(tpl)
        return CropTemplateOut.model_validate(tpl)

    def create_scheme(
        self, actor: User, payload: AdminSchemeCreate
    ) -> GovernmentSchemeOut:
        existing = self.db.scalar(
            select(GovernmentScheme).where(
                GovernmentScheme.scheme_code == payload.scheme_code.strip()
            )
        )
        if existing:
            raise bad_request("Scheme code already exists")

        scheme = GovernmentScheme(
            scheme_code=payload.scheme_code.strip().upper(),
            title_en=payload.title_en.strip(),
            title_te=payload.title_te.strip(),
            scope=payload.scope,
            state=payload.state,
            department_en=payload.department_en.strip(),
            summary_en=payload.summary_en.strip(),
            summary_te=payload.summary_te.strip(),
            benefit_amount_desc=payload.benefit_amount_desc.strip(),
            required_documents_en=payload.required_documents_en.strip(),
            required_documents_te=payload.required_documents_te.strip(),
            application_instructions_en=payload.application_instructions_en.strip(),
            application_instructions_te=payload.application_instructions_te.strip(),
            official_url=str(payload.official_url),
            last_verified_date=payload.last_verified_date,
            is_demo_data=payload.is_demo_data,
            is_active=True,
        )
        self.db.add(scheme)
        self.db.flush()
        self.db.add(
            AuditLog(
                actor_id=actor.id,
                action="government_scheme_created",
                entity_type="government_scheme",
                entity_id=str(scheme.id),
                details=f"code={scheme.scheme_code}",
                created_at=datetime.now(timezone.utc),
            )
        )
        self.db.commit()
        self.db.refresh(scheme)
        return GovernmentSchemeOut.model_validate(scheme)

    def list_sync_logs(self) -> list[DataSyncLogOut]:
        return [DataSyncLogOut.model_validate(l) for l in self.repo.list_sync_logs()]

    def list_audit_logs(self) -> list[AuditLogOut]:
        return [AuditLogOut.model_validate(l) for l in self.repo.list_audit_logs()]
