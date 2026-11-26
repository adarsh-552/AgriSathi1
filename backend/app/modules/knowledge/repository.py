from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.modules.knowledge.models import ArticleCategory, KnowledgeArticle


class KnowledgeRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_categories(self) -> list[ArticleCategory]:
        return list(
            self.db.scalars(select(ArticleCategory).order_by(ArticleCategory.name_en)).all()
        )

    def list_articles(
        self,
        status: str | None = None,
        category_id: int | None = None,
        crop_id: int | None = None,
    ) -> list[KnowledgeArticle]:
        stmt = (
            select(KnowledgeArticle)
            .options(
                selectinload(KnowledgeArticle.category),
                selectinload(KnowledgeArticle.translations),
            )
            .order_by(KnowledgeArticle.updated_at.desc())
        )
        if status:
            stmt = stmt.where(KnowledgeArticle.status == status)
        if category_id:
            stmt = stmt.where(KnowledgeArticle.category_id == category_id)
        if crop_id:
            stmt = stmt.where(KnowledgeArticle.crop_id == crop_id)
        return list(self.db.scalars(stmt).all())

    def get_article(self, article_id: int) -> KnowledgeArticle | None:
        stmt = (
            select(KnowledgeArticle)
            .where(KnowledgeArticle.id == article_id)
            .options(
                selectinload(KnowledgeArticle.category),
                selectinload(KnowledgeArticle.translations),
            )
        )
        return self.db.scalar(stmt)
