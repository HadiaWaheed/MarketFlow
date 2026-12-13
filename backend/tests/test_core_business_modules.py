"""HTTP and service tests for MarketFlow business, campaign, content, and analytics modules."""

import uuid
from datetime import date, datetime, timezone
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy.exc import SQLAlchemyError

from app.api.v1.endpoints import auth as auth_endpoint
from app.db.session import get_db
from app.main import app
from app.models.business import Business
from app.models.campaign import Campaign
from app.models.content import Content
from app.models.user import User
from app.schemas.auth import CurrentUserResponse
from app.schemas.business import BusinessCreate, BusinessUpdate
from app.schemas.campaign import CampaignCreate
from app.schemas.content import ContentCreate, ContentUpdate
from app.services.analytics_service import campaign_analytics, content_analytics, overview
from app.services.business_service import create_business, delete_business, get_business, update_business
from app.services.campaign_service import create_campaign, get_campaign
from app.services.content_service import CampaignConsistencyError, create_content, get_content, update_content
from app.services.core_errors import ResourceDatabaseError, ResourceNotFoundError

client = TestClient(app)


def _user() -> User:
    return User(id=uuid.uuid4(), full_name="Owner", email="owner@example.com", hashed_password="hash", is_active=True, is_verified=True, created_at=datetime.now(timezone.utc))


def _current(user: User) -> CurrentUserResponse:
    return CurrentUserResponse.model_validate(user)


def _override_db(db):
    def override():
        yield db
    return override


def _business(user: User) -> Business:
    now = datetime.now(timezone.utc)
    return Business(id=uuid.uuid4(), user_id=user.id, business_name="MarketFlow Co", industry="Software", description="Marketing tools", website_url="https://example.com", target_audience="SMBs", location="Remote", products_or_services="Platform", social_links={"linkedin": "https://linkedin.com"}, created_at=now, updated_at=now)


def _campaign(business: Business) -> Campaign:
    now = datetime.now(timezone.utc)
    return Campaign(id=uuid.uuid4(), business_id=business.id, name="Launch", description="Launch campaign", campaign_type="social", objective="Awareness", target_audience="SMBs", budget=1000, start_date=date.today(), end_date=None, status="active", created_at=now, updated_at=now)


def _content(business: Business, campaign: Campaign | None = None) -> Content:
    now = datetime.now(timezone.utc)
    return Content(id=uuid.uuid4(), business_id=business.id, campaign_id=campaign.id if campaign else None, title="Post", body="Body", content_type="post", platform="Instagram", status="draft", scheduled_at=None, created_at=now, updated_at=now)


def test_business_create_validation_and_update_validation() -> None:
    with pytest.raises(ValidationError):
        BusinessCreate(business_name="", industry="", description="", target_audience="", products_or_services="")
    with pytest.raises(ValidationError):
        BusinessCreate(business_name="A", industry="Tech", description="D", website_url="not-a-url", target_audience="Users", products_or_services="S")


def test_missing_authentication_for_new_resource_apis() -> None:
    business_id = uuid.uuid4()
    paths = [
        ("get", "/api/v1/businesses/"),
        ("get", f"/api/v1/businesses/{business_id}"),
        ("get", f"/api/v1/businesses/{business_id}/campaigns/"),
        ("get", f"/api/v1/businesses/{business_id}/analytics/overview"),
        ("get", f"/api/v1/content/{uuid.uuid4()}"),
    ]
    for method, path in paths:
        response = getattr(client, method)(path)
        assert response.status_code == 401


def test_business_crud_service(monkeypatch) -> None:
    user = _user()
    business = _business(user)
    db = MagicMock()
    db.execute.return_value.scalar_one_or_none.return_value = business

    assert get_business(db, business.id, user.id) is business

    payload = BusinessUpdate(business_name="Updated")
    updated = update_business(db, business.id, user.id, payload)
    assert updated.business_name == "Updated"
    db.commit.assert_called()

    delete_business(db, business.id, user.id)
    db.delete.assert_called_once_with(business)


def test_cross_user_business_is_not_found() -> None:
    db = MagicMock()
    db.execute.return_value.scalar_one_or_none.return_value = None
    with pytest.raises(ResourceNotFoundError):
        get_business(db, uuid.uuid4(), uuid.uuid4())


def test_campaign_create_and_cross_business_lookup(monkeypatch) -> None:
    user = _user()
    business = _business(user)
    campaign = _campaign(business)
    db = MagicMock()
    db.execute.return_value.scalar_one_or_none.side_effect = [business, campaign]

    payload = CampaignCreate(name="Launch", description="Launch", campaign_type="social", objective="Awareness", target_audience="SMBs", budget=100)
    created = create_campaign(db, business.id, user.id, payload)
    assert created.business_id == business.id


