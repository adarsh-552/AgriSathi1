from sqlalchemy.orm import Session

from app.common.exceptions import not_found
from app.modules.crops.repository import CropRepository
from app.modules.crops.schemas import CropOut, CropTemplateOut


class CropService:
    def __init__(self, db: Session) -> None:
        self.repo = CropRepository(db)

    def list_crops(self, season: str | None = None, search: str | None = None) -> list[CropOut]:
        crops = self.repo.list_crops(season=season, search=search)
        return [CropOut.model_validate(c) for c in crops]

    def get_crop(self, crop_id: int) -> CropOut:
        crop = self.repo.get_crop(crop_id)
        if not crop:
            raise not_found("Crop")
        return CropOut.model_validate(crop)

    def get_template(self, template_id: int) -> CropTemplateOut:
        tpl = self.repo.get_template(template_id)
        if not tpl:
            raise not_found("Crop template")
        return CropTemplateOut.model_validate(tpl)
