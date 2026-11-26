from datetime import datetime
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.common.enums import UserRole
from app.modules.auth.models import RefreshToken, User


class AuthRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_user_by_email(self, email: str) -> User | None:
        return self.db.scalar(select(User).where(User.email == email.lower().strip()))

    def get_user_by_id(self, user_id: int) -> User | None:
        return self.db.get(User, user_id)

    def admin_exists(self) -> bool:
        return (
            self.db.scalar(
                select(User.id).where(User.role == UserRole.ADMIN.value).limit(1)
            )
            is not None
        )

    def create_user(self, user: User) -> User:
        self.db.add(user)
        self.db.flush()
        return user

    def create_refresh_token(self, token: RefreshToken) -> RefreshToken:
        self.db.add(token)
        self.db.flush()
        return token
    def get_refresh_token_by_hash(self, token_hash: str) -> RefreshToken | None:
        return self.db.scalar(
        select(RefreshToken)
        .where(RefreshToken.token_hash == token_hash)
        .with_for_update()
    )
    def revoke_family(self, family_id: str) -> None:
        self.db.execute(
            update(RefreshToken)
            .where(RefreshToken.family_id == family_id)
            .values(revoked=True)
        )

    def revoke_user_tokens(self, user_id: int) -> None:
        self.db.execute(
            update(RefreshToken)
            .where(RefreshToken.user_id == user_id)
            .values(revoked=True)
        )

    def mark_token_rotated(self, token: RefreshToken, replaced_by_hash: str) -> None:
        token.revoked = True
        token.replaced_by_hash = replaced_by_hash
        self.db.add(token)
        self.db.flush()
