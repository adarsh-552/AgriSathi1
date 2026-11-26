from typing import Annotated
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.common.enums import UserRole
from app.core.deps import get_current_user, require_roles
from app.db.session import get_db
from app.modules.auth.models import User
from app.modules.knowledge.schemas import (
    ArticleCategoryOut,
    KnowledgeArticleCreateRequest,
    KnowledgeArticleOut,
    KnowledgeArticleStatusRequest,
)
from app.modules.knowledge.service import KnowledgeService

router = APIRouter(prefix="/knowledge", tags=["Knowledge Base"])


@router.get("/categories", response_model=list[ArticleCategoryOut])
def list_categories(db: Annotated[Session, Depends(get_db)]):
    return KnowledgeService(db).list_categories()


@router.get("/articles", response_model=list[KnowledgeArticleOut])
def list_published_articles(
    db: Annotated[Session, Depends(get_db)],
    category_id: int | None = Query(default=None),
    crop_id: int | None = Query(default=None),
):
    return KnowledgeService(db).list_articles(
        viewer_role=None, status="published", category_id=category_id, crop_id=crop_id
    )


@router.get("/articles/editorial", response_model=list[KnowledgeArticleOut])
def list_editorial_articles(
    current_user: Annotated[User, Depends(require_roles(UserRole.EXPERT, UserRole.ADMIN))],
    db: Annotated[Session, Depends(get_db)],
    status_filter: str | None = Query(default=None, alias="status"),
):
    return KnowledgeService(db).list_articles(
        viewer_role=current_user.role, status=status_filter
    )


@router.post("/articles", response_model=KnowledgeArticleOut, status_code=status.HTTP_201_CREATED)
def create_article(
    payload: KnowledgeArticleCreateRequest,
    current_user: Annotated[User, Depends(require_roles(UserRole.EXPERT, UserRole.ADMIN))],
    db: Annotated[Session, Depends(get_db)],
):
    return KnowledgeService(db).create_article(current_user, payload)


@router.patch("/articles/{article_id}/status", response_model=KnowledgeArticleOut)
def update_article_status(
    article_id: int,
    payload: KnowledgeArticleStatusRequest,
    current_user: Annotated[User, Depends(require_roles(UserRole.EXPERT, UserRole.ADMIN))],
    db: Annotated[Session, Depends(get_db)],
):
    return KnowledgeService(db).transition_status(current_user, article_id, payload)


@router.get("/articles/{article_id}", response_model=KnowledgeArticleOut)
def get_article(article_id: int, db: Annotated[Session, Depends(get_db)]):
    return KnowledgeService(db).get_article(article_id, viewer_role=None)
