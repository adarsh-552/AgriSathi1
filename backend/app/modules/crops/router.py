from typing import Annotated
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.modules.crops.schemas import CropOut, CropTemplateOut
from app.modules.crops.service import CropService

router = APIRouter(prefix="/crops", tags=["Crops"])


@router.get("", response_model=list[CropOut])
def list_crops(
    db: Annotated[Session, Depends(get_db)],
    season: str | None = Query(default=None),
    search: str | None = Query(default=None),
):
    return CropService(db).list_crops(season=season, search=search)


@router.get("/{crop_id}", response_model=CropOut)
def get_crop(crop_id: int, db: Annotated[Session, Depends(get_db)]):
    return CropService(db).get_crop(crop_id)


@router.get("/templates/{template_id}", response_model=CropTemplateOut)
def get_crop_template(template_id: int, db: Annotated[Session, Depends(get_db)]):
    return CropService(db).get_template(template_id)
