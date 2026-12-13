"""Tests for authenticated user profile management."""

import uuid
from datetime import datetime, timezone
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy.exc import SQLAlchemyError

from app.api.v1.endpoints import auth as auth_endpoint
from app.db.session import get_db
from app.main import app
from app.models.user import User
from app.schemas.auth import (
    CurrentUserResponse,
    UserProfileUpdate,
)
from app.services.auth_service import (
    ProfileUnavailableError,
    get_profile,
    update_profile,
)

client = TestClient(app)


def _user(*, full_name: str = "Test User") -> User:
    """Create an in-memory user for profile tests."""
    return User(
        id=uuid.uuid4(),
        full_name=full_name,
        email="test@example.com",
        hashed_password="argon2-hash-not-exposed",
        is_active=True,
        is_verified=False,
        created_at=datetime.now(timezone.utc),
    )


def _current_user(user: User) -> CurrentUserResponse:
    """Create a safe dependency result for a current user."""
    return CurrentUserResponse.model_validate(user)


def _override_db(db: object):
    """Create a database dependency override."""

    def override_get_db():
        yield db

    return override_get_db


def test_successful_profile_retrieval(monkeypatch) -> None:
    """The authenticated user should receive safe profile fields."""
    user = _user()
    monkeypatch.setattr(auth_endpoint, "get_profile", lambda db, user_id: user)

    app.dependency_overrides[auth_endpoint.get_current_user] = lambda: _current_user(user)
    app.dependency_overrides[get_db] = _override_db(object())
    try:
        response = client.get(
            "/api/v1/users/me",
            headers={"Authorization": "Bearer safe-test-token"},
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    body = response.json()
    assert body["full_name"] == "Test User"
    assert "hashed_password" not in body
    assert "password" not in body


def test_successful_full_name_update(monkeypatch) -> None:
    """PATCH should update and return only the safe profile fields."""
    user = _user()
    updated = _user(full_name="Updated Name")
    updated.id = user.id

    monkeypatch.setattr(
        auth_endpoint,
        "update_profile",
        lambda db, user_id, full_name: updated,
    )

    app.dependency_overrides[auth_endpoint.get_current_user] = lambda: _current_user(user)
    app.dependency_overrides[get_db] = _override_db(object())
    try:
        response = client.patch(
            "/api/v1/users/me",
            headers={"Authorization": "Bearer safe-test-token"},
            json={"full_name": "Updated Name"},
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    assert response.json()["full_name"] == "Updated Name"
    assert "hashed_password" not in response.json()


def test_empty_full_name_is_rejected() -> None:
    """An empty or whitespace-only full name should fail validation."""
    with pytest.raises(ValidationError):
        UserProfileUpdate(full_name="   ")


def test_full_name_over_150_characters_is_rejected() -> None:
    """Full names longer than 150 characters should fail validation."""
    with pytest.raises(ValidationError):
        UserProfileUpdate(full_name="A" * 151)


def test_missing_authentication_returns_401() -> None:
    """Profile endpoints should require a bearer token."""
    get_response = client.get("/api/v1/users/me")
    patch_response = client.patch(
        "/api/v1/users/me",
        json={"full_name": "Updated Name"},
    )

    assert get_response.status_code == 401
    assert patch_response.status_code == 401


def test_profile_database_failure_returns_503(monkeypatch) -> None:
    """Profile service database failures should return a safe 503 response."""
    user = _user()

    def unavailable(*args):
        raise ProfileUnavailableError("Profile unavailable")

    monkeypatch.setattr(auth_endpoint, "get_profile", unavailable)

    app.dependency_overrides[auth_endpoint.get_current_user] = lambda: _current_user(user)
    app.dependency_overrides[get_db] = _override_db(object())
    try:
        response = client.get(
            "/api/v1/users/me",
            headers={"Authorization": "Bearer safe-test-token"},
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 503
    assert response.json()["detail"] == "Profile unavailable"


def test_get_profile_service() -> None:
    """The profile service should return the active requested user."""
    user = _user()
    db = MagicMock()
    db.execute.return_value.scalar_one_or_none.return_value = user

    result = get_profile(db, str(user.id))

    assert result is user


def test_update_profile_service() -> None:
    """The profile service should trim and update full_name."""
    user = _user()
    db = MagicMock()
    db.execute.return_value.scalar_one_or_none.return_value = user

    result = update_profile(db, str(user.id), "  Updated Name  ")

    assert result is user
    assert user.full_name == "Updated Name"
    db.commit.assert_called_once_with()
    db.refresh.assert_called_once_with(user)


def test_update_profile_database_failure_rolls_back() -> None:
    """A profile update database failure should rollback and raise safely."""
    user = _user()
    db = MagicMock()
    db.execute.return_value.scalar_one_or_none.return_value = user
    db.commit.side_effect = SQLAlchemyError("database failure")

    with pytest.raises(ProfileUnavailableError, match="Profile update failed"):
        update_profile(db, str(user.id), "Updated Name")

    db.rollback.assert_called_once_with()
