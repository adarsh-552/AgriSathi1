from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.modules.questions.models import FarmerQuestion


class QuestionRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_questions(
        self,
        status: str | None = None,
        category: str | None = None,
        farmer_id: int | None = None,
    ) -> list[FarmerQuestion]:
        stmt = (
            select(FarmerQuestion)
            .options(
                selectinload(FarmerQuestion.answers),
                selectinload(FarmerQuestion.comments),
            )
            .order_by(FarmerQuestion.created_at.desc())
        )
        if status:
            stmt = stmt.where(FarmerQuestion.status == status)
        if category:
            stmt = stmt.where(FarmerQuestion.category == category)
        if farmer_id:
            stmt = stmt.where(FarmerQuestion.farmer_id == farmer_id)
        return list(self.db.scalars(stmt).all())

    def get_question(self, question_id: int) -> FarmerQuestion | None:
        stmt = (
            select(FarmerQuestion)
            .where(FarmerQuestion.id == question_id)
            .options(
                selectinload(FarmerQuestion.answers),
                selectinload(FarmerQuestion.comments),
            )
        )
        return self.db.scalar(stmt)
