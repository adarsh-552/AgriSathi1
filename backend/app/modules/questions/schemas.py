from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field


class QuestionCreateRequest(BaseModel):
    crop_id: int | None = None
    category: str = Field(default="crop_health", max_length=64)
    title: str = Field(min_length=5, max_length=220)
    description: str = Field(min_length=10, max_length=4000)


class AnswerCreateRequest(BaseModel):
    answer_text: str = Field(min_length=5, max_length=5000)


class CommentCreateRequest(BaseModel):
    comment_text: str = Field(min_length=2, max_length=2000)


class QuestionStatusRequest(BaseModel):
    status: Literal["open", "answered", "resolved"]


class ExpertAnswerOut(BaseModel):
    id: int
    question_id: int
    expert_id: int
    expert_name: str
    answer_text: str
    is_accepted: bool
    created_at: datetime


class QuestionCommentOut(BaseModel):
    id: int
    question_id: int
    user_id: int
    author_name: str
    author_role: str
    comment_text: str
    created_at: datetime


class FarmerQuestionOut(BaseModel):
    id: int
    farmer_id: int
    farmer_name: str
    crop_id: int | None
    category: str
    title: str
    description: str
    status: str
    created_at: datetime
    updated_at: datetime
    answers: list[ExpertAnswerOut] = []
    comments: list[QuestionCommentOut] = []
