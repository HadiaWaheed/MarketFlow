"""Business profile API endpoints."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.v1.endpoints.auth import get_current_user
from app.db.session import get_db
from app.schemas.auth import CurrentUserResponse
from app.schemas.business import BusinessCreate, BusinessResponse, BusinessUpdate
from app.services.business_service import (
    create_business,
    delete_business,
    get_business,
    list_businesses,
    update_business,
)
from app.services.core_errors import ResourceDatabaseError, ResourceNotFoundError

router = APIRouter(prefix="/businesses", tags=["businesses"])


def _require_db(db: Session | None) -> Session:
    if db is None:
        raise HTTPException(status_code=503, detail="Database unavailable")
    return db


@router.post("/", response_model=BusinessResponse, status_code=status.HTTP_201_CREATED)
def create(payload: BusinessCreate, current_user: CurrentUserResponse = Depends(get_current_user), db: Session | None = Depends(get_db)):
    db = _require_db(db)
    try:
        return create_business(db, current_user.id, payload)
    except ResourceDatabaseError as exc:
        raise HTTPException(status_code=503, detail="Business operation unavailable") from exc


@router.get("/", response_model=list[BusinessResponse])
def list_all(current_user: CurrentUserResponse = Depends(get_current_user), db: Session | None = Depends(get_db)):
    db = _require_db(db)
    try:
        return list_businesses(db, current_user.id)
    except ResourceDatabaseError as exc:
        raise HTTPException(status_code=503, detail="Business operation unavailable") from exc


@router.get("/{business_id}", response_model=BusinessResponse)
def read(business_id: uuid.UUID, current_user: CurrentUserResponse = Depends(get_current_user), db: Session | None = Depends(get_db)):
    db = _require_db(db)
    try:
        return get_business(db, business_id, current_user.id)
    except ResourceNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Business not found") from exc
    except ResourceDatabaseError as exc:
        raise HTTPException(status_code=503, detail="Business operation unavailable") from exc


@router.patch("/{business_id}", response_model=BusinessResponse)
def patch(business_id: uuid.UUID, payload: BusinessUpdate, current_user: CurrentUserResponse = Depends(get_current_user), db: Session | None = Depends(get_db)):
    db = _require_db(db)
    try:
        return update_business(db, business_id, current_user.id, payload)
    except ResourceNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Business not found") from exc
    except ResourceDatabaseError as exc:
        raise HTTPException(status_code=503, detail="Business operation unavailable") from exc


@router.delete("/{business_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete(business_id: uuid.UUID, current_user: CurrentUserResponse = Depends(get_current_user), db: Session | None = Depends(get_db)):
    db = _require_db(db)
    try:
        delete_business(db, business_id, current_user.id)
    except ResourceNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Business not found") from exc
    except ResourceDatabaseError as exc:
        raise HTTPException(status_code=503, detail="Business operation unavailable") from exc
