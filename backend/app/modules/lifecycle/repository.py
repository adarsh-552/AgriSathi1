from datetime import date
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.common.enums import FarmerCropStatus, TaskStatus
from app.modules.lifecycle.models import FarmerCrop, FarmerCropTask


class LifecycleRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_farmer_crops(self, farmer_id: int) -> list[FarmerCrop]:
        stmt = (
            select(FarmerCrop)
            .where(FarmerCrop.farmer_id == farmer_id)
            .options(selectinload(FarmerCrop.tasks))
            .order_by(FarmerCrop.created_at.desc())
        )
        return list(self.db.scalars(stmt).all())

    def get_farmer_crop(self, farmer_crop_id: int) -> FarmerCrop | None:
        stmt = (
            select(FarmerCrop)
            .where(FarmerCrop.id == farmer_crop_id)
            .options(selectinload(FarmerCrop.tasks))
        )
        return self.db.scalar(stmt)

    def get_task(self, task_id: int) -> FarmerCropTask | None:
        return self.db.get(FarmerCropTask, task_id)

    def list_tasks_for_farmer(
        self, farmer_id: int, start_date: date, end_date: date
    ) -> list[FarmerCropTask]:
        stmt = (
            select(FarmerCropTask)
            .join(FarmerCrop, FarmerCropTask.farmer_crop_id == FarmerCrop.id)
            .where(
                FarmerCrop.farmer_id == farmer_id,
                FarmerCrop.status == FarmerCropStatus.ACTIVE.value,
                FarmerCropTask.status == TaskStatus.PENDING.value,
                FarmerCropTask.scheduled_date >= start_date,
                FarmerCropTask.scheduled_date <= end_date,
            )
            .order_by(FarmerCropTask.scheduled_date.asc())
        )
        return list(self.db.scalars(stmt).all())
