from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.common.enums import ArticleStatus, UserRole
from app.common.exceptions import bad_request, forbidden, not_found
from app.modules.admin.models import AuditLog
from app.modules.auth.models import User
from app.modules.knowledge.models import ArticleCategory, ArticleTranslation, KnowledgeArticle
from app.modules.knowledge.repository import KnowledgeRepository
from app.modules.knowledge.schemas import (
    ArticleCategoryOut,
    ArticleTranslationOut,
    KnowledgeArticleCreateRequest,
    KnowledgeArticleOut,
    KnowledgeArticleStatusRequest,
)


class KnowledgeService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = KnowledgeRepository(db)

    def list_categories(self) -> list[ArticleCategoryOut]:
        return [ArticleCategoryOut.model_validate(c) for c in self.repo.list_categories()]

    def list_articles(
        self,
        viewer_role: str | None,
        status: str | None = None,
        category_id: int | None = None,
        crop_id: int | None = None,
    ) -> list[KnowledgeArticleOut]:
        if viewer_role not in {UserRole.EXPERT.value, UserRole.ADMIN.value}:
            effective_status = ArticleStatus.PUBLISHED.value
        else:
            effective_status = status
        articles = self.repo.list_articles(
            status=effective_status, category_id=category_id, crop_id=crop_id
        )
        return [self._serialize(a) for a in articles]

    def get_article(self, article_id: int, viewer_role: str | None) -> KnowledgeArticleOut:
        article = self.repo.get_article(article_id)
        if not article:
            raise not_found("Knowledge article")
        if (
            article.status != ArticleStatus.PUBLISHED.value
            and viewer_role not in {UserRole.EXPERT.value, UserRole.ADMIN.value}
        ):
            raise forbidden("Article is not yet published")
        return self._serialize(article)

    def create_article(
        self, author: User, payload: KnowledgeArticleCreateRequest
    ) -> KnowledgeArticleOut:
        category = self.db.get(ArticleCategory, payload.category_id)
        if not category:
            raise not_found("Article category")

        existing = self.db.scalar(
            select(KnowledgeArticle).where(KnowledgeArticle.slug == payload.slug.strip())
        )
        if existing:
            raise bad_request("An article with this slug already exists")

        article = KnowledgeArticle(
            slug=payload.slug.strip().lower(),
            category_id=category.id,
            crop_id=payload.crop_id,
            author_id=author.id,
            status=ArticleStatus.DRAFT.value,
        )
        self.db.add(article)
        self.db.flush()

        for tr in payload.translations:
            self.db.add(
                ArticleTranslation(
                    article_id=article.id,
                    language=tr.language,
                    title=tr.title.strip(),
                    summary=tr.summary.strip(),
                    content=tr.content.strip(),
                )
            )

        self.db.add(
            AuditLog(
                actor_id=author.id,
                action="knowledge_article_created",
                entity_type="knowledge_article",
                entity_id=str(article.id),
                details=f"slug={article.slug}",
                created_at=datetime.now(timezone.utc),
            )
        )
        self.db.commit()
        return self._serialize(self.repo.get_article(article.id))

    def transition_status(
        self, actor: User, article_id: int, payload: KnowledgeArticleStatusRequest
    ) -> KnowledgeArticleOut:
        article = self.repo.get_article(article_id)
        if not article:
            raise not_found("Knowledge article")

        if payload.status == ArticleStatus.PUBLISHED.value and actor.role != UserRole.ADMIN.value:
            raise forbidden("Only administrators can publish reviewed articles")

        article.status = payload.status
        if payload.status in {ArticleStatus.PUBLISHED.value, ArticleStatus.IN_REVIEW.value}:
            article.reviewer_id = actor.id
        if payload.status == ArticleStatus.PUBLISHED.value:
            article.published_at = datetime.now(timezone.utc)

        self.db.add(
            AuditLog(
                actor_id=actor.id,
                action="knowledge_article_status_changed",
                entity_type="knowledge_article",
                entity_id=str(article.id),
                details=f"status={payload.status}",
                created_at=datetime.now(timezone.utc),
            )
        )
        self.db.commit()
        return self._serialize(self.repo.get_article(article.id))

    def _serialize(self, article: KnowledgeArticle) -> KnowledgeArticleOut:
        author = self.db.get(User, article.author_id)
        return KnowledgeArticleOut(
            id=article.id,
            slug=article.slug,
            category_id=article.category_id,
            category_name_en=article.category.name_en if article.category else "",
            category_name_te=article.category.name_te if article.category else "",
            crop_id=article.crop_id,
            author_id=article.author_id,
            author_name=author.full_name if author else "AgriSathi Agronomist",
            reviewer_id=article.reviewer_id,
            status=article.status,
            published_at=article.published_at,
            created_at=article.created_at,
            updated_at=article.updated_at,
            translations=[
                ArticleTranslationOut.model_validate(t) for t in article.translations
            ],
        )