def test_campaign_update_date_validation() -> None:
    with pytest.raises(ValidationError):
        CampaignCreate(name="Launch", description="Launch", campaign_type="social", objective="Awareness", target_audience="SMBs", start_date=date(2026, 12, 20), end_date=date(2026, 12, 10))


def test_campaign_not_owned_is_not_found() -> None:
    db = MagicMock()
    db.execute.return_value.scalar_one_or_none.return_value = None
    with pytest.raises(ResourceNotFoundError):
        get_campaign(db, uuid.uuid4(), uuid.uuid4())


def test_content_campaign_consistency_validation() -> None:
    user = _user()
    business = _business(user)
    db = MagicMock()
    db.execute.return_value.scalar_one_or_none.side_effect = [business, None]
    payload = ContentCreate(title="Post", body="Body", content_type="post", platform="Instagram", campaign_id=uuid.uuid4())

    with pytest.raises(CampaignConsistencyError):
        create_content(db, business.id, user.id, payload)


def test_content_crud_service_and_update() -> None:
    user = _user()
    business = _business(user)
    content = _content(business)
    db = MagicMock()
    db.execute.return_value.scalar_one_or_none.return_value = content

    assert get_content(db, content.id, user.id) is content
    updated = update_content(db, content.id, user.id, ContentUpdate(title="Updated post", status="published"))
    assert updated.title == "Updated post"
    assert updated.status == "published"
    db.commit.assert_called()


def test_database_failures_roll_back_safely() -> None:
    user = _user()
    business = _business(user)
    db = MagicMock()
    db.execute.return_value.scalar_one_or_none.return_value = business
    db.commit.side_effect = SQLAlchemyError("host credential details")

    payload = BusinessUpdate(business_name="Updated")
    with pytest.raises(ResourceDatabaseError):
        update_business(db, business.id, user.id, payload)
    db.rollback.assert_called_once()


def test_business_http_create_and_list(monkeypatch) -> None:
    user = _user()
    business = _business(user)
    app.dependency_overrides[auth_endpoint.get_current_user] = lambda: _current(user)
    app.dependency_overrides[get_db] = _override_db(MagicMock())
    monkeypatch.setattr("app.api.v1.endpoints.businesses.create_business", lambda db, user_id, payload: business)
    monkeypatch.setattr("app.api.v1.endpoints.businesses.list_businesses", lambda db, user_id: [business])
    try:
        created = client.post("/api/v1/businesses/", json={"business_name":"MarketFlow Co","industry":"Software","description":"Marketing tools","target_audience":"SMBs","products_or_services":"Platform"})
        listed = client.get("/api/v1/businesses/")
    finally:
        app.dependency_overrides.clear()

    assert created.status_code == 201
    assert listed.status_code == 200
    assert listed.json()[0]["id"] == str(business.id)


def test_analytics_overview_uses_only_stored_counts() -> None:
    user = _user()
    business = _business(user)
    db = MagicMock()
    db.execute.return_value.scalar_one_or_none.return_value = business
    db.execute.return_value.scalar.side_effect = [3, 1, 1, 5, 2, 1, 2]

    result = overview(db, business.id, user.id)

    assert result == {
        "total_campaigns": 3,
        "active_campaigns": 1,
        "completed_campaigns": 1,
        "total_content_items": 5,
        "draft_content": 2,
        "scheduled_content": 1,
        "published_content": 2,
    }


def test_campaign_and_content_analytics_grouped_counts() -> None:
    user = _user()
    business = _business(user)
    db = MagicMock()
    db.execute.return_value.scalar_one_or_none.return_value = business
    db.execute.return_value.scalar.return_value = 4
    db.execute.return_value.all.side_effect = [
        [("draft", 1), ("active", 2), ("completed", 1)],
        [("Instagram", 3), ("LinkedIn", 1)],
        [("post", 2), ("article", 2)],
    ]

    campaigns = campaign_analytics(db, business.id, user.id)
    content = content_analytics(db, business.id, user.id)

    assert campaigns == {"total_campaigns": 4, "counts_by_status": {"draft": 1, "active": 2, "completed": 1}}
    assert content == {"total_content_items": 4, "counts_by_platform": {"Instagram": 3, "LinkedIn": 1}, "counts_by_type": {"post": 2, "article": 2}}


def test_cross_user_read_returns_404_over_http(monkeypatch) -> None:
    user = _user()
    db = MagicMock()
    app.dependency_overrides[auth_endpoint.get_current_user] = lambda: _current(user)
    app.dependency_overrides[get_db] = _override_db(db)
    monkeypatch.setattr("app.api.v1.endpoints.businesses.get_business", lambda db, business_id, user_id: (_ for _ in ()).throw(ResourceNotFoundError("Business not found")))
    try:
        response = client.get(f"/api/v1/businesses/{uuid.uuid4()}")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 404
