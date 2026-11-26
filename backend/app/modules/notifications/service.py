from sqlalchemy.orm import Session

from app.common.exceptions import forbidden, not_found
from app.modules.auth.models import User
from app.modules.notifications.models import Notification
from app.modules.notifications.repository import NotificationRepository
from app.modules.notifications.schemas import NotificationListResponse, NotificationOut


class NotificationService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = NotificationRepository(db)

    def list_notifications(self, user: User) -> NotificationListResponse:
        rows = self.repo.list_for_user(user.id)
        unread = self.repo.unread_count(user.id)
        return NotificationListResponse(
            items=[NotificationOut.model_validate(n) for n in rows],
            unread_count=unread,
        )

    def mark_read(self, user: User, notification_id: int) -> NotificationOut:
        n = self.db.get(Notification, notification_id)
        if not n:
            raise not_found("Notification")
        if n.user_id != user.id:
            raise forbidden()
        n.is_read = True
        self.db.commit()
        self.db.refresh(n)
        return NotificationOut.model_validate(n)

    def mark_all_read(self, user: User) -> None:
        self.repo.mark_all_read(user.id)
        self.db.commit()
