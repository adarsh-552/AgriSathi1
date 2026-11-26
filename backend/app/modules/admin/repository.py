from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.common.enums import ArticleStatus, FarmerCropStatus, QuestionStatus, UserRole
from app.modules.admin.models import AuditLog
from app.modules.auth.models import User
from app.modules.knowledge.models import KnowledgeArticle
from app.modules.lifecycle.models import FarmerCrop
from app.modules.markets.models import DataSyncLog
from app.modules.questions.models import FarmerQuestion
from app.modules.schemes.models import GovernmentScheme


class AdminRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_counts(self) -> dict[str, int]:
        return {
            "total_farmers": self.db.scalar(
                select(func.count(User.id)).where(User.role == UserRole.FARMER.value)
            )
            or 0,
            "total_experts": self.db.scalar(
                select(func.count(User.id)).where(User.role == UserRole.EXPERT.value)
            )
            or 0,
            "total_active_crops": self.db.scalar(
                select(func.count(FarmerCrop.id)).where(
                    FarmerCrop.status == FarmerCropStatus.ACTIVE.value
                )
            )
            or 0,
            "pending_articles": self.db.scalar(
                select(func.count(KnowledgeArticle.id)).where(
                    KnowledgeArticle.status.in_(
                        [ArticleStatus.DRAFT.value, ArticleStatus.IN_REVIEW.value]
                    )
                )
            )
            or 0,
            "total_questions": self.db.scalar(select(func.count(FarmerQuestion.id))) or 0,
            "answered_questions": self.db.scalar(
                select(func.count(FarmerQuestion.id)).where(
                    FarmerQuestion.status == QuestionStatus.ANSWERED.value
                )
            )
            or 0,
            "resolved_questions": self.db.scalar(
                select(func.count(FarmerQuestion.id)).where(
                    FarmerQuestion.status == QuestionStatus.RESOLVED.value
                )
            )
            or 0,
            "total_schemes": self.db.scalar(select(func.count(GovernmentScheme.id))) or 0,
        }

    def list_users(self, role: str | None = None, limit: int = 100) -> list[User]:
        stmt = select(User).order_by(User.created_at.desc()).limit(limit)
        if role:
            stmt = stmt.where(User.role == role)
        return list(self.db.scalars(stmt).all())

    def list_sync_logs(self, limit: int = 50) -> list[DataSyncLog]:
        return list(
            self.db.scalars(
                select(DataSyncLog).order_by(DataSyncLog.started_at.desc()).limit(limit)
            ).all()
        )

    def list_audit_logs(self, limit: int = 100) -> list[AuditLog]:
        return list(
            self.db.scalars(
                select(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit)
            ).all()
        )
