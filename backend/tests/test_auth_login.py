"""Unit tests for login and current-user authentication."""

import uuid
from collections.abc import Generator
from datetime import datetime, timezone

from fastapi.testclient import TestClient

from app.api.v1.endpoints import auth as auth_endpoint
from app.core.security import InvalidAccessTokenError
from app.db.session import get_db
from app.main import app
from app.models.user import User
from app.services.auth_service import (
    AuthenticationUnavailableError,
    InvalidCredentialsError,
)

client = TestClient(app)


def _user(*, is_active: bool = True) -> User:
    """Build an in-memory user for endpoint tests."""
    return User(
        id=uuid.uuid4(),
        full_name="Test User",
        email="test@example.com",
        hashed_password="hashed-value",
        is_active=is_active,
        is_verified=False,
        created_at=datetime.now(timezone.utc),
    )


def _override_db(value: object | None = None):
    """Create a dependency override that yields a mock database session."""

    def override_get_db() -> Generator[object, None, None]:
        yield value if value is not None else object()

    return override_get_db


def test_successful_login(monkeypatch) -> None:
    """Valid credentials should return a bearer access token."""
    user = _user()

    monkeypatch.setattr(
        auth_endpoint,
        "authenticate_user",
        lambda db, email, password: user,
    )
    monkeypatch.setattr(
        auth_endpoint,
        "create_login_token",
        lambda authenticated_user: "safe-test-token",
    )

    app.dependency_overrides[get_db] = _override_db(object())
    try:
        response = client.post(
            "/api/v1/auth/login",
            json={
                "email": " Test@Example.COM ",
                "password": "SecurePass123",
            },
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    assert response.json() == {
        "access_token": "safe-test-token",
        "token_type": "bearer",
    }


def test_login_incorrect_password(monkeypatch) -> None:
    """A wrong password should return generic unauthorized credentials."""

    def reject(*args) -> None:
        raise InvalidCredentialsError("Invalid email or password")

    monkeypatch.setattr(auth_endpoint, "authenticate_user", reject)

    app.dependency_overrides[get_db] = _override_db(object())
    try:
        response = client.post(
            "/api/v1/auth/login",
            json={
                "email": "test@example.com",
                "password": "WrongPassword1",
            },
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"


def test_login_unknown_email(monkeypatch) -> None:
    """An unknown email should use the same generic unauthorized response."""

    def reject(*args) -> None:
        raise InvalidCredentialsError("Invalid email or password")

    monkeypatch.setattr(auth_endpoint, "authenticate_user", reject)

    app.dependency_overrides[get_db] = _override_db(object())
    try:
        response = client.post(
            "/api/v1/auth/login",
            json={
                "email": "unknown@example.com",
                "password": "SecurePass123",
            },
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 401


def test_login_inactive_user(monkeypatch) -> None:
    """Inactive users should not receive access tokens."""

    def reject(*args) -> None:
        raise InvalidCredentialsError("Invalid email or password")

    monkeypatch.setattr(auth_endpoint, "authenticate_user", reject)

    app.dependency_overrides[get_db] = _override_db(object())
    try:
        response = client.post(
            "/api/v1/auth/login",
            json={
                "email": "inactive@example.com",
                "password": "SecurePass123",
            },
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 401


def test_successful_current_user(monkeypatch) -> None:
    """A valid bearer token should return safe current-user information."""
    user = _user()

    monkeypatch.setattr(
        auth_endpoint,
        "verify_access_token",
        lambda token: {"sub": str(user.id)},
    )
    monkeypatch.setattr(
        auth_endpoint,
        "get_user_by_id",
        lambda db, user_id: user,
    )

    app.dependency_overrides[get_db] = _override_db(object())
    try:
        response = client.get(
            "/api/v1/auth/me",
            headers={"Authorization": "Bearer safe-test-token"},
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    body = response.json()
    assert body["email"] == "test@example.com"
    assert "password" not in body
    assert "hashed_password" not in body


def test_current_user_missing_token() -> None:
    """A request without bearer credentials should return 401."""

    response = client.get("/api/v1/auth/me")

    assert response.status_code == 401


def test_current_user_invalid_token(monkeypatch) -> None:
    """An invalid bearer token should return 401."""

    def reject(token: str) -> None:
        raise InvalidAccessTokenError("Access token is invalid")

    monkeypatch.setattr(auth_endpoint, "verify_access_token", reject)

    app.dependency_overrides[get_db] = _override_db(object())
    try:
        response = client.get(
            "/api/v1/auth/me",
            headers={"Authorization": "Bearer invalid-token"},
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 401


def test_current_user_expired_token(monkeypatch) -> None:
    """An expired bearer token should return 401."""

    def reject(token: str) -> None:
        raise InvalidAccessTokenError("Access token has expired")

    monkeypatch.setattr(auth_endpoint, "verify_access_token", reject)

    app.dependency_overrides[get_db] = _override_db(object())
    try:
        response = client.get(
            "/api/v1/auth/me",
            headers={"Authorization": "Bearer expired-token"},
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 401


def test_current_user_database_unavailable() -> None:
    """An unavailable database session should return 503 for a bearer request."""

    def override_get_db():
        yield None

    app.dependency_overrides[get_db] = override_get_db
    try:
        response = client.get(
            "/api/v1/auth/me",
            headers={"Authorization": "Bearer safe-test-token"},
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 503
    assert response.json()["detail"] == "Authentication unavailable"


def test_deleted_user(monkeypatch) -> None:
    """A token for a missing or deleted user should return 401."""

    def reject(db: object, user_id: str) -> None:
        raise InvalidCredentialsError("User is unavailable")

    monkeypatch.setattr(
        auth_endpoint,
        "verify_access_token",
        lambda token: {"sub": str(uuid.uuid4())},
    )
    monkeypatch.setattr(auth_endpoint, "get_user_by_id", reject)

    app.dependency_overrides[get_db] = _override_db(object())
    try:
        response = client.get(
            "/api/v1/auth/me",
            headers={"Authorization": "Bearer deleted-user-token"},
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 401


def test_database_failure(monkeypatch) -> None:
    """Database failures should not expose details and return 503."""

    def unavailable(*args) -> None:
        raise AuthenticationUnavailableError("Authentication unavailable")

    monkeypatch.setattr(auth_endpoint, "authenticate_user", unavailable)

    app.dependency_overrides[get_db] = _override_db(object())
    try:
        response = client.post(
            "/api/v1/auth/login",
            json={
                "email": "test@example.com",
                "password": "SecurePass123",
            },
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 503
