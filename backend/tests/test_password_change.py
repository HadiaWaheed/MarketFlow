"""Tests for authenticated password change behavior."""

import uuid
from datetime import datetime, timezone
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy.exc import SQLAlchemyError

from app.api.v1.endpoints import auth as auth_endpoint
from app.core.security import hash_password, verify_password
from app.db.session import get_db
from app.main import app
from app.models.user import User
from app.schemas.auth import ChangePasswordRequest, CurrentUserResponse
from app.services.auth_service import (
    IncorrectCurrentPasswordError,
    PasswordReuseError,
    ProfileUnavailableError,
    change_password,
)

client = TestClient(app)


def _user(password: str = "CurrentPass123") -> User:
    """Create an in-memory user with a real Argon2 password hash."""
    return User(
        id=uuid.uuid4(),
        full_name="Test User",
        email="test@example.com",
        hashed_password=hash_password(password),
        is_active=True,
        is_verified=False,
        created_at=datetime.now(timezone.utc),
    )


def _mock_session(user: User) -> MagicMock:
    """Create a mocked SQLAlchemy session containing a user."""
    db = MagicMock()
    db.execute.return_value.scalar_one_or_none.return_value = user
    return db


def _override_db(db: object):
    """Create a database dependency override."""

    def override_get_db():
        yield db

    return override_get_db


def test_successful_password_change(monkeypatch) -> None:
    """A valid current and new password should change the hash safely."""
    user = _user("CurrentPass123")

    def mock_change_password(db, user_id, current_password, new_password):
        assert user_id == str(user.id)
        user.hashed_password = hash_password(new_password)
        return user

    monkeypatch.setattr(auth_endpoint, "change_password", mock_change_password)

    app.dependency_overrides[auth_endpoint.get_current_user] = lambda: (
        CurrentUserResponse.model_validate(user)
    )
    app.dependency_overrides[get_db] = _override_db(object())
    try:
        response = client.post(
            "/api/v1/users/me/password",
            json={
                "current_password": "CurrentPass123",
                "new_password": "NewPassword123",
            },
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    assert response.json() == {"message": "Password changed successfully"}
    assert "password" not in response.text
    assert "hashed_password" not in response.text


def test_incorrect_current_password(monkeypatch) -> None:
    """An incorrect current password should return HTTP 400."""
    user = _user("CurrentPass123")

    def mock_change_password(*args, **kwargs):
        raise IncorrectCurrentPasswordError("Current password is incorrect")

    monkeypatch.setattr(auth_endpoint, "change_password", mock_change_password)

    app.dependency_overrides[auth_endpoint.get_current_user] = lambda: (
        CurrentUserResponse.model_validate(user)
    )
    app.dependency_overrides[get_db] = _override_db(object())
    try:
        response = client.post(
            "/api/v1/users/me/password",
            json={
                "current_password": "WrongPassword123",
                "new_password": "NewPassword123",
            },
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 400


def test_new_password_same_as_current_password_is_rejected() -> None:
    """A reused password should fail request validation."""
    with pytest.raises(ValidationError):
        ChangePasswordRequest(
            current_password="SamePassword123",
            new_password="SamePassword123",
        )


def test_invalid_new_password_is_rejected() -> None:
    """The new password must follow the registration-strength policy."""
    with pytest.raises(ValidationError):
        ChangePasswordRequest(
            current_password="CurrentPass123",
            new_password="weak",
        )


def test_missing_authentication_returns_401() -> None:
    """Password change should require a bearer token."""
    response = client.post(
        "/api/v1/users/me/password",
        json={
            "current_password": "CurrentPass123",
            "new_password": "NewPassword123",
        },
    )

    assert response.status_code == 401


def test_password_change_database_failure_returns_503(monkeypatch) -> None:
    """A database failure should return a safe 503 response."""
    user = _user("CurrentPass123")

    def mock_change_password(*args, **kwargs):
        raise ProfileUnavailableError("Password change failed")

    monkeypatch.setattr(auth_endpoint, "change_password", mock_change_password)

    app.dependency_overrides[auth_endpoint.get_current_user] = lambda: (
        CurrentUserResponse.model_validate(user)
    )
    app.dependency_overrides[get_db] = _override_db(object())
    try:
        response = client.post(
            "/api/v1/users/me/password",
            json={
                "current_password": "CurrentPass123",
                "new_password": "NewPassword123",
            },
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 503
    assert "password" not in response.text.lower() or response.json()["detail"] == "Password change unavailable"


def test_change_password_service_success() -> None:
    """The service should verify the old password and store a new Argon2 hash."""
    user = _user("CurrentPass123")
    db = _mock_session(user)

    result = change_password(
        db,
        str(user.id),
        "CurrentPass123",
        "NewPassword123",
    )

    assert result is user
    assert verify_password("NewPassword123", user.hashed_password)
    assert not verify_password("CurrentPass123", user.hashed_password)
    db.commit.assert_called_once_with()


def test_change_password_service_rejects_incorrect_password() -> None:
    """The service should reject an incorrect current password."""
    user = _user("CurrentPass123")
    db = _mock_session(user)

    with pytest.raises(IncorrectCurrentPasswordError):
        change_password(db, str(user.id), "WrongPassword123", "NewPassword123")


def test_change_password_service_rejects_password_reuse() -> None:
    """The service should defend against direct password reuse calls."""
    user = _user("CurrentPass123")
    db = _mock_session(user)

    with pytest.raises(PasswordReuseError):
        change_password(db, str(user.id), "CurrentPass123", "CurrentPass123")


def test_change_password_service_database_failure_rolls_back() -> None:
    """A database commit failure should roll back and return a safe error."""
    user = _user("CurrentPass123")
    db = _mock_session(user)
    db.commit.side_effect = SQLAlchemyError("database failure")

    with pytest.raises(ProfileUnavailableError, match="Password change failed"):
        change_password(db, str(user.id), "CurrentPass123", "NewPassword123")

    db.rollback.assert_called_once_with()
