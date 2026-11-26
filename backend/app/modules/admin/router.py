from typing import Annotated
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.common.enums import UserRole
from app.core.deps import require_roles
from app.db.session import get_db
from app.integrations.agmarknet import AgmarknetIntegrationClient
from app.modules.admin.schemas import (
    AdminCropTemplateCreate,
    AdminDashboardStats,
    AdminSchemeCreate,
    AdminUserOut,
    AdminUserUpdateRequest,
    AuditLogOut,
    DataSyncLogOut,
)
from app.modules.admin.service import AdminService
from app.modules.auth.models import User
from app.modules.crops.schemas import CropTemplateOut
from app.modules.schemes.schemas import GovernmentSchemeOut

router = APIRouter(prefix="/admin", tags=["Administration"])


@router.get("/stats", response_model=AdminDashboardStats)
def get_admin_stats(
    _admin: Annotated[User, Depends(require_roles(UserRole.ADMIN))],
    db: Annotated[Session, Depends(get_db)],
):
    return AdminService(db).get_stats()


@router.get("/users", response_model=list[AdminUserOut])
def list_users(
    _admin: Annotated[User, Depends(require_roles(UserRole.ADMIN))],
    db: Annotated[Session, Depends(get_db)],
    role: str | None = Query(default=None),
):
    return AdminService(db).list_users(role=role)


@router.patch("/users/{user_id}", response_model=AdminUserOut)
def update_user(
    user_id: int,
    payload: AdminUserUpdateRequest,
    admin: Annotated[User, Depends(require_roles(UserRole.ADMIN))],
    db: Annotated[Session, Depends(get_db)],
):
    return AdminService(db).update_user(admin, user_id, payload)


@router.post("/crop-templates", response_model=CropTemplateOut, status_code=status.HTTP_201_CREATED)
def create_crop_template(
    payload: AdminCropTemplateCreate,
    admin: Annotated[User, Depends(require_roles(UserRole.ADMIN))],
    db: Annotated[Session, Depends(get_db)],
):
    return AdminService(db).create_crop_template(admin, payload)


@router.post("/schemes", response_model=GovernmentSchemeOut, status_code=status.HTTP_201_CREATED)
def create_scheme(
    payload: AdminSchemeCreate,
    admin: Annotated[User, Depends(require_roles(UserRole.ADMIN))],
    db: Annotated[Session, Depends(get_db)],
):
    return AdminService(db).create_scheme(admin, payload)


@router.post("/markets/sync", response_model=DataSyncLogOut)
async def trigger_market_sync(
    admin: Annotated[User, Depends(require_roles(UserRole.ADMIN))],
    db: Annotated[Session, Depends(get_db)],
):
    client = AgmarknetIntegrationClient()
    log = await client.sync_latest_prices(db, triggered_by_user_id=admin.id)
    return DataSyncLogOut.model_validate(log)


@router.get("/sync-logs", response_model=list[DataSyncLogOut])
def get_sync_logs(
    _admin: Annotated[User, Depends(require_roles(UserRole.ADMIN))],
    db: Annotated[Session, Depends(get_db)],
):
    return AdminService(db).list_sync_logs()


@router.get("/audit-logs", response_model=list[AuditLogOut])
def get_audit_logs(
    _admin: Annotated[User, Depends(require_roles(UserRole.ADMIN))],
    db: Annotated[Session, Depends(get_db)],
):
    return AdminService(db).list_audit_logs()
