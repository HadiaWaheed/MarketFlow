"""Analytics calculated only from stored MarketFlow records."""

import uuid

from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.models.business import Business
from app.models.campaign import Campaign
from app.models.content import Content
from app.services.core_errors import ResourceDatabaseError, ResourceNotFoundError


def _uuid(value: uuid.UUID | str) -> uuid.UUID:
    return value if isinstance(value, uuid.UUID) else uuid.UUID(str(value))


def verify_owned_business(db: Session, business_id: uuid.UUID | str, user_id: uuid.UUID | str) -> Business:
    try:
        result = db.execute(select(Business).where(Business.id == _uuid(business_id), Business.user_id == _uuid(user_id)))
        business = result.scalar_one_or_none()
    except (SQLAlchemyError, ValueError) as exc:
        raise ResourceDatabaseError("Analytics lookup failed") from exc
    if business is None:
        raise ResourceNotFoundError("Business not found")
    return business


def _count(db: Session, statement) -> int:
    try:
        value = db.execute(statement).scalar()
        return int(value or 0)
    except SQLAlchemyError as exc:
        raise ResourceDatabaseError("Analytics calculation failed") from exc


def _group_counts(db: Session, statement) -> dict[str, int]:
    try:
        rows = db.execute(statement).all()
        return {str(value): int(count) for value, count in rows}
    except SQLAlchemyError as exc:
        raise ResourceDatabaseError("Analytics calculation failed") from exc


def overview(db: Session, business_id: uuid.UUID | str, user_id: uuid.UUID | str) -> dict[str, int]:
    business = verify_owned_business(db, business_id, user_id)
    return {
        "total_campaigns": _count(db, select(func.count()).select_from(Campaign).where(Campaign.business_id == business.id)),
        "active_campaigns": _count(db, select(func.count()).select_from(Campaign).where(Campaign.business_id == business.id, Campaign.status == "active")),
        "completed_campaigns": _count(db, select(func.count()).select_from(Campaign).where(Campaign.business_id == business.id, Campaign.status == "completed")),
        "total_content_items": _count(db, select(func.count()).select_from(Content).where(Content.business_id == business.id)),
        "draft_content": _count(db, select(func.count()).select_from(Content).where(Content.business_id == business.id, Content.status == "draft")),
        "scheduled_content": _count(db, select(func.count()).select_from(Content).where(Content.business_id == business.id, Content.status == "scheduled")),
        "published_content": _count(db, select(func.count()).select_from(Content).where(Content.business_id == business.id, Content.status == "published")),
    }


def campaign_analytics(db: Session, business_id: uuid.UUID | str, user_id: uuid.UUID | str) -> dict:
    business = verify_owned_business(db, business_id, user_id)
    total = _count(db, select(func.count()).select_from(Campaign).where(Campaign.business_id == business.id))
    counts = _group_counts(db, select(Campaign.status, func.count()).where(Campaign.business_id == business.id).group_by(Campaign.status))
    return {"total_campaigns": total, "counts_by_status": counts}


def content_analytics(db: Session, business_id: uuid.UUID | str, user_id: uuid.UUID | str) -> dict:
    business = verify_owned_business(db, business_id, user_id)
    total = _count(db, select(func.count()).select_from(Content).where(Content.business_id == business.id))
    platforms = _group_counts(db, select(Content.platform, func.count()).where(Content.business_id == business.id).group_by(Content.platform))
    types = _group_counts(db, select(Content.content_type, func.count()).where(Content.business_id == business.id).group_by(Content.content_type))
    return {"total_content_items": total, "counts_by_platform": platforms, "counts_by_type": types}
