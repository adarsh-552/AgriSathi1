from datetime import date, datetime
from decimal import Decimal
from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Index, Integer, Numeric, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.common.enums import ApplicationStatus
from app.db.base import Base, TimestampMixin


class GovernmentScheme(Base, TimestampMixin):
    __tablename__ = "government_schemes"
    __table_args__ = (
        UniqueConstraint("scheme_code", name="uq_government_schemes_code"),
        Index("ix_government_schemes_scope_state", "scope", "state"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    scheme_code: Mapped[str] = mapped_column(String(64), nullable=False)
    title_en: Mapped[str] = mapped_column(String(200), nullable=False)
    title_te: Mapped[str] = mapped_column(String(200), nullable=False)
    scope: Mapped[str] = mapped_column(String(24), nullable=False, default="central")
    state: Mapped[str | None] = mapped_column(String(100), nullable=True)
    department_en: Mapped[str] = mapped_column(String(180), nullable=False)
    summary_en: Mapped[str] = mapped_column(Text, nullable=False)
    summary_te: Mapped[str] = mapped_column(Text, nullable=False)
    benefit_amount_desc: Mapped[str] = mapped_column(String(200), nullable=False)
    required_documents_en: Mapped[str] = mapped_column(Text, nullable=False)
    required_documents_te: Mapped[str] = mapped_column(Text, nullable=False)
    application_instructions_en: Mapped[str] = mapped_column(Text, nullable=False)
    application_instructions_te: Mapped[str] = mapped_column(Text, nullable=False)
    official_url: Mapped[str] = mapped_column(String(500), nullable=False)
    last_verified_date: Mapped[date] = mapped_column(Date, nullable=False)
    is_demo_data: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    eligibility_rules: Mapped[list["SchemeEligibilityRule"]] = relationship(
        back_populates="scheme", cascade="all, delete-orphan"
    )


class SchemeEligibilityRule(Base, TimestampMixin):
    __tablename__ = "scheme_eligibility_rules"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    scheme_id: Mapped[int] = mapped_column(
        ForeignKey("government_schemes.id", ondelete="CASCADE"), nullable=False, index=True
    )
    allowed_state: Mapped[str | None] = mapped_column(String(100), nullable=True)
    min_land_acres: Mapped[Decimal | None] = mapped_column(Numeric(8, 2), nullable=True)
    max_land_acres: Mapped[Decimal | None] = mapped_column(Numeric(8, 2), nullable=True)
    farmer_category: Mapped[str | None] = mapped_column(String(64), nullable=True)
    rule_description_en: Mapped[str] = mapped_column(String(255), nullable=False)
    rule_description_te: Mapped[str] = mapped_column(String(255), nullable=False)

    scheme: Mapped["GovernmentScheme"] = relationship(back_populates="eligibility_rules")


class SchemeApplication(Base, TimestampMixin):
    __tablename__ = "scheme_applications"
    __table_args__ = (
        UniqueConstraint("farmer_id", "scheme_id", name="uq_scheme_applications_farmer_scheme"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    farmer_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    scheme_id: Mapped[int] = mapped_column(
        ForeignKey("government_schemes.id", ondelete="CASCADE"), nullable=False, index=True
    )
    status: Mapped[str] = mapped_column(
        String(32), nullable=False, default=ApplicationStatus.INTERESTED.value
    )
    reference_number: Mapped[str | None] = mapped_column(String(100), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    applied_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    scheme: Mapped["GovernmentScheme"] = relationship()
