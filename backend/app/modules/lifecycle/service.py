from datetime import date, datetime, timedelta, timezone
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.common.enums import NotificationType, TaskStatus
from app.common.exceptions import bad_request, forbidden, not_found
from app.modules.auth.models import User
from app.modules.crops.models import Crop, CropRiskWindow, CropStage, CropTemplate
from app.modules.crops.repository import CropRepository
from app.modules.crops.schemas import CropRiskWindowOut, CropStageOut
from app.modules.lifecycle.models import FarmerCrop, FarmerCropTask
from app.modules.lifecycle.repository import LifecycleRepository
from app.modules.lifecycle.schemas import (
    DashboardNotificationSummary,
    DashboardPriceSummary,
    DashboardQuestionSummary,
    DashboardSchemeSummary,
    FarmerCropCreateRequest,
    FarmerCropOut,
    FarmerCropStatusUpdate,
    FarmerCropTaskOut,
    FarmerCropTaskUpdateRequest,
    FarmerDashboardResponse,
)
from app.modules.markets.models import Commodity, Market, MarketPrice
from app.modules.notifications.models import Notification
from app.modules.questions.models import FarmerQuestion
from app.modules.schemes.models import GovernmentScheme


class LifecycleService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = LifecycleRepository(db)
        self.crop_repo = CropRepository(db)

    def create_farmer_crop(
        self, farmer: User, payload: FarmerCropCreateRequest
    ) -> FarmerCropOut:
        crop = self.db.get(Crop, payload.crop_id)
        if not crop:
            raise not_found("Crop")
        template = self.crop_repo.get_template(payload.template_id)
        if not template or template.crop_id != crop.id:
            raise bad_request("Selected crop template does not match crop")

        expected_harvest = payload.sowing_date + timedelta(days=template.duration_days)
        fc = FarmerCrop(
            farmer_id=farmer.id,
            crop_id=crop.id,
            template_id=template.id,
            plot_name=payload.plot_name.strip(),
            area_acres=payload.area_acres,
            sowing_date=payload.sowing_date,
            expected_harvest_date=expected_harvest,
            notes=payload.notes,
        )
        self.db.add(fc)
        self.db.flush()

        for stage in template.stages:
            for task in stage.tasks:
                scheduled = payload.sowing_date + timedelta(days=task.offset_days)
                reminder = scheduled - timedelta(days=1)
                self.db.add(
                    FarmerCropTask(
                        farmer_crop_id=fc.id,
                        template_task_id=task.id,
                        stage_name_en=stage.name_en,
                        stage_name_te=stage.name_te,
                        title_en=task.title_en,
                        title_te=task.title_te,
                        instructions_en=task.instructions_en,
                        instructions_te=task.instructions_te,
                        category=task.category,
                        scheduled_date=scheduled,
                        reminder_date=reminder,
                        status=TaskStatus.PENDING.value,
                    )
                )

        self.db.add(
            Notification(
                user_id=farmer.id,
                type=NotificationType.CROP_TASK.value,
                title_en=f"Lifecycle plan ready for {crop.name_en}",
                title_te=f"{crop.name_te} పంట ప్రణాళిక సిద్ధమైంది",
                message_en=(
                    f"Plot '{fc.plot_name}' scheduled from {fc.sowing_date} to "
                    f"expected harvest {fc.expected_harvest_date}."
                ),
                message_te=(
                    f"'{fc.plot_name}' పొలానికి {fc.sowing_date} నుండి "
                    f"{fc.expected_harvest_date} వరకు పంట పనులు సిద్ధమయ్యాయి."
                ),
                action_url="/crops",
                is_read=False,
                created_at=datetime.now(timezone.utc),
            )
        )
        self.db.commit()
        return self.get_farmer_crop(farmer, fc.id)

    def list_farmer_crops(self, farmer: User) -> list[FarmerCropOut]:
        rows = self.repo.list_farmer_crops(farmer.id)
        return [self._serialize_farmer_crop(fc) for fc in rows]

    def get_farmer_crop(self, farmer: User, farmer_crop_id: int) -> FarmerCropOut:
        fc = self.repo.get_farmer_crop(farmer_crop_id)
        if not fc:
            raise not_found("Farmer crop")
        if fc.farmer_id != farmer.id and farmer.role != "admin":
            raise forbidden()
        return self._serialize_farmer_crop(fc)

    def update_farmer_crop_status(
        self, farmer: User, farmer_crop_id: int, payload: FarmerCropStatusUpdate
    ) -> FarmerCropOut:
        fc = self.repo.get_farmer_crop(farmer_crop_id)
        if not fc:
            raise not_found("Farmer crop")
        if fc.farmer_id != farmer.id and farmer.role != "admin":
            raise forbidden()
        fc.status = payload.status
        if payload.notes is not None:
            fc.notes = payload.notes
        self.db.commit()
        return self._serialize_farmer_crop(fc)

    def update_task(
        self, farmer: User, task_id: int, payload: FarmerCropTaskUpdateRequest
    ) -> FarmerCropTaskOut:
        task = self.repo.get_task(task_id)
        if not task:
            raise not_found("Crop task")
        fc = self.db.get(FarmerCrop, task.farmer_crop_id)
        if not fc or (fc.farmer_id != farmer.id and farmer.role != "admin"):
            raise forbidden()
        task.status = payload.status
        task.completed_at = (
            datetime.now(timezone.utc) if payload.status == TaskStatus.COMPLETED.value else None
        )
        if payload.farmer_notes is not None:
            task.farmer_notes = payload.farmer_notes
        self.db.commit()
        self.db.refresh(task)
        return FarmerCropTaskOut.model_validate(task)

    def get_dashboard(self, farmer: User) -> FarmerDashboardResponse:
        today = date.today()
        active_crops = [
            c for c in self.list_farmer_crops(farmer) if c.status == "active"
        ]
        todays_tasks = [
            FarmerCropTaskOut.model_validate(t)
            for t in self.repo.list_tasks_for_farmer(farmer.id, today - timedelta(days=3), today)
        ]
        upcoming_reminders = [
            FarmerCropTaskOut.model_validate(t)
            for t in self.repo.list_tasks_for_farmer(
                farmer.id, today + timedelta(days=1), today + timedelta(days=7)
            )
        ]

        latest_date = self.db.scalar(select(func.max(MarketPrice.arrival_date)))
        latest_prices: list[DashboardPriceSummary] = []
        if latest_date:
            rows = self.db.execute(
                select(MarketPrice, Market, Commodity)
                .join(Market, MarketPrice.market_id == Market.id)
                .join(Commodity, MarketPrice.commodity_id == Commodity.id)
                .where(MarketPrice.arrival_date == latest_date)
                .limit(6)
            ).all()
            for mp, m, c in rows:
                latest_prices.append(
                    DashboardPriceSummary(
                        commodity_name_en=c.name_en,
                        commodity_name_te=c.name_te,
                        market_name_en=m.name_en,
                        market_name_te=m.name_te,
                        arrival_date=mp.arrival_date,
                        modal_price=mp.modal_price,
                        unit=c.unit,
                        is_demo_data=mp.is_demo_data,
                    )
                )

        scheme_rows = self.db.scalars(
            select(GovernmentScheme)
            .where(GovernmentScheme.is_active.is_(True))
            .limit(4)
        ).all()
        schemes = [
            DashboardSchemeSummary(
                id=s.id,
                title_en=s.title_en,
                title_te=s.title_te,
                scope=s.scope,
                benefit_amount_desc=s.benefit_amount_desc,
                is_demo_data=s.is_demo_data,
            )
            for s in scheme_rows
        ]

        q_rows = self.db.scalars(
            select(FarmerQuestion)
            .where(FarmerQuestion.farmer_id == farmer.id)
            .order_by(FarmerQuestion.created_at.desc())
            .limit(5)
        ).all()
        recent_questions = [
            DashboardQuestionSummary(
                id=q.id,
                title=q.title,
                category=q.category,
                status=q.status,
                created_at=q.created_at,
            )
            for q in q_rows
        ]

        notif_rows = self.db.scalars(
            select(Notification)
            .where(Notification.user_id == farmer.id)
            .order_by(Notification.created_at.desc())
            .limit(6)
        ).all()
        unread_count = self.db.scalar(
            select(func.count(Notification.id)).where(
                Notification.user_id == farmer.id,
                Notification.is_read.is_(False),
            )
        ) or 0

        return FarmerDashboardResponse(
            active_crops=active_crops,
            todays_tasks=todays_tasks,
            upcoming_reminders=upcoming_reminders,
            latest_prices=latest_prices,
            schemes=schemes,
            recent_questions=recent_questions,
            notifications=[
                DashboardNotificationSummary(
                    id=n.id,
                    type=n.type,
                    title_en=n.title_en,
                    title_te=n.title_te,
                    message_en=n.message_en,
                    message_te=n.message_te,
                    is_read=n.is_read,
                    created_at=n.created_at,
                )
                for n in notif_rows
            ],
            unread_notifications_count=unread_count,
        )

    def _serialize_farmer_crop(self, fc: FarmerCrop) -> FarmerCropOut:
        crop = self.db.get(Crop, fc.crop_id)
        template = self.crop_repo.get_template(fc.template_id)
        today = date.today()
        days_elapsed = max(0, (today - fc.sowing_date).days)
        duration = template.duration_days if template else 120
        progress = min(100, max(0, int((days_elapsed / max(1, duration)) * 100)))

        current_stage_en = "Completed"
        current_stage_te = "పూర్తయింది"
        stages_out: list[CropStageOut] = []
        risks_out: list[CropRiskWindowOut] = []

        if template:
            stages_out = [CropStageOut.model_validate(s) for s in template.stages]
            for s in template.stages:
                if s.start_day <= days_elapsed <= s.end_day:
                    current_stage_en = s.name_en
                    current_stage_te = s.name_te
                    break
            else:
                if template.stages and days_elapsed < template.stages[0].start_day:
                    current_stage_en = template.stages[0].name_en
                    current_stage_te = template.stages[0].name_te

            for r in template.risk_windows:
                if r.start_day - 5 <= days_elapsed <= r.end_day:
                    risks_out.append(CropRiskWindowOut.model_validate(r))

        completed_tasks = sum(
            1 for t in fc.tasks if t.status == TaskStatus.COMPLETED.value
        )

        return FarmerCropOut(
            id=fc.id,
            farmer_id=fc.farmer_id,
            crop_id=fc.crop_id,
            template_id=fc.template_id,
            crop_name_en=crop.name_en if crop else "",
            crop_name_te=crop.name_te if crop else "",
            template_name_en=template.name_en if template else "",
            template_name_te=template.name_te if template else "",
            plot_name=fc.plot_name,
            area_acres=fc.area_acres,
            sowing_date=fc.sowing_date,
            expected_harvest_date=fc.expected_harvest_date,
            status=fc.status,
            notes=fc.notes,
            days_elapsed=days_elapsed,
            total_duration_days=duration,
            progress_percent=progress,
            current_stage_en=current_stage_en,
            current_stage_te=current_stage_te,
            completed_tasks=completed_tasks,
            total_tasks=len(fc.tasks),
            active_risks=risks_out,
            stages=stages_out,
            tasks=[FarmerCropTaskOut.model_validate(t) for t in fc.tasks],
        )
