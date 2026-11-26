
from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response, status
from sqlalchemy.orm import Session

from app.common.schemas import MessageResponse
from app.core.config import get_settings
from app.core.deps import get_current_user
from app.core.rate_limit import limiter
from app.core.security import (
    clear_refresh_cookie,
    set_refresh_cookie,
    verify_cookie_request_origin,
)
from app.db.session import get_db
from app.modules.auth.models import User
from app.modules.auth.schemas import (
    AuthTokenResponse,
    LoginRequest,
    RegisterRequest,
    UserSummary,
)
from app.modules.auth.service import AuthService

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=AuthTokenResponse,
    status_code=status.HTTP_201_CREATED,
)
@limiter.limit("5/minute")
def register(
    payload: RegisterRequest,
    request: Request,
    response: Response,
    db: Annotated[Session, Depends(get_db)],
):
    service = AuthService(db)
    auth_response, raw_refresh = service.register(
        payload, user_agent=request.headers.get("user-agent")
    )
    set_refresh_cookie(response, raw_refresh)
    return auth_response


@router.post("/login", response_model=AuthTokenResponse)
@limiter.limit("5/minute")
def login(
    payload: LoginRequest,
    request: Request,
    response: Response,
    db: Annotated[Session, Depends(get_db)],
):
    service = AuthService(db)
    auth_response, raw_refresh = service.login(
        payload, user_agent=request.headers.get("user-agent")
    )
    set_refresh_cookie(response, raw_refresh)
    return auth_response


@router.post("/refresh", response_model=AuthTokenResponse)
def refresh_token(
    request: Request,
    response: Response,
    db: Annotated[Session, Depends(get_db)],
):
    verify_cookie_request_origin(request)
    settings = get_settings()
    raw_refresh = request.cookies.get(settings.REFRESH_COOKIE_NAME)
    service = AuthService(db)
    auth_response, new_raw_refresh = service.rotate_refresh_token(
        raw_refresh, user_agent=request.headers.get("user-agent")
    )
    set_refresh_cookie(response, new_raw_refresh)
    return auth_response


@router.post("/logout", response_model=MessageResponse)
def logout(
    request: Request,
    response: Response,
    db: Annotated[Session, Depends(get_db)],
):
    verify_cookie_request_origin(request)
    settings = get_settings()
    raw_refresh = request.cookies.get(settings.REFRESH_COOKIE_NAME)
    service = AuthService(db)
    service.logout(raw_refresh)
    clear_refresh_cookie(response)
    return MessageResponse(message="Logged out successfully")


@router.get("/me", response_model=UserSummary)
def get_me(current_user: Annotated[User, Depends(get_current_user)]):
    return UserSummary.model_validate(current_user)
