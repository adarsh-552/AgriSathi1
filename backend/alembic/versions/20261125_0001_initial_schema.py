"""Initial AgriSathi schema with 27 normalized tables.

Revision ID: 20261125_0001
Revises:
Create Date: 2026-11-25 22:20:00
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "20261125_0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("full_name", sa.String(length=150), nullable=False),
        sa.Column("phone", sa.String(length=20), nullable=True),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("role", sa.String(length=32), nullable=False),
        sa.Column("preferred_language", sa.String(length=8), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("is_verified", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_users"),
        sa.UniqueConstraint("email", name="uq_users_email"),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)
    op.create_index("ix_users_phone", "users", ["phone"], unique=False)
    op.create_index("ix_users_role", "users", ["role"], unique=False)

    op.create_table(
        "farmer_profiles",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("state", sa.String(length=100), nullable=False),
        sa.Column("district", sa.String(length=100), nullable=False),
        sa.Column("mandal_or_village", sa.String(length=150), nullable=True),
        sa.Column("land_size_acres", sa.Numeric(precision=8, scale=2), nullable=False),
        sa.Column("soil_type", sa.String(length=80), nullable=True),
        sa.Column("irrigation_source", sa.String(length=80), nullable=True),
        sa.Column("farmer_category", sa.String(length=50), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], name="fk_farmer_profiles_user_id_users", ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name="pk_farmer_profiles"),
        sa.UniqueConstraint("user_id", name="uq_farmer_profiles_user_id"),
    )
    op.create_index("ix_farmer_profiles_state_district", "farmer_profiles", ["state", "district"], unique=False)

    op.create_table(
        "expert_profiles",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("specialization", sa.String(length=150), nullable=False),
        sa.Column("qualification", sa.String(length=150), nullable=True),
        sa.Column("experience_years", sa.Integer(), nullable=False),
        sa.Column("organization", sa.String(length=200), nullable=True),
        sa.Column("bio", sa.Text(), nullable=True),
        sa.Column("verified_badge", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], name="fk_expert_profiles_user_id_users", ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name="pk_expert_profiles"),
        sa.UniqueConstraint("user_id", name="uq_expert_profiles_user_id"),
    )

    op.create_table(
        "refresh_tokens",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("token_hash", sa.String(length=64), nullable=False),
        sa.Column("family_id", sa.String(length=64), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("revoked", sa.Boolean(), nullable=False),
        sa.Column("replaced_by_hash", sa.String(length=64), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("user_agent", sa.String(length=255), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], name="fk_refresh_tokens_user_id_users", ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name="pk_refresh_tokens"),
        sa.UniqueConstraint("token_hash", name="uq_refresh_tokens_token_hash"),
    )
    op.create_index("ix_refresh_tokens_user_id", "refresh_tokens", ["user_id"], unique=False)
    op.create_index("ix_refresh_tokens_family_id", "refresh_tokens", ["family_id"], unique=False)
    op.create_index("ix_refresh_tokens_user_revoked", "refresh_tokens", ["user_id", "revoked"], unique=False)

    op.create_table(
        "crops",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("slug", sa.String(length=100), nullable=False),
        sa.Column("name_en", sa.String(length=120), nullable=False),
        sa.Column("name_te", sa.String(length=120), nullable=False),
        sa.Column("scientific_name", sa.String(length=150), nullable=True),
        sa.Column("category", sa.String(length=80), nullable=False),
        sa.Column("default_season", sa.String(length=32), nullable=False),
        sa.Column("description_en", sa.Text(), nullable=True),
        sa.Column("description_te", sa.Text(), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_crops"),
        sa.UniqueConstraint("slug", name="uq_crops_slug"),
    )
    op.create_index("ix_crops_name_en", "crops", ["name_en"], unique=False)
    op.create_index("ix_crops_category", "crops", ["category"], unique=False)

    op.create_table(
        "crop_templates",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("crop_id", sa.Integer(), nullable=False),
        sa.Column("name_en", sa.String(length=150), nullable=False),
        sa.Column("name_te", sa.String(length=150), nullable=False),
        sa.Column("variety", sa.String(length=100), nullable=True),
        sa.Column("region", sa.String(length=100), nullable=False),
        sa.Column("season", sa.String(length=32), nullable=False),
        sa.Column("duration_days", sa.Integer(), nullable=False),
        sa.Column("water_requirement", sa.String(length=80), nullable=False),
        sa.Column("soil_preference", sa.String(length=120), nullable=False),
        sa.Column("is_default", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["crop_id"], ["crops.id"], name="fk_crop_templates_crop_id_crops", ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name="pk_crop_templates"),
    )
    op.create_index("ix_crop_templates_crop_region", "crop_templates", ["crop_id", "region"], unique=False)

    op.create_table(
        "crop_stages",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("template_id", sa.Integer(), nullable=False),
        sa.Column("stage_order", sa.Integer(), nullable=False),
        sa.Column("name_en", sa.String(length=120), nullable=False),
        sa.Column("name_te", sa.String(length=120), nullable=False),
        sa.Column("start_day", sa.Integer(), nullable=False),
        sa.Column("end_day", sa.Integer(), nullable=False),
        sa.Column("description_en", sa.Text(), nullable=True),
        sa.Column("description_te", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["template_id"], ["crop_templates.id"], name="fk_crop_stages_template_id_crop_templates", ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name="pk_crop_stages"),
        sa.UniqueConstraint("template_id", "stage_order", name="uq_crop_stages_template_order"),
    )
    op.create_index("ix_crop_stages_template_id", "crop_stages", ["template_id"], unique=False)

    op.create_table(
        "crop_tasks",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("stage_id", sa.Integer(), nullable=False),
        sa.Column("title_en", sa.String(length=180), nullable=False),
        sa.Column("title_te", sa.String(length=180), nullable=False),
        sa.Column("instructions_en", sa.Text(), nullable=True),
        sa.Column("instructions_te", sa.Text(), nullable=True),
        sa.Column("category", sa.String(length=40), nullable=False),
        sa.Column("offset_days", sa.Integer(), nullable=False),
        sa.Column("is_critical", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["stage_id"], ["crop_stages.id"], name="fk_crop_tasks_stage_id_crop_stages", ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name="pk_crop_tasks"),
    )
    op.create_index("ix_crop_tasks_stage_id", "crop_tasks", ["stage_id"], unique=False)

    op.create_table(
        "crop_risk_windows",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("template_id", sa.Integer(), nullable=False),
        sa.Column("pest_or_disease_en", sa.String(length=150), nullable=False),
        sa.Column("pest_or_disease_te", sa.String(length=150), nullable=False),
        sa.Column("start_day", sa.Integer(), nullable=False),
        sa.Column("end_day", sa.Integer(), nullable=False),
        sa.Column("severity", sa.String(length=24), nullable=False),
        sa.Column("symptoms_en", sa.Text(), nullable=False),
        sa.Column("symptoms_te", sa.Text(), nullable=False),
        sa.Column("mitigation_en", sa.Text(), nullable=False),
        sa.Column("mitigation_te", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["template_id"], ["crop_templates.id"], name="fk_crop_risk_windows_template_id_crop_templates", ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name="pk_crop_risk_windows"),
    )
    op.create_index("ix_crop_risk_windows_template_id", "crop_risk_windows", ["template_id"], unique=False)

    op.create_table(
        "farmer_crops",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("farmer_id", sa.Integer(), nullable=False),
        sa.Column("crop_id", sa.Integer(), nullable=False),
        sa.Column("template_id", sa.Integer(), nullable=False),
        sa.Column("plot_name", sa.String(length=120), nullable=False),
        sa.Column("area_acres", sa.Numeric(precision=8, scale=2), nullable=False),
        sa.Column("sowing_date", sa.Date(), nullable=False),
        sa.Column("expected_harvest_date", sa.Date(), nullable=False),
        sa.Column("status", sa.String(length=24), nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["crop_id"], ["crops.id"], name="fk_farmer_crops_crop_id_crops", ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["farmer_id"], ["users.id"], name="fk_farmer_crops_farmer_id_users", ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["template_id"], ["crop_templates.id"], name="fk_farmer_crops_template_id_crop_templates", ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id", name="pk_farmer_crops"),
    )
    op.create_index("ix_farmer_crops_farmer_id", "farmer_crops", ["farmer_id"], unique=False)
    op.create_index("ix_farmer_crops_farmer_status", "farmer_crops", ["farmer_id", "status"], unique=False)

    op.create_table(
        "farmer_crop_tasks",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("farmer_crop_id", sa.Integer(), nullable=False),
        sa.Column("template_task_id", sa.Integer(), nullable=True),
        sa.Column("stage_name_en", sa.String(length=120), nullable=False),
        sa.Column("stage_name_te", sa.String(length=120), nullable=False),
        sa.Column("title_en", sa.String(length=180), nullable=False),
        sa.Column("title_te", sa.String(length=180), nullable=False),
        sa.Column("instructions_en", sa.Text(), nullable=True),
        sa.Column("instructions_te", sa.Text(), nullable=True),
        sa.Column("category", sa.String(length=40), nullable=False),
        sa.Column("scheduled_date", sa.Date(), nullable=False),
        sa.Column("reminder_date", sa.Date(), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("status", sa.String(length=24), nullable=False),
        sa.Column("farmer_notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["farmer_crop_id"], ["farmer_crops.id"], name="fk_farmer_crop_tasks_farmer_crop_id_farmer_crops", ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["template_task_id"], ["crop_tasks.id"], name="fk_farmer_crop_tasks_template_task_id_crop_tasks", ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id", name="pk_farmer_crop_tasks"),
    )
    op.create_index("ix_farmer_crop_tasks_farmer_crop_id", "farmer_crop_tasks", ["farmer_crop_id"], unique=False)
    op.create_index("ix_farmer_crop_tasks_scheduled_date", "farmer_crop_tasks", ["scheduled_date"], unique=False)
    op.create_index("ix_farmer_crop_tasks_schedule_status", "farmer_crop_tasks", ["scheduled_date", "status"], unique=False)

    op.create_table(
        "markets",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("market_code", sa.String(length=64), nullable=False),
        sa.Column("name_en", sa.String(length=150), nullable=False),
        sa.Column("name_te", sa.String(length=150), nullable=False),
        sa.Column("state", sa.String(length=100), nullable=False),
        sa.Column("district", sa.String(length=100), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_markets"),
        sa.UniqueConstraint("market_code", name="uq_markets_market_code"),
    )
    op.create_index("ix_markets_name_en", "markets", ["name_en"], unique=False)
    op.create_index("ix_markets_state_district", "markets", ["state", "district"], unique=False)

    op.create_table(
        "commodities",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("commodity_code", sa.String(length=64), nullable=False),
        sa.Column("name_en", sa.String(length=120), nullable=False),
        sa.Column("name_te", sa.String(length=120), nullable=False),
        sa.Column("variety", sa.String(length=100), nullable=True),
        sa.Column("unit", sa.String(length=32), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_commodities"),
        sa.UniqueConstraint("commodity_code", name="uq_commodities_code"),
    )
    op.create_index("ix_commodities_name_en", "commodities", ["name_en"], unique=False)

    op.create_table(
        "market_prices",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("market_id", sa.Integer(), nullable=False),
        sa.Column("commodity_id", sa.Integer(), nullable=False),
        sa.Column("arrival_date", sa.Date(), nullable=False),
        sa.Column("min_price", sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column("max_price", sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column("modal_price", sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column("source_name", sa.String(length=120), nullable=False),
        sa.Column("is_demo_data", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["commodity_id"], ["commodities.id"], name="fk_market_prices_commodity_id_commodities", ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["market_id"], ["markets.id"], name="fk_market_prices_market_id_markets", ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name="pk_market_prices"),
        sa.UniqueConstraint("market_id", "commodity_id", "arrival_date", name="uq_market_price_daily"),
    )
    op.create_index("ix_market_prices_arrival_date", "market_prices", ["arrival_date"], unique=False)
    op.create_index("ix_market_prices_date_comm", "market_prices", ["arrival_date", "commodity_id"], unique=False)

    op.create_table(
        "price_alerts",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("farmer_id", sa.Integer(), nullable=False),
        sa.Column("commodity_id", sa.Integer(), nullable=False),
        sa.Column("market_id", sa.Integer(), nullable=True),
        sa.Column("target_price", sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column("condition", sa.String(length=16), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("last_triggered_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["commodity_id"], ["commodities.id"], name="fk_price_alerts_commodity_id_commodities", ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["farmer_id"], ["users.id"], name="fk_price_alerts_farmer_id_users", ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["market_id"], ["markets.id"], name="fk_price_alerts_market_id_markets", ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id", name="pk_price_alerts"),
    )
    op.create_index("ix_price_alerts_farmer_id", "price_alerts", ["farmer_id"], unique=False)

    op.create_table(
        "data_sync_logs",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("provider", sa.String(length=80), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("records_synced", sa.Integer(), nullable=False),
        sa.Column("is_demo_fallback", sa.Boolean(), nullable=False),
        sa.Column("message", sa.Text(), nullable=True),
        sa.Column("triggered_by", sa.Integer(), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["triggered_by"], ["users.id"], name="fk_data_sync_logs_triggered_by_users", ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id", name="pk_data_sync_logs"),
    )
    op.create_index("ix_data_sync_logs_provider", "data_sync_logs", ["provider"], unique=False)

    op.create_table(
        "government_schemes",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("scheme_code", sa.String(length=64), nullable=False),
        sa.Column("title_en", sa.String(length=200), nullable=False),
        sa.Column("title_te", sa.String(length=200), nullable=False),
        sa.Column("scope", sa.String(length=24), nullable=False),
        sa.Column("state", sa.String(length=100), nullable=True),
        sa.Column("department_en", sa.String(length=180), nullable=False),
        sa.Column("summary_en", sa.Text(), nullable=False),
        sa.Column("summary_te", sa.Text(), nullable=False),
        sa.Column("benefit_amount_desc", sa.String(length=200), nullable=False),
        sa.Column("required_documents_en", sa.Text(), nullable=False),
        sa.Column("required_documents_te", sa.Text(), nullable=False),
        sa.Column("application_instructions_en", sa.Text(), nullable=False),
        sa.Column("application_instructions_te", sa.Text(), nullable=False),
        sa.Column("official_url", sa.String(length=500), nullable=False),
        sa.Column("last_verified_date", sa.Date(), nullable=False),
        sa.Column("is_demo_data", sa.Boolean(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_government_schemes"),
        sa.UniqueConstraint("scheme_code", name="uq_government_schemes_code"),
    )
    op.create_index("ix_government_schemes_scope_state", "government_schemes", ["scope", "state"], unique=False)

    op.create_table(
        "scheme_eligibility_rules",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("scheme_id", sa.Integer(), nullable=False),
        sa.Column("allowed_state", sa.String(length=100), nullable=True),
        sa.Column("min_land_acres", sa.Numeric(precision=8, scale=2), nullable=True),
        sa.Column("max_land_acres", sa.Numeric(precision=8, scale=2), nullable=True),
        sa.Column("farmer_category", sa.String(length=64), nullable=True),
        sa.Column("rule_description_en", sa.String(length=255), nullable=False),
        sa.Column("rule_description_te", sa.String(length=255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["scheme_id"], ["government_schemes.id"], name="fk_scheme_eligibility_rules_scheme_id_government_schemes", ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name="pk_scheme_eligibility_rules"),
    )
    op.create_index("ix_scheme_eligibility_rules_scheme_id", "scheme_eligibility_rules", ["scheme_id"], unique=False)

    op.create_table(
        "scheme_applications",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("farmer_id", sa.Integer(), nullable=False),
        sa.Column("scheme_id", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("reference_number", sa.String(length=100), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("applied_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["farmer_id"], ["users.id"], name="fk_scheme_applications_farmer_id_users", ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["scheme_id"], ["government_schemes.id"], name="fk_scheme_applications_scheme_id_government_schemes", ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name="pk_scheme_applications"),
        sa.UniqueConstraint("farmer_id", "scheme_id", name="uq_scheme_applications_farmer_scheme"),
    )
    op.create_index("ix_scheme_applications_farmer_id", "scheme_applications", ["farmer_id"], unique=False)

    op.create_table(
        "article_categories",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("slug", sa.String(length=80), nullable=False),
        sa.Column("name_en", sa.String(length=120), nullable=False),
        sa.Column("name_te", sa.String(length=120), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_article_categories"),
        sa.UniqueConstraint("slug", name="uq_article_categories_slug"),
    )

    op.create_table(
        "knowledge_articles",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("slug", sa.String(length=160), nullable=False),
        sa.Column("category_id", sa.Integer(), nullable=False),
        sa.Column("crop_id", sa.Integer(), nullable=True),
        sa.Column("author_id", sa.Integer(), nullable=False),
        sa.Column("reviewer_id", sa.Integer(), nullable=True),
        sa.Column("status", sa.String(length=24), nullable=False),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["author_id"], ["users.id"], name="fk_knowledge_articles_author_id_users", ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["category_id"], ["article_categories.id"], name="fk_knowledge_articles_category_id_article_categories", ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["crop_id"], ["crops.id"], name="fk_knowledge_articles_crop_id_crops", ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["reviewer_id"], ["users.id"], name="fk_knowledge_articles_reviewer_id_users", ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id", name="pk_knowledge_articles"),
        sa.UniqueConstraint("slug", name="uq_knowledge_articles_slug"),
    )
    op.create_index("ix_knowledge_articles_status_cat", "knowledge_articles", ["status", "category_id"], unique=False)

    op.create_table(
        "article_translations",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("article_id", sa.Integer(), nullable=False),
        sa.Column("language", sa.String(length=8), nullable=False),
        sa.Column("title", sa.String(length=220), nullable=False),
        sa.Column("summary", sa.String(length=400), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["article_id"], ["knowledge_articles.id"], name="fk_article_translations_article_id_knowledge_articles", ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name="pk_article_translations"),
        sa.UniqueConstraint("article_id", "language", name="uq_article_translations_lang"),
    )
    op.create_index("ix_article_translations_article_id", "article_translations", ["article_id"], unique=False)

    op.create_table(
        "farmer_questions",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("farmer_id", sa.Integer(), nullable=False),
        sa.Column("crop_id", sa.Integer(), nullable=True),
        sa.Column("category", sa.String(length=64), nullable=False),
        sa.Column("title", sa.String(length=220), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=24), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["crop_id"], ["crops.id"], name="fk_farmer_questions_crop_id_crops", ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["farmer_id"], ["users.id"], name="fk_farmer_questions_farmer_id_users", ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name="pk_farmer_questions"),
    )
    op.create_index("ix_farmer_questions_farmer_id", "farmer_questions", ["farmer_id"], unique=False)
    op.create_index("ix_farmer_questions_status_cat", "farmer_questions", ["status", "category"], unique=False)

    op.create_table(
        "expert_answers",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("question_id", sa.Integer(), nullable=False),
        sa.Column("expert_id", sa.Integer(), nullable=False),
        sa.Column("answer_text", sa.Text(), nullable=False),
        sa.Column("is_accepted", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["expert_id"], ["users.id"], name="fk_expert_answers_expert_id_users", ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["question_id"], ["farmer_questions.id"], name="fk_expert_answers_question_id_farmer_questions", ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name="pk_expert_answers"),
    )
    op.create_index("ix_expert_answers_question_id", "expert_answers", ["question_id"], unique=False)

    op.create_table(
        "question_comments",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("question_id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("comment_text", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["question_id"], ["farmer_questions.id"], name="fk_question_comments_question_id_farmer_questions", ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], name="fk_question_comments_user_id_users", ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name="pk_question_comments"),
    )
    op.create_index("ix_question_comments_question_id", "question_comments", ["question_id"], unique=False)

    op.create_table(
        "notifications",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("type", sa.String(length=40), nullable=False),
        sa.Column("title_en", sa.String(length=180), nullable=False),
        sa.Column("title_te", sa.String(length=180), nullable=False),
        sa.Column("message_en", sa.Text(), nullable=False),
        sa.Column("message_te", sa.Text(), nullable=False),
        sa.Column("action_url", sa.String(length=255), nullable=True),
        sa.Column("is_read", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], name="fk_notifications_user_id_users", ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name="pk_notifications"),
    )
    op.create_index("ix_notifications_user_read", "notifications", ["user_id", "is_read"], unique=False)

    op.create_table(
        "audit_logs",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("actor_id", sa.Integer(), nullable=True),
        sa.Column("action", sa.String(length=100), nullable=False),
        sa.Column("entity_type", sa.String(length=80), nullable=False),
        sa.Column("entity_id", sa.String(length=64), nullable=True),
        sa.Column("details", sa.Text(), nullable=True),
        sa.Column("ip_address", sa.String(length=64), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["actor_id"], ["users.id"], name="fk_audit_logs_actor_id_users", ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id", name="pk_audit_logs"),
    )
    op.create_index("ix_audit_logs_entity", "audit_logs", ["entity_type", "entity_id"], unique=False)
    op.create_index("ix_audit_logs_created_at", "audit_logs", ["created_at"], unique=False)


def downgrade() -> None:
    op.drop_table("audit_logs")
    op.drop_table("notifications")
    op.drop_table("question_comments")
    op.drop_table("expert_answers")
    op.drop_table("farmer_questions")
    op.drop_table("article_translations")
    op.drop_table("knowledge_articles")
    op.drop_table("article_categories")
    op.drop_table("scheme_applications")
    op.drop_table("scheme_eligibility_rules")
    op.drop_table("government_schemes")
    op.drop_table("data_sync_logs")
    op.drop_table("price_alerts")
    op.drop_table("market_prices")
    op.drop_table("commodities")
    op.drop_table("markets")
    op.drop_table("farmer_crop_tasks")
    op.drop_table("farmer_crops")
    op.drop_table("crop_risk_windows")
    op.drop_table("crop_tasks")
    op.drop_table("crop_stages")
    op.drop_table("crop_templates")
    op.drop_table("crops")
    op.drop_table("refresh_tokens")
    op.drop_table("expert_profiles")
    op.drop_table("farmer_profiles")
    op.drop_table("users")
