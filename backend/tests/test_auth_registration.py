"""Unit tests for the MarketFlow user registration API."""

import uuid
from datetime import datetime, timezone

from fastapi.testclient import TestClient

from app.api.v1.endpoints import auth as auth_endpoint
from app.db.session import get_db
from app.main import app
from app.models.user import User
from app.services.auth_service import DuplicateEmailError, UserRegistrationError

client = TestClient(app)


def _override_session() -> object:
    """Provide a mock database session for endpoint tests."""

    class MockSession:
        pass

    return MockSession()


def test_successful_registration(monkeypatch) -> None:
    """A valid registration should return a safe 201 response."""
    created_at = datetime.now(timezone.utc)
    user = User(
        id=uuid.uuid4(),
        full_name="Test User",
        email="test@example.com",
        hashed_password="never-return-this-hash",
        is_active=True,
        is_verified=False,
        created_at=created_at,
    )

    def mock_register_user(*, db, full_name, email, password):
        assert full_name == "Test User"
        assert email == "test@example.com"
        assert password != ""
        return user

    monkeypatch.setattr(auth_endpoint, "register_user", mock_register_user)

    def override_get_db():
        yield _override_session()

    app.dependency_overrides[get_db] = override_get_db
    try:
        response = client.post(
            "/api/v1/auth/register",
            json={
                "full_name": " Test User ",
                "email": " Test@Example.COM ",
                "password": "SecurePass123",
            },
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 201
    body = response.json()
    assert body["full_name"] == "Test User"
    assert body["email"] == "test@example.com"
    assert body["is_active"] is True
    assert body["is_verified"] is False
    assert "password" not in body
    assert "hashed_password" not in body


def test_duplicate_email_returns_conflict(monkeypatch) -> None:
    """Duplicate account registration should return HTTP 409."""

    def mock_register_user(*, db, full_name, email, password):
        raise DuplicateEmailError("Duplicate")

    monkeypatch.setattr(auth_endpoint, "register_user", mock_register_user)

    def override_get_db():
        yield _override_session()

    app.dependency_overrides[get_db] = override_get_db
    try:
        response = client.post(
            "/api/v1/auth/register",
            json={
                "full_name": "Test User",
                "email": "test@example.com",
                "password": "SecurePass123",
            },
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 409
    assert response.json()["detail"] == "An account with this email already exists"


def test_invalid_registration_input_returns_422() -> None:
    """Malformed name, email, or password input should be rejected."""
    def override_get_db():
        yield _override_session()

    app.dependency_overrides[get_db] = override_get_db
    try:
        response = client.post(
            "/api/v1/auth/register",
            json={
                "full_name": "1",
                "email": "not-an-email",
                "password": "weak",
            },
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 422


def test_database_failure_returns_safe_500(monkeypatch) -> None:
    """Database registration failures should return a generic HTTP 500."""

    def mock_register_user(*, db, full_name, email, password):
        raise UserRegistrationError("Sensitive database details")

    monkeypatch.setattr(auth_endpoint, "register_user", mock_register_user)

    def override_get_db():
        yield _override_session()

    app.dependency_overrides[get_db] = override_get_db
    try:
        response = client.post(
            "/api/v1/auth/register",
            json={
                "full_name": "Test User",
                "email": "test@example.com",
                "password": "SecurePass123",
            },
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 500
    assert response.json()["detail"] == "User registration failed"
