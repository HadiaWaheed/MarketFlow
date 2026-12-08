"""Unit tests for MarketFlow password and JWT security utilities."""

from datetime import datetime, timedelta, timezone

import jwt
import pytest

from app.config.settings import settings
from app.core.security import (
    InvalidAccessTokenError,
    SecurityConfigurationError,
    create_access_token,
    hash_password,
    verify_access_token,
    verify_password,
)


def test_password_hashing_and_correct_verification() -> None:
    """Argon2 should create a distinct hash that verifies correctly."""
    password = "A-secure-test-password"

    hashed_password = hash_password(password)

    assert hashed_password != password
    assert verify_password(password, hashed_password)


def test_password_hashing_rejects_incorrect_password() -> None:
    """The wrong password should not verify against an Argon2 hash."""
    hashed_password = hash_password("correct-password")

    assert not verify_password("incorrect-password", hashed_password)


def test_jwt_creation_and_verification(monkeypatch: pytest.MonkeyPatch) -> None:
    """A valid HS256 token should contain and preserve required claims."""
    monkeypatch.setattr(settings, "jwt_secret_key", "a-32-character-or-longer-test-secret")

    token = create_access_token("user-123")
    payload = verify_access_token(token)

    assert payload["sub"] == "user-123"
    assert "iat" in payload
    assert "exp" in payload


def test_expired_jwt_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    """An expired signed token should produce a safe invalid-token exception."""
    secret = "a-32-character-or-longer-test-secret"
    monkeypatch.setattr(settings, "jwt_secret_key", secret)
    now = datetime.now(timezone.utc)

    expired_token = jwt.encode(
        {"sub": "user-123", "iat": now - timedelta(minutes=5), "exp": now - timedelta(minutes=1)},
        secret,
        algorithm="HS256",
    )

    with pytest.raises(InvalidAccessTokenError, match="expired"):
        verify_access_token(expired_token)


def test_malformed_and_invalid_jwt_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    """Malformed and incorrectly signed tokens should be rejected safely."""
    monkeypatch.setattr(settings, "jwt_secret_key", "a-32-character-or-longer-test-secret")

    with pytest.raises(InvalidAccessTokenError, match="invalid"):
        verify_access_token("not-a-valid-jwt")

    invalid_token = jwt.encode(
        {"sub": "user-123", "iat": datetime.now(timezone.utc), "exp": datetime.now(timezone.utc) + timedelta(minutes=5)},
        "a-different-long-enough-test-secret-value",
        algorithm="HS256",
    )

    with pytest.raises(InvalidAccessTokenError, match="invalid"):
        verify_access_token(invalid_token)


def test_missing_required_claim_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    """Tokens missing required claims should be rejected."""
    secret = "a-32-character-or-longer-test-secret"
    monkeypatch.setattr(settings, "jwt_secret_key", secret)

    missing_claim_token = jwt.encode(
        {"sub": "user-123", "iat": datetime.now(timezone.utc)},
        secret,
        algorithm="HS256",
    )

    with pytest.raises(InvalidAccessTokenError, match="required claims"):
        verify_access_token(missing_claim_token)


def test_missing_jwt_secret_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    """Token creation and verification require a configured JWT secret."""
    monkeypatch.setattr(settings, "jwt_secret_key", None)

    with pytest.raises(SecurityConfigurationError, match="not configured"):
        create_access_token("user-123")

    with pytest.raises(SecurityConfigurationError, match="not configured"):
        verify_access_token("header.payload.signature")


def test_weak_and_placeholder_jwt_secrets_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    """Obvious weak and placeholder secrets should be rejected."""
    monkeypatch.setattr(settings, "jwt_secret_key", "change-me" + "x" * 32)

    with pytest.raises(SecurityConfigurationError, match="insecure"):
        create_access_token("user-123")

    monkeypatch.setattr(settings, "jwt_secret_key", "YOUR-JWT-SECRET-REPLACE-ME-0123456789")

    with pytest.raises(SecurityConfigurationError, match="placeholder"):
        create_access_token("user-123")


@pytest.mark.parametrize("expiration", [timedelta(0), timedelta(minutes=-1)])
def test_invalid_custom_expiration_rejected(
    monkeypatch: pytest.MonkeyPatch,
    expiration: timedelta,
) -> None:
    """Custom zero and negative expiration durations should be rejected."""
    monkeypatch.setattr(settings, "jwt_secret_key", "a-32-character-or-longer-test-secret")

    with pytest.raises(SecurityConfigurationError, match="greater than zero"):
        create_access_token("user-123", expires_delta=expiration)


def test_invalid_configured_expiration_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    """A non-positive configured expiration should be rejected."""
    monkeypatch.setattr(settings, "jwt_secret_key", "a-32-character-or-longer-test-secret")
    monkeypatch.setattr(settings, "jwt_access_token_expire_minutes", 0)

    with pytest.raises(SecurityConfigurationError, match="greater than zero"):
        create_access_token("user-123")
