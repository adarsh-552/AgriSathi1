from decimal import Decimal
from sqlalchemy import Boolean, ForeignKey, Index, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin


class FarmerProfile(Base, TimestampMixin):
    __tablename__ = "farmer_profiles"
    __table_args__ = (
        Index("ix_farmer_profiles_state_district", "state", "district"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True
    )
    state: Mapped[str] = mapped_column(String(100), nullable=False, default="Telangana")
    district: Mapped[str] = mapped_column(String(100), nullable=False, default="Warangal")
    mandal_or_village: Mapped[str | None] = mapped_column(String(150), nullable=True)
    land_size_acres: Mapped[Decimal] = mapped_column(
        Numeric(8, 2), nullable=False, default=Decimal("2.50")
    )
    soil_type: Mapped[str | None] = mapped_column(String(80), nullable=True)
    irrigation_source: Mapped[str | None] = mapped_column(String(80), nullable=True)
    farmer_category: Mapped[str] = mapped_column(
        String(50), nullable=False, default="small"
    )

    user: Mapped["User"] = relationship(back_populates="farmer_profile")


class ExpertProfile(Base, TimestampMixin):
    __tablename__ = "expert_profiles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True
    )
    specialization: Mapped[str] = mapped_column(
        String(150), nullable=False, default="Agronomy & Crop Protection"
    )
    qualification: Mapped[str | None] = mapped_column(String(150), nullable=True)
    experience_years: Mapped[int] = mapped_column(Integer, nullable=False, default=5)
    organization: Mapped[str | None] = mapped_column(String(200), nullable=True)
    bio: Mapped[str | None] = mapped_column(Text, nullable=True)
    verified_badge: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    user: Mapped["User"] = relationship(back_populates="expert_profile")
