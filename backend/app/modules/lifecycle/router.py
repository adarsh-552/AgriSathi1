from typing import Annotated
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.common.enums import UserRole
from app.core.deps import get_current_user, require_roles
from app.db.session import get_db
from app.modules.auth.models import User
from app.modules.lifecycle.schemas import (
    FarmerCropCreateRequest,
    FarmerCropOut,
    FarmerCropStatusUpdate,
    FarmerCropTaskOut,
    FarmerCropTaskUpdateRequest,
    FarmerDashboardResponse,
)
from app.modules.lifecycle.service import LifecycleService

router = APIRouter(prefix="/lifecycle", tags=["Crop Lifecycle"])


@router.get("/dashboard", response_model=FarmerDashboardResponse)
def farmer_dashboard(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    return LifecycleService(db).get_dashboard(current_user)


@router.get("/crops", response_model=list[FarmerCropOut])
def list_my_crops(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    return LifecycleService(db).list_farmer_crops(current_user)


@router.post("/crops", response_model=FarmerCropOut, status_code=status.HTTP_201_CREATED)
def enroll_crop(
    payload: FarmerCropCreateRequest,
    current_user: Annotated[User, Depends(require_roles(UserRole.FARMER, UserRole.ADMIN))],
    db: Annotated[Session, Depends(get_db)],
):
    return LifecycleService(db).create_farmer_crop(current_user, payload)


@router.get("/crops/{farmer_crop_id}", response_model=FarmerCropOut)
def get_my_crop(
    farmer_crop_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    return LifecycleService(db).get_farmer_crop(current_user, farmer_crop_id)


@router.patch("/crops/{farmer_crop_id}", response_model=FarmerCropOut)
def update_my_crop_status(
    farmer_crop_id: int,
    payload: FarmerCropStatusUpdate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    return LifecycleService(db).update_farmer_crop_status(current_user, farmer_crop_id, payload)


@router.patch("/tasks/{task_id}", response_model=FarmerCropTaskOut)
def update_crop_task(
    task_id: int,
    payload: FarmerCropTaskUpdateRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    return LifecycleService(db).update_task(current_user, task_id, payload)
