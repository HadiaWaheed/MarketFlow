"""Unit tests for the database health endpoint and configuration."""

from unittest.mock import MagicMock

from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from app.config.settings import settings
from app.db import session as session_module
from app.db.session import DatabaseConfigurationError, get_db
from app.main import app

client = TestClient(app)


def test_database_health_returns_healthy_for_select_one() -> None:
    """A successful SELECT 1 result should report database health."""
    db = MagicMock()
    db.execute.return_value.scalar_one.return_value = 1

    def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db
    try:
        response = client.get("/api/v1/health/database")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "service": "MarketFlow database",
    }


def test_database_health_hides_connection_details_on_failure() -> None:
    """Database errors should return a generic, credential-safe response."""
    db = MagicMock()
    db.execute.side_effect = OperationalError("SELECT 1", {}, Exception("secret"))

    def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db
    try:
        response = client.get("/api/v1/health/database")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 503
    assert response.json() == {
        "status": "error",
        "detail": "Database connection failed.",
    }


def test_database_health_returns_503_when_database_is_not_configured() -> None:
    """Missing database configuration should return a safe unavailable response."""

    def override_get_db():
        yield None

    app.dependency_overrides[get_db] = override_get_db
    try:
        response = client.get("/api/v1/health/database")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 503
    assert response.json() == {
        "status": "error",
        "detail": "Database is not configured.",
    }


def test_missing_database_url_is_rejected_safely() -> None:
    """Missing DATABASE_URL should raise a clear configuration error."""
    original_url = settings.database_url
    settings.database_url = None
    try:
        try:
            session_module._database_url()
        except DatabaseConfigurationError as exc:
            assert "DATABASE_URL" in str(exc)
        else:
            raise AssertionError("Missing DATABASE_URL was accepted")
    finally:
        settings.database_url = original_url


def test_invalid_database_url_is_rejected_safely() -> None:
    """Non-PostgreSQL URLs should be rejected without exposing credentials."""
    original_url = settings.database_url
    settings.database_url = "mysql://user:secret@example.invalid/database"
    try:
        try:
            session_module._database_url()
        except DatabaseConfigurationError:
            pass
        else:
            raise AssertionError("Invalid DATABASE_URL was accepted")
    finally:
        settings.database_url = original_url


def test_sanitize_database_error_redacts_sensitive_values() -> None:
    """Diagnostic sanitization should remove URLs and secret values."""
    error = OperationalError(
        "connection failed password=secret postgresql://user:password@example.com/postgres",
        {},
        Exception("token=abc"),
    )

    sanitized = session_module.sanitize_database_error(error)

    assert "postgresql://" not in sanitized.lower()
    assert "password=secret" not in sanitized.lower()
    assert "token=abc" not in sanitized.lower()
    assert "example.com" not in sanitized.lower()
    assert "<redacted>" in sanitized.lower()


def test_placeholder_database_password_is_rejected_safely() -> None:
    """The example password placeholder should not be treated as a usable URL."""
    original_url = settings.database_url
    settings.database_url = (
        "postgresql://postgres:YOUR-DATABASE-PASSWORD@example.supabase.com/postgres"
    )
    try:
        try:
            session_module._database_url()
        except DatabaseConfigurationError:
            pass
        else:
            raise AssertionError("Placeholder DATABASE_URL was accepted")
    finally:
        settings.database_url = original_url


def test_get_db_closes_session_after_use() -> None:
    """The database dependency should close yielded sessions."""
    db = MagicMock()
    session_factory = MagicMock(return_value=db)
    original_session_local = session_module.SessionLocal
    session_module.SessionLocal = session_factory

    try:
        generator = session_module.get_db()
        assert next(generator) is db
        try:
            next(generator)
        except StopIteration:
            pass
    finally:
        session_module.SessionLocal = original_session_local

    db.close.assert_called_once_with()
