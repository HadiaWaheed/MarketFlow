"""Service-level unit tests for MarketFlow authentication."""

import uuid
from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock

import jwt
import pytest

from app.config.settings import settings
from app.core.security import (
    InvalidAccessTokenError,
    hash_password,
    verify_access_token,
)
from app.models.user import User
from app.services.auth_service import (
    InvalidCredentialsError,
    authenticate_user,
    create_login_token,
    get_user_by_id,
)


def _user(*, is_active: bool = True, password: str = "SecurePass123") -> User:
    """Create an in-memory user with a real Argon2 password hash."""
    return User(
        id=uuid.uuid4(),
        full_name="Test User",
        email="test@example.com",
        hashed_password=hash_password(password),
        is_active=is_active,
        is_verified=False,
        created_at=datetime.now(timezone.utc),
    )


def _mock_session(user: User | None) -> MagicMock:
    """Create a mocked SQLAlchemy session for the supplied user."""
    db = MagicMock()
    db.execute.return_value.scalar_one_or_none.return_value = user
    return db


def test_authenticate_user_with_valid_argon2_password() -> None:
    """A matching password and normalized email should authenticate the user."""
    user = _user(password="SecurePass123")
    db = _mock_session(user)

    result = authenticate_user(db, " Test@Example.COM ", "SecurePass123")

    assert result is user


def test_authenticate_user_with_incorrect_password() -> None:
    """An incorrect password should raise a generic credentials error."""
    user = _user(password="SecurePass123")
    db = _mock_session(user)

    with pytest.raises(InvalidCredentialsError, match="Invalid email or password"):
        authenticate_user(db, "test@example.com", "WrongPassword123")


def test_authenticate_user_with_unknown_email() -> None:
    """An unknown email should raise a generic credentials error."""
    db = _mock_session(None)

    with pytest.raises(InvalidCredentialsError, match="Invalid email or password"):
        authenticate_user(db, "unknown@example.com", "SecurePass123")


def test_authenticate_user_with_inactive_user() -> None:
    """Inactive users should not authenticate."""
    user = _user(is_active=False, password="SecurePass123")
    db = _mock_session(user)

    with pytest.raises(InvalidCredentialsError, match="Invalid email or password"):
        authenticate_user(db, "test@example.com", "SecurePass123")


def test_get_user_by_id_with_valid_active_user() -> None:
    """A valid UUID should return an active user."""
    user = _user(is_active=True)
    db = _mock_session(user)

    result = get_user_by_id(db, str(user.id))

    assert result is user


def test_get_user_by_id_with_inactive_user() -> None:
    """Inactive users should not be resolved for current-user requests."""
    user = _user(is_active=False)
    db = _mock_session(user)

    with pytest.raises(InvalidCredentialsError, match="User is unavailable"):
        get_user_by_id(db, str(user.id))


def test_get_user_by_id_with_deleted_user() -> None:
    """A valid UUID with no database row should be unavailable."""
    db = _mock_session(None)

    with pytest.raises(InvalidCredentialsError, match="User is unavailable"):
        get_user_by_id(db, str(uuid.uuid4()))


def test_get_user_by_id_with_malformed_uuid() -> None:
    """Malformed UUID subjects should be rejected safely."""
    db = MagicMock()

    with pytest.raises(
        InvalidCredentialsError,
        match="Invalid authentication subject",
    ):
        get_user_by_id(db, "not-a-uuid")


def test_create_login_token_has_correct_user_uuid_subject(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A login token should carry the user's UUID as its subject."""
    monkeypatch.setattr(
        settings,
        "jwt_secret_key",
        "a-32-character-or-longer-test-secret",
    )
    user = _user()

    token = create_login_token(user)
    payload = verify_access_token(token)

    assert payload["sub"] == str(user.id)


def test_expired_and_invalid_signature_tokens_are_rejected(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Existing JWT utilities should reject expired and incorrectly signed tokens."""
    signing_secret = "a-32-character-or-longer-test-secret"
    monkeypatch.setattr(settings, "jwt_secret_key", signing_secret)

    now = datetime.now(timezone.utc)
    expired_payload = {
        "sub": str(uuid.uuid4()),
        "iat": now - timedelta(minutes=5),
        "exp": now - timedelta(minutes=1),
    }

    expired_token = jwt.encode(
        expired_payload,
        signing_secret,
        algorithm="HS256",
    )

    with pytest.raises(InvalidAccessTokenError, match="expired"):
        verify_access_token(expired_token)

    invalid_signature_token = jwt.encode(
        {
            "sub": str(uuid.uuid4()),
            "iat": now,
            "exp": now + timedelta(minutes=5),
        },
        "a-different-long-enough-test-secret-value",
        algorithm="HS256",
    )

    with pytest.raises(InvalidAccessTokenError, match="invalid"):
        verify_access_token(invalid_signature_token)
