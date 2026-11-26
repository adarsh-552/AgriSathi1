from typing import Annotated
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.common.enums import UserRole
from app.core.deps import get_current_user, require_roles
from app.db.session import get_db
from app.modules.auth.models import User
from app.modules.questions.schemas import (
    AnswerCreateRequest,
    CommentCreateRequest,
    FarmerQuestionOut,
    QuestionCreateRequest,
    QuestionStatusRequest,
)
from app.modules.questions.service import QuestionService

router = APIRouter(prefix="/questions", tags=["Farmer-Expert Q&A"])


@router.get("", response_model=list[FarmerQuestionOut])
def list_questions(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    status_filter: str | None = Query(default=None, alias="status"),
    category: str | None = Query(default=None),
    mine_only: bool = Query(default=False),
):
    farmer_id = current_user.id if mine_only else None
    return QuestionService(db).list_questions(
        status=status_filter, category=category, farmer_id=farmer_id
    )


@router.post("", response_model=FarmerQuestionOut, status_code=status.HTTP_201_CREATED)
def post_question(
    payload: QuestionCreateRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    return QuestionService(db).create_question(current_user, payload)


@router.post("/{question_id}/answers", response_model=FarmerQuestionOut)
def answer_question(
    question_id: int,
    payload: AnswerCreateRequest,
    current_user: Annotated[User, Depends(require_roles(UserRole.EXPERT, UserRole.ADMIN))],
    db: Annotated[Session, Depends(get_db)],
):
    return QuestionService(db).add_answer(current_user, question_id, payload)


@router.post("/{question_id}/comments", response_model=FarmerQuestionOut)
def comment_on_question(
    question_id: int,
    payload: CommentCreateRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    return QuestionService(db).add_comment(current_user, question_id, payload)


@router.patch("/{question_id}/status", response_model=FarmerQuestionOut)
def update_question_status(
    question_id: int,
    payload: QuestionStatusRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    return QuestionService(db).update_status(current_user, question_id, payload)
