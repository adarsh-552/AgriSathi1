from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.auth.models import User
from app.modules.users.models import ExpertProfile, FarmerProfile


class UserRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_farmer_profile(self, user_id: int) -> FarmerProfile | None:
        return self.db.scalar(
            select(FarmerProfile).where(FarmerProfile.user_id == user_id)
        )

    def get_expert_profile(self, user_id: int) -> ExpertProfile | None:
        return self.db.scalar(
            select(ExpertProfile).where(ExpertProfile.user_id == user_id)
        )

    def save_user(self, user: User) -> User:
        self.db.add(user)
        self.db.flush()
        return user
