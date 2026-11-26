from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.modules.crops.models import Crop, CropStage, CropTemplate


class CropRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_crops(self, season: str | None = None, search: str | None = None) -> list[Crop]:
        stmt = (
            select(Crop)
            .where(Crop.is_active.is_(True))
            .options(
                selectinload(Crop.templates).selectinload(CropTemplate.stages).selectinload(CropStage.tasks),
                selectinload(Crop.templates).selectinload(CropTemplate.risk_windows),
            )
            .order_by(Crop.name_en)
        )
        if season:
            stmt = stmt.where(Crop.default_season == season)
        if search:
            like = f"%{search.strip()}%"
            stmt = stmt.where(Crop.name_en.ilike(like) | Crop.name_te.ilike(like))
        return list(self.db.scalars(stmt).all())

    def get_crop(self, crop_id: int) -> Crop | None:
        stmt = (
            select(Crop)
            .where(Crop.id == crop_id)
            .options(
                selectinload(Crop.templates).selectinload(CropTemplate.stages).selectinload(CropStage.tasks),
                selectinload(Crop.templates).selectinload(CropTemplate.risk_windows),
            )
        )
        return self.db.scalar(stmt)

    def get_template(self, template_id: int) -> CropTemplate | None:
        stmt = (
            select(CropTemplate)
            .where(CropTemplate.id == template_id)
            .options(
                selectinload(CropTemplate.stages).selectinload(CropStage.tasks),
                selectinload(CropTemplate.risk_windows),
            )
        )
        return self.db.scalar(stmt)
