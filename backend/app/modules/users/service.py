from decimal import Decimal
from sqlalchemy.orm import Session

from app.common.enums import UserRole
from app.modules.auth.models import User
from app.modules.users.models import ExpertProfile, FarmerProfile
from app.modules.users.repository import UserRepository
from app.modules.users.schemas import (
    ExpertProfileOut,
    FarmerProfileOut,
    ProfileResponse,
    ProfileUpdateRequest,
)


class UserService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = UserRepository(db)

    def get_profile(self, user: User) -> ProfileResponse:
        farmer = self.repo.get_farmer_profile(user.id)
        expert = self.repo.get_expert_profile(user.id)
        return ProfileResponse(
            id=user.id,
            email=user.email,
            full_name=user.full_name,
            phone=user.phone,
            role=user.role,
            preferred_language=user.preferred_language,
            farmer_profile=FarmerProfileOut.model_validate(farmer) if farmer else None,
            expert_profile=ExpertProfileOut.model_validate(expert) if expert else None,
        )

    def update_profile(self, user: User, payload: ProfileUpdateRequest) -> ProfileResponse:
        if payload.full_name is not None:
            user.full_name = payload.full_name.strip()
        if payload.phone is not None:
            user.phone = payload.phone.strip() or None
        if payload.preferred_language is not None:
            user.preferred_language = payload.preferred_language

        if user.role == UserRole.FARMER.value:
            farmer = self.repo.get_farmer_profile(user.id)
            if not farmer:
                farmer = FarmerProfile(
                    user_id=user.id,
                    state=payload.state or "Telangana",
                    district=payload.district or "Warangal",
                    land_size_acres=payload.land_size_acres or Decimal("2.50"),
                )
                self.db.add(farmer)
            if payload.state is not None:
                farmer.state = payload.state
            if payload.district is not None:
                farmer.district = payload.district
            if payload.mandal_or_village is not None:
                farmer.mandal_or_village = payload.mandal_or_village
            if payload.land_size_acres is not None:
                farmer.land_size_acres = payload.land_size_acres
            if payload.soil_type is not None:
                farmer.soil_type = payload.soil_type
            if payload.irrigation_source is not None:
                farmer.irrigation_source = payload.irrigation_source
            if payload.farmer_category is not None:
                farmer.farmer_category = payload.farmer_category

        if user.role == UserRole.EXPERT.value:
            expert = self.repo.get_expert_profile(user.id)
            if not expert:
                expert = ExpertProfile(user_id=user.id)
                self.db.add(expert)
            if payload.specialization is not None:
                expert.specialization = payload.specialization
            if payload.qualification is not None:
                expert.qualification = payload.qualification
            if payload.experience_years is not None:
                expert.experience_years = payload.experience_years
            if payload.organization is not None:
                expert.organization = payload.organization
            if payload.bio is not None:
                expert.bio = payload.bio

        self.db.commit()
        self.db.refresh(user)
        return self.get_profile(user)
