from datetime import date, datetime
from decimal import Decimal
from sqlalchemy import Date, DateTime, ForeignKey, Index, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.common.enums import FarmerCropStatus, TaskStatus
from app.db.base import Base, TimestampMixin


class FarmerCrop(Base, TimestampMixin):
    __tablename__ = "farmer_crops"
    __table_args__ = (
        Index("ix_farmer_crops_farmer_status", "farmer_id", "status"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    farmer_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    crop_id: Mapped[int] = mapped_column(
        ForeignKey("crops.id", ondelete="RESTRICT"), nullable=False
    )
    template_id: Mapped[int] = mapped_column(
        ForeignKey("crop_templates.id", ondelete="RESTRICT"), nullable=False
    )
    plot_name: Mapped[str] = mapped_column(String(120), nullable=False)
    area_acres: Mapped[Decimal] = mapped_column(
        Numeric(8, 2), nullable=False, default=Decimal("1.00")
    )
    sowing_date: Mapped[date] = mapped_column(Date, nullable=False)
    expected_harvest_date: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(
        String(24), nullable=False, default=FarmerCropStatus.ACTIVE.value
    )
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    tasks: Mapped[list["FarmerCropTask"]] = relationship(
        back_populates="farmer_crop",
        cascade="all, delete-orphan",
        order_by="FarmerCropTask.scheduled_date",
    )


class FarmerCropTask(Base, TimestampMixin):
    __tablename__ = "farmer_crop_tasks"
    __table_args__ = (
        Index("ix_farmer_crop_tasks_schedule_status", "scheduled_date", "status"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    farmer_crop_id: Mapped[int] = mapped_column(
        ForeignKey("farmer_crops.id", ondelete="CASCADE"), nullable=False, index=True
    )
    template_task_id: Mapped[int | None] = mapped_column(
        ForeignKey("crop_tasks.id", ondelete="SET NULL"), nullable=True
    )
    stage_name_en: Mapped[str] = mapped_column(String(120), nullable=False)
    stage_name_te: Mapped[str] = mapped_column(String(120), nullable=False)
    title_en: Mapped[str] = mapped_column(String(180), nullable=False)
    title_te: Mapped[str] = mapped_column(String(180), nullable=False)
    instructions_en: Mapped[str | None] = mapped_column(Text, nullable=True)
    instructions_te: Mapped[str | None] = mapped_column(Text, nullable=True)
    category: Mapped[str] = mapped_column(String(40), nullable=False)
    scheduled_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    reminder_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str] = mapped_column(
        String(24), nullable=False, default=TaskStatus.PENDING.value
    )
    farmer_notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    farmer_crop: Mapped["FarmerCrop"] = relationship(back_populates="tasks")
