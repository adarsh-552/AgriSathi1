from sqlalchemy import Boolean, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.common.enums import QuestionStatus
from app.db.base import Base, TimestampMixin


class FarmerQuestion(Base, TimestampMixin):
    __tablename__ = "farmer_questions"
    __table_args__ = (
        Index("ix_farmer_questions_status_cat", "status", "category"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    farmer_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    crop_id: Mapped[int | None] = mapped_column(
        ForeignKey("crops.id", ondelete="SET NULL"), nullable=True
    )
    category: Mapped[str] = mapped_column(String(64), nullable=False, default="crop_health")
    title: Mapped[str] = mapped_column(String(220), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(
        String(24), nullable=False, default=QuestionStatus.OPEN.value
    )

    answers: Mapped[list["ExpertAnswer"]] = relationship(
        back_populates="question",
        cascade="all, delete-orphan",
        order_by="ExpertAnswer.created_at",
    )
    comments: Mapped[list["QuestionComment"]] = relationship(
        back_populates="question",
        cascade="all, delete-orphan",
        order_by="QuestionComment.created_at",
    )


class ExpertAnswer(Base, TimestampMixin):
    __tablename__ = "expert_answers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    question_id: Mapped[int] = mapped_column(
        ForeignKey("farmer_questions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    expert_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    answer_text: Mapped[str] = mapped_column(Text, nullable=False)
    is_accepted: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    question: Mapped["FarmerQuestion"] = relationship(back_populates="answers")


class QuestionComment(Base, TimestampMixin):
    __tablename__ = "question_comments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    question_id: Mapped[int] = mapped_column(
        ForeignKey("farmer_questions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    comment_text: Mapped[str] = mapped_column(Text, nullable=False)

    question: Mapped["FarmerQuestion"] = relationship(back_populates="comments")
