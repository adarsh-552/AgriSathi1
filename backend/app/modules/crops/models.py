from sqlalchemy import Boolean, ForeignKey, Index, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin


class Crop(Base, TimestampMixin):
    __tablename__ = "crops"
    __table_args__ = (UniqueConstraint("slug", name="uq_crops_slug"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    slug: Mapped[str] = mapped_column(String(100), nullable=False)
    name_en: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    name_te: Mapped[str] = mapped_column(String(120), nullable=False)
    scientific_name: Mapped[str | None] = mapped_column(String(150), nullable=True)
    category: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    default_season: Mapped[str] = mapped_column(String(32), nullable=False)
    description_en: Mapped[str | None] = mapped_column(Text, nullable=True)
    description_te: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    templates: Mapped[list["CropTemplate"]] = relationship(
        back_populates="crop", cascade="all, delete-orphan"
    )


class CropTemplate(Base, TimestampMixin):
    __tablename__ = "crop_templates"
    __table_args__ = (
        Index("ix_crop_templates_crop_region", "crop_id", "region"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    crop_id: Mapped[int] = mapped_column(
        ForeignKey("crops.id", ondelete="CASCADE"), nullable=False
    )
    name_en: Mapped[str] = mapped_column(String(150), nullable=False)
    name_te: Mapped[str] = mapped_column(String(150), nullable=False)
    variety: Mapped[str | None] = mapped_column(String(100), nullable=True)
    region: Mapped[str] = mapped_column(String(100), nullable=False, default="Telangana & AP")
    season: Mapped[str] = mapped_column(String(32), nullable=False)
    duration_days: Mapped[int] = mapped_column(Integer, nullable=False)
    water_requirement: Mapped[str] = mapped_column(String(80), nullable=False, default="Moderate")
    soil_preference: Mapped[str] = mapped_column(String(120), nullable=False, default="Loamy")
    is_default: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    crop: Mapped["Crop"] = relationship(back_populates="templates")
    stages: Mapped[list["CropStage"]] = relationship(
        back_populates="template",
        cascade="all, delete-orphan",
        order_by="CropStage.stage_order",
    )
    risk_windows: Mapped[list["CropRiskWindow"]] = relationship(
        back_populates="template",
        cascade="all, delete-orphan",
        order_by="CropRiskWindow.start_day",
    )


class CropStage(Base, TimestampMixin):
    __tablename__ = "crop_stages"
    __table_args__ = (
        UniqueConstraint("template_id", "stage_order", name="uq_crop_stages_template_order"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    template_id: Mapped[int] = mapped_column(
        ForeignKey("crop_templates.id", ondelete="CASCADE"), nullable=False, index=True
    )
    stage_order: Mapped[int] = mapped_column(Integer, nullable=False)
    name_en: Mapped[str] = mapped_column(String(120), nullable=False)
    name_te: Mapped[str] = mapped_column(String(120), nullable=False)
    start_day: Mapped[int] = mapped_column(Integer, nullable=False)
    end_day: Mapped[int] = mapped_column(Integer, nullable=False)
    description_en: Mapped[str | None] = mapped_column(Text, nullable=True)
    description_te: Mapped[str | None] = mapped_column(Text, nullable=True)

    template: Mapped["CropTemplate"] = relationship(back_populates="stages")
    tasks: Mapped[list["CropTask"]] = relationship(
        back_populates="stage",
        cascade="all, delete-orphan",
        order_by="CropTask.offset_days",
    )


class CropTask(Base, TimestampMixin):
    __tablename__ = "crop_tasks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    stage_id: Mapped[int] = mapped_column(
        ForeignKey("crop_stages.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title_en: Mapped[str] = mapped_column(String(180), nullable=False)
    title_te: Mapped[str] = mapped_column(String(180), nullable=False)
    instructions_en: Mapped[str | None] = mapped_column(Text, nullable=True)
    instructions_te: Mapped[str | None] = mapped_column(Text, nullable=True)
    category: Mapped[str] = mapped_column(String(40), nullable=False)
    offset_days: Mapped[int] = mapped_column(Integer, nullable=False)
    is_critical: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    stage: Mapped["CropStage"] = relationship(back_populates="tasks")


class CropRiskWindow(Base, TimestampMixin):
    __tablename__ = "crop_risk_windows"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    template_id: Mapped[int] = mapped_column(
        ForeignKey("crop_templates.id", ondelete="CASCADE"), nullable=False, index=True
    )
    pest_or_disease_en: Mapped[str] = mapped_column(String(150), nullable=False)
    pest_or_disease_te: Mapped[str] = mapped_column(String(150), nullable=False)
    start_day: Mapped[int] = mapped_column(Integer, nullable=False)
    end_day: Mapped[int] = mapped_column(Integer, nullable=False)
    severity: Mapped[str] = mapped_column(String(24), nullable=False, default="medium")
    symptoms_en: Mapped[str] = mapped_column(Text, nullable=False)
    symptoms_te: Mapped[str] = mapped_column(Text, nullable=False)
    mitigation_en: Mapped[str] = mapped_column(Text, nullable=False)
    mitigation_te: Mapped[str] = mapped_column(Text, nullable=False)

    template: Mapped["CropTemplate"] = relationship(back_populates="risk_windows")
