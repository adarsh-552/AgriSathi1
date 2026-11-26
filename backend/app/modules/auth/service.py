import secrets
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.common.enums import UserRole
from app.core.config import get_settings
from app.core.security import (
    create_access_token,
    generate_refresh_token,
    hash_password,
    hash_refresh_token,
    password_needs_rehash,
    verify_password,
)
from app.modules.admin.models import AuditLog
from app.modules.auth.models import RefreshToken, User
from app.modules.auth.repository import AuthRepository
from app.modules.auth.schemas import (
    AuthTokenResponse,
    LoginRequest,
    RegisterRequest,
    UserSummary,
)
from app.modules.users.models import ExpertProfile, FarmerProfile


class AuthService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = AuthRepository(db)
        self.settings = get_settings()

    def register(
        self, payload: RegisterRequest, user_agent: str | None = None
    ) -> tuple[AuthTokenResponse, str]:
        normalized_email = payload.email.lower().strip()
        if self.repo.get_user_by_email(normalized_email):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="An account with this email already exists",
            )

        user = User(
            email=normalized_email,
            full_name=payload.full_name.strip(),
            phone=payload.phone,
            password_hash=hash_password(payload.password),
            role=payload.role,
            preferred_language=payload.preferred_language,
            is_active=True,
            is_verified=False,
        )
        self.repo.create_user(user)

        if payload.role == UserRole.FARMER.value:
            self.db.add(
                FarmerProfile(
                    user_id=user.id,
                    state=payload.state,
                    district=payload.district,
                    land_size_acres=Decimal("2.50"),
                )
            )
        elif payload.role == UserRole.EXPERT.value:
            self.db.add(
                ExpertProfile(
                    user_id=user.id,
                    specialization=payload.specialization or "Agronomy & Crop Protection",
                    experience_years=3,
                    verified_badge=False,
                )
            )

        self.db.add(
            AuditLog(
                actor_id=user.id,
                action="user_registered",
                entity_type="user",
                entity_id=str(user.id),
                details=f"Registered role={user.role}",
                created_at=datetime.now(timezone.utc),
            )
        )

        token_response, raw_refresh = self._issue_tokens(user, user_agent=user_agent)
        self.db.commit()
        return token_response, raw_refresh

    def login(
        self, payload: LoginRequest, user_agent: str | None = None
    ) -> tuple[AuthTokenResponse, str]:
        user = self.repo.get_user_by_email(payload.email)
        if not user or not verify_password(payload.password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password",
            )
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Account is deactivated. Contact administrator.",
            )

        if password_needs_rehash(user.password_hash):
            user.password_hash = hash_password(payload.password)

        token_response, raw_refresh = self._issue_tokens(user, user_agent=user_agent)
        self.db.commit()
        return token_response, raw_refresh

    def rotate_refresh_token(
        self, raw_refresh_token: str | None, user_agent: str | None = None
    ) -> tuple[AuthTokenResponse, str]:
        if not raw_refresh_token:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh token missing",
            )

        token_hash = hash_refresh_token(raw_refresh_token)
        stored = self.repo.get_refresh_token_by_hash(token_hash)
        if not stored:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token",
            )

        now = datetime.now(timezone.utc)
        expires_at = stored.expires_at
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)

        if stored.revoked:
            # Refresh token reuse detected -> revoke entire token family
            self.repo.revoke_family(stored.family_id)
            self.db.commit()
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh token reuse detected. Please sign in again.",
            )

        if expires_at <= now:
            stored.revoked = True
            self.db.commit()
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh token expired",
            )

        user = self.repo.get_user_by_id(stored.user_id)
        if not user or not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User inactive or unavailable",
            )

        new_raw_refresh = generate_refresh_token()
        new_hash = hash_refresh_token(new_raw_refresh)
        self.repo.mark_token_rotated(stored, replaced_by_hash=new_hash)
        self.repo.create_refresh_token(
            RefreshToken(
                user_id=user.id,
                token_hash=new_hash,
                family_id=stored.family_id,
                expires_at=now + timedelta(days=self.settings.REFRESH_TOKEN_EXPIRE_DAYS),
                revoked=False,
                created_at=now,
                user_agent=user_agent,
            )
        )

        access_token = create_access_token(subject=str(user.id), role=user.role)
        self.db.commit()
        return (
            AuthTokenResponse(
                access_token=access_token,
                expires_in_seconds=self.settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
                user=UserSummary.model_validate(user),
            ),
            new_raw_refresh,
        )

    def logout(self, raw_refresh_token: str | None) -> None:
        if not raw_refresh_token:
            return
        token_hash = hash_refresh_token(raw_refresh_token)
        stored = self.repo.get_refresh_token_by_hash(token_hash)
        if stored:
            self.repo.revoke_family(stored.family_id)
            self.db.commit()



    def _issue_tokens(
        self, user: User, user_agent: str | None = None
    ) -> tuple[AuthTokenResponse, str]:
        now = datetime.now(timezone.utc)
        raw_refresh = generate_refresh_token()
        token_hash = hash_refresh_token(raw_refresh)
        family_id = secrets.token_hex(16)
        self.repo.create_refresh_token(
            RefreshToken(
                user_id=user.id,
                token_hash=token_hash,
                family_id=family_id,
                expires_at=now + timedelta(days=self.settings.REFRESH_TOKEN_EXPIRE_DAYS),
                revoked=False,
                created_at=now,
                user_agent=user_agent,
            )
        )
        access_token = create_access_token(subject=str(user.id), role=user.role)
        return (
            AuthTokenResponse(
                access_token=access_token,
                expires_in_seconds=self.settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
                user=UserSummary.model_validate(user),
            ),
            raw_refresh,
        )
