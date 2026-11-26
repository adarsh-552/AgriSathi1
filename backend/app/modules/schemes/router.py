from typing import Annotated
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import get_db
from app.modules.auth.models import User
from app.modules.schemes.schemas import (
    EligibilityCheckRequest,
    EligibilityCheckResult,
    GovernmentSchemeOut,
    SchemeApplicationOut,
    SchemeApplicationRequest,
)
from app.modules.schemes.service import SchemeService

router = APIRouter(prefix="/schemes", tags=["Government Schemes"])


@router.get("", response_model=list[GovernmentSchemeOut])
def list_schemes(
    db: Annotated[Session, Depends(get_db)],
    scope: str | None = Query(default=None),
    state: str | None = Query(default=None),
):
    return SchemeService(db).list_schemes(scope=scope, state=state)


@router.post("/eligibility-check", response_model=list[EligibilityCheckResult])
def check_eligibility(
    payload: EligibilityCheckRequest,
    db: Annotated[Session, Depends(get_db)],
):
    return SchemeService(db).check_eligibility(payload)


@router.get("/applications/me", response_model=list[SchemeApplicationOut])
def list_my_applications(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    return SchemeService(db).list_applications(current_user)


@router.post("/{scheme_id}/apply", response_model=SchemeApplicationOut)
def track_scheme_application(
    scheme_id: int,
    payload: SchemeApplicationRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    return SchemeService(db).upsert_application(current_user, scheme_id, payload)


@router.get("/{scheme_id}", response_model=GovernmentSchemeOut)
def get_scheme(scheme_id: int, db: Annotated[Session, Depends(get_db)]):
    return SchemeService(db).get_scheme(scheme_id)
