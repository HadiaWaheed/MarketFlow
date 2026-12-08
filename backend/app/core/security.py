"""Password hashing and JWT security utilities."""

from datetime import datetime, timedelta, timezone
from typing import Any

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError

from app.config.settings import settings

_PASSWORD_HASHER = PasswordHasher()
_JWT_ALGORITHM = "HS256"
_MINIMUM_JWT_SECRET_LENGTH = 32
_WEAK_JWT_SECRETS = {
    "change-me",
    "changeme",
    "secret",
    "secret-key",
    "jwt-secret",
    "jwt_secret",
    "your-secret-key",
    "your_jwt_secret",
    "example-secret",
}
_PLACEHOLDER_MARKERS = (
    "[JWT_SECRET",
    "[SECRET",
    "YOUR_SECRET",
    "YOUR-JWT",
    "REPLACE_ME",
)


class SecurityConfigurationError(RuntimeError):
    """Raised when JWT security settings are missing or unsafe."""


class InvalidAccessTokenError(ValueError):
    """Raised when an access token is invalid or cannot be verified."""


def hash_password(password: str) -> str:
    """Hash a non-empty plain-text password using Argon2."""
    if not password:
        raise ValueError("Password must not be empty")

    return _PASSWORD_HASHER.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Safely verify a plain-text password against an Argon2 hash."""
    if not plain_password or not hashed_password:
        return False

    try:
        return _PASSWORD_HASHER.verify(hashed_password, plain_password)
    except (VerifyMismatchError, VerificationError, InvalidHashError):
        return False


def _get_validated_jwt_secret() -> str:
    """Return a minimally secure JWT secret or raise a safe configuration error."""
    secret = settings.jwt_secret_key
    if secret is None or not secret.strip():
        raise SecurityConfigurationError(
            "JWT_SECRET_KEY is not configured. Set it in the root .env file."
        )

    secret = secret.strip()
    normalized_secret = secret.lower()

    if len(secret) < _MINIMUM_JWT_SECRET_LENGTH:
        raise SecurityConfigurationError(
            "JWT_SECRET_KEY is insecure; it must contain at least 32 characters."
        )

    if normalized_secret in _WEAK_JWT_SECRETS:
        raise SecurityConfigurationError("JWT_SECRET_KEY uses an insecure placeholder value.")

    upper_secret = secret.upper()
    if normalized_secret.startswith(("change-me", "changeme", "secret", "jwt-secret", "your-secret", "your_jwt")):
        raise SecurityConfigurationError("JWT_SECRET_KEY uses an insecure placeholder value.")

    if any(marker in upper_secret for marker in _PLACEHOLDER_MARKERS):
        raise SecurityConfigurationError("JWT_SECRET_KEY uses an insecure placeholder value.")

    if len(set(secret)) < 8:
        raise SecurityConfigurationError("JWT_SECRET_KEY is too predictable.")

    return secret


def _validate_expiration(expires_delta: timedelta) -> timedelta:
    """Reject zero or negative token durations."""
    if expires_delta <= timedelta(0):
        raise SecurityConfigurationError(
            "Access-token expiration must be greater than zero."
        )
    return expires_delta


def create_access_token(
    subject: str,
    expires_delta: timedelta | None = None,
) -> str:
    """Create an HS256 JWT containing subject, issued-at, and expiry claims."""
    if not subject:
        raise ValueError("Token subject must not be empty")

    secret = _get_validated_jwt_secret()
    now = datetime.now(timezone.utc)

    if expires_delta is None:
        expires_delta = timedelta(minutes=settings.jwt_access_token_expire_minutes)

    expires_delta = _validate_expiration(expires_delta)

    payload: dict[str, Any] = {
        "sub": subject,
        "iat": now,
        "exp": now + expires_delta,
    }

    return jwt.encode(payload, secret, algorithm=_JWT_ALGORITHM)


def verify_access_token(token: str) -> dict[str, Any]:
    """Verify an HS256 JWT and return its validated payload safely."""
    if not token:
        raise InvalidAccessTokenError("Access token is missing")

    secret = _get_validated_jwt_secret()

    try:
        payload = jwt.decode(
            token,
            secret,
            algorithms=[_JWT_ALGORITHM],
            options={"require": ["sub", "iat", "exp"]},
        )
    except jwt.ExpiredSignatureError as exc:
        raise InvalidAccessTokenError("Access token has expired") from exc
    except jwt.MissingRequiredClaimError as exc:
        raise InvalidAccessTokenError("Access token is missing required claims") from exc
    except jwt.InvalidTokenError as exc:
        raise InvalidAccessTokenError("Access token is invalid") from exc

    if not isinstance(payload.get("sub"), str) or not payload["sub"]:
        raise InvalidAccessTokenError("Access token subject is invalid")

    return payload
