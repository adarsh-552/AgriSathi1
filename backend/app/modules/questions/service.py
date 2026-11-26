from datetime import datetime, timezone
from sqlalchemy.orm import Session

from app.common.enums import NotificationType, QuestionStatus, UserRole
from app.common.exceptions import forbidden, not_found
from app.modules.auth.models import User
from app.modules.notifications.models import Notification
from app.modules.questions.models import ExpertAnswer, FarmerQuestion, QuestionComment
from app.modules.questions.repository import QuestionRepository
from app.modules.questions.schemas import (
    AnswerCreateRequest,
    CommentCreateRequest,
    ExpertAnswerOut,
    FarmerQuestionOut,
    QuestionCommentOut,
    QuestionCreateRequest,
    QuestionStatusRequest,
)


class QuestionService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = QuestionRepository(db)

    def list_questions(
        self,
        status: str | None = None,
        category: str | None = None,
        farmer_id: int | None = None,
    ) -> list[FarmerQuestionOut]:
        rows = self.repo.list_questions(
            status=status, category=category, farmer_id=farmer_id
        )
        return [self._serialize(q) for q in rows]

    def create_question(
        self, user: User, payload: QuestionCreateRequest
    ) -> FarmerQuestionOut:
        q = FarmerQuestion(
            farmer_id=user.id,
            crop_id=payload.crop_id,
            category=payload.category,
            title=payload.title.strip(),
            description=payload.description.strip(),
            status=QuestionStatus.OPEN.value,
        )
        self.db.add(q)
        self.db.commit()
        return self._serialize(self.repo.get_question(q.id))

    def add_answer(
        self, expert: User, question_id: int, payload: AnswerCreateRequest
    ) -> FarmerQuestionOut:
        q = self.repo.get_question(question_id)
        if not q:
            raise not_found("Farmer question")

        answer = ExpertAnswer(
            question_id=q.id,
            expert_id=expert.id,
            answer_text=payload.answer_text.strip(),
            is_accepted=False,
        )
        self.db.add(answer)
        if q.status == QuestionStatus.OPEN.value:
            q.status = QuestionStatus.ANSWERED.value

        self.db.add(
            Notification(
                user_id=q.farmer_id,
                type=NotificationType.EXPERT_ANSWER.value,
                title_en="New expert response on your question",
                title_te="మీ ప్రశ్నకు నిపుణుల సమాధానం వచ్చింది",
                message_en=f"{expert.full_name} answered: {q.title}",
                message_te=f"{expert.full_name} మీ '{q.title}' ప్రశ్నకు సమాధానం ఇచ్చారు.",
                action_url="/qa",
                is_read=False,
                created_at=datetime.now(timezone.utc),
            )
        )
        self.db.commit()
        return self._serialize(self.repo.get_question(q.id))

    def add_comment(
        self, user: User, question_id: int, payload: CommentCreateRequest
    ) -> FarmerQuestionOut:
        q = self.repo.get_question(question_id)
        if not q:
            raise not_found("Farmer question")
        self.db.add(
            QuestionComment(
                question_id=q.id,
                user_id=user.id,
                comment_text=payload.comment_text.strip(),
            )
        )
        self.db.commit()
        return self._serialize(self.repo.get_question(q.id))

    def update_status(
        self, user: User, question_id: int, payload: QuestionStatusRequest
    ) -> FarmerQuestionOut:
        q = self.repo.get_question(question_id)
        if not q:
            raise not_found("Farmer question")
        if q.farmer_id != user.id and user.role not in {UserRole.EXPERT.value, UserRole.ADMIN.value}:
            raise forbidden()
        q.status = payload.status
        if payload.status == QuestionStatus.RESOLVED.value and q.answers:
            q.answers[-1].is_accepted = True
        self.db.commit()
        return self._serialize(self.repo.get_question(q.id))

    def _serialize(self, q: FarmerQuestion) -> FarmerQuestionOut:
        farmer = self.db.get(User, q.farmer_id)
        answers_out: list[ExpertAnswerOut] = []
        for a in q.answers:
            exp = self.db.get(User, a.expert_id)
            answers_out.append(
                ExpertAnswerOut(
                    id=a.id,
                    question_id=a.question_id,
                    expert_id=a.expert_id,
                    expert_name=exp.full_name if exp else "Agricultural Expert",
                    answer_text=a.answer_text,
                    is_accepted=a.is_accepted,
                    created_at=a.created_at,
                )
            )
        comments_out: list[QuestionCommentOut] = []
        for c in q.comments:
            author = self.db.get(User, c.user_id)
            comments_out.append(
                QuestionCommentOut(
                    id=c.id,
                    question_id=c.question_id,
                    user_id=c.user_id,
                    author_name=author.full_name if author else "User",
                    author_role=author.role if author else "farmer",
                    comment_text=c.comment_text,
                    created_at=c.created_at,
                )
            )
        return FarmerQuestionOut(
            id=q.id,
            farmer_id=q.farmer_id,
            farmer_name=farmer.full_name if farmer else "Farmer",
            crop_id=q.crop_id,
            category=q.category,
            title=q.title,
            description=q.description,
            status=q.status,
            created_at=q.created_at,
            updated_at=q.updated_at,
            answers=answers_out,
            comments=comments_out,
        )
