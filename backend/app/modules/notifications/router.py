from typing import Annotated
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.common.schemas import MessageResponse
from app.core.deps import get_current_user
from app.db.session import get_db
from app.modules.auth.models import User
from app.modules.notifications.schemas import NotificationListResponse, NotificationOut
from app.modules.notifications.service import NotificationService

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.get("", response_model=NotificationListResponse)
def list_notifications(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    return NotificationService(db).list_notifications(current_user)


@router.patch("/{notification_id}/read", response_model=NotificationOut)
def mark_notification_read(
    notification_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    return NotificationService(db).mark_read(current_user, notification_id)


@router.post("/read-all", response_model=MessageResponse)
def mark_all_notifications_read(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    NotificationService(db).mark_all_read(current_user)
    return MessageResponse(message="All notifications marked as read")
