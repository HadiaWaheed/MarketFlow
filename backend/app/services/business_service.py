"""Service layer for authenticated business profile management."""

import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.models.business import Business
from app.services.core_errors import (
    ResourceDatabaseError,
    ResourceNotFoundError,
)


def _uuid(value: uuid.UUID | str) -> uuid.UUID:
    return value if isinstance(value, uuid.UUID) else uuid.UUID(str(value))


def create_business(db: Session, user_id: uuid.UUID | str, payload: Any) -> Business:
    """Create a business owned by the authenticated user."""
    try:
        changes = payload.model_dump(mode="python")
        if changes.get("website_url") is not None:
            changes["website_url"] = str(changes["website_url"])
        business = Business(user_id=_uuid(user_id), **changes)
        db.add(business)
        db.commit()
        db.refresh(business)
        return business
    except SQLAlchemyError as exc:
        db.rollback()
        raise ResourceDatabaseError("Business creation failed") from exc


def list_businesses(db: Session, user_id: uuid.UUID | str) -> list[Business]:
    """List only businesses owned by the supplied user."""
    try:
        result = db.execute(
            select(Business)
            .where(Business.user_id == _uuid(user_id))
            .order_by(Business.created_at.desc())
        )
        return list(result.scalars().all())
    except SQLAlchemyError as exc:
        raise ResourceDatabaseError("Business listing failed") from exc


def get_business(db: Session, business_id: uuid.UUID | str, user_id: uuid.UUID | str) -> Business:
    """Return an owned business or raise a not-found resource error."""
    try:
        result = db.execute(
            select(Business).where(
                Business.id == _uuid(business_id),
                Business.user_id == _uuid(user_id),
            )
        )
        business = result.scalar_one_or_none()
    except (SQLAlchemyError, ValueError) as exc:
        raise ResourceDatabaseError("Business lookup failed") from exc
    if business is None:
        raise ResourceNotFoundError("Business not found")
    return business


def update_business(db: Session, business_id: uuid.UUID | str, user_id: uuid.UUID | str, payload: Any) -> Business:
    """Apply explicitly supplied fields to an owned business."""
    business = get_business(db, business_id, user_id)
    try:
        changes = payload.model_dump(exclude_unset=True, mode="python")
        if "website_url" in changes and changes["website_url"] is not None:
            changes["website_url"] = str(changes["website_url"])
        for field, value in changes.items():
            setattr(business, field, value)
        db.commit()
        db.refresh(business)
        return business
    except SQLAlchemyError as exc:
        db.rollback()
        raise ResourceDatabaseError("Business update failed") from exc


def delete_business(db: Session, business_id: uuid.UUID | str, user_id: uuid.UUID | str) -> None:
    """Delete an owned business and its cascading campaigns/content."""
    business = get_business(db, business_id, user_id)
    try:
        db.delete(business)
        db.commit()
    except SQLAlchemyError as exc:
        db.rollback()
        raise ResourceDatabaseError("Business deletion failed") from exc
