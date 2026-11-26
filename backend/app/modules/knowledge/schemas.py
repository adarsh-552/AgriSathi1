from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class ArticleCategoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    slug: str
    name_en: str
    name_te: str


class ArticleTranslationIn(BaseModel):
    language: Literal["en", "te"]
    title: str = Field(min_length=3, max_length=220)
    summary: str = Field(min_length=5, max_length=400)
    content: str = Field(min_length=10, max_length=20000)


class ArticleTranslationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    language: str
    title: str
    summary: str
    content: str


class KnowledgeArticleCreateRequest(BaseModel):
    slug: str = Field(min_length=3, max_length=160)
    category_id: int
    crop_id: int | None = None
    translations: list[ArticleTranslationIn] = Field(min_length=1)


class KnowledgeArticleStatusRequest(BaseModel):
    status: Literal["draft", "in_review", "published", "archived"]


class KnowledgeArticleOut(BaseModel):
    id: int
    slug: str
    category_id: int
    category_name_en: str
    category_name_te: str
    crop_id: int | None
    author_id: int
    author_name: str
    reviewer_id: int | None
    status: str
    published_at: datetime | None
    created_at: datetime
    updated_at: datetime
    translations: list[ArticleTranslationOut]
