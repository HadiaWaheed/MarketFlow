"""Authentication business services."""

import logging
import uuid

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User

logger = logging.getLogger("marketflow.auth")


class DuplicateEmailError(ValueError):
    """Raised when an account already exists for an email address."""


class UserRegistrationError(RuntimeError):
    """Raised when user registration fails due to a database error."""


class InvalidCredentialsError(ValueError):
    """Raised for unknown emails, wrong passwords, or inactive accounts."""


class AuthenticationUnavailableError(RuntimeError):
    """Raised when authentication cannot access the database safely."""


class ProfileUnavailableError(RuntimeError):
    """Raised when profile data cannot be retrieved or updated safely."""


class IncorrectCurrentPasswordError(ValueError):
    """Raised when the supplied current password does not match."""


class PasswordReuseError(ValueError):
    """Raised when the new password is identical to the current password."""


def register_user(db: Session, full_name: str, email: str, password: str) -> User:
    """Create a user account with a normalized email and Argon2 password hash."""
    normalized_email = email.strip().lower()

    try:
        existing_user = db.execute(
            select(User).where(User.email == normalized_email)
        ).scalar_one_or_none()
        if existing_user is not None:
            raise DuplicateEmailError("An account with this email already exists")

        user = User(
            full_name=full_name.strip(),
            email=normalized_email,
            hashed_password=hash_password(password),
            is_active=True,
            is_verified=False,
        )

        db.add(user)
        db.commit()
        db.refresh(user)
        return user
    except DuplicateEmailError:
        raise
    except IntegrityError as exc:
        db.rollback()
        logger.warning("User registration rejected due to a database integrity conflict")
        raise DuplicateEmailError("An account with this email already exists") from exc
    except SQLAlchemyError as exc:
        db.rollback()
        logger.error("User registration failed: exception=%s", type(exc).__name__)
        raise UserRegistrationError("User registration failed") from exc


def authenticate_user(db: Session, email: str, password: str) -> User:
    """Authenticate an active user by normalized email and Argon2 password."""
    normalized_email = email.strip().lower()

    try:
        user = db.execute(
            select(User).where(User.email == normalized_email)
        ).scalar_one_or_none()
    except SQLAlchemyError as exc:
        logger.error("Login database lookup failed: exception=%s", type(exc).__name__)
        raise AuthenticationUnavailableError("Authentication unavailable") from exc

    if user is None:
        raise InvalidCredentialsError("Invalid email or password")
    if not user.is_active:
        raise InvalidCredentialsError("Invalid email or password")
    if not verify_password(password, user.hashed_password):
        raise InvalidCredentialsError("Invalid email or password")

    return user


def create_login_token(user: User) -> str:
    """Create an access token for an authenticated user."""
    return create_access_token(str(user.id))


def get_user_by_id(db: Session, user_id: str) -> User:
    """Retrieve an active user by UUID subject or raise authentication errors."""
    try:
        parsed_user_id = uuid.UUID(user_id)
    except (TypeError, ValueError) as exc:
        raise InvalidCredentialsError("Invalid authentication subject") from exc

    try:
        user = db.execute(
            select(User).where(User.id == parsed_user_id)
        ).scalar_one_or_none()
    except SQLAlchemyError as exc:
        logger.error("Current-user database lookup failed: exception=%s", type(exc).__name__)
        raise AuthenticationUnavailableError("Authentication unavailable") from exc

    if user is None or not user.is_active:
        raise InvalidCredentialsError("User is unavailable")

    return user


def get_profile(db: Session, user_id: str) -> User:
    """Retrieve the authenticated user's active profile."""
    try:
        return get_user_by_id(db, user_id)
    except InvalidCredentialsError:
        raise
    except AuthenticationUnavailableError as exc:
        raise ProfileUnavailableError("Profile unavailable") from exc


def change_password(
    db: Session,
    user_id: str,
    current_password: str,
    new_password: str,
) -> User:
    """Verify the current password and replace only the user's password hash."""
    if new_password == current_password:
        raise PasswordReuseError(
            "New password must be different from the current password"
        )

    user = get_profile(db, user_id)

    if not verify_password(current_password, user.hashed_password):
        raise IncorrectCurrentPasswordError("Current password is incorrect")

    try:
        user.hashed_password = hash_password(new_password)
        db.add(user)
        db.commit()
        db.refresh(user)
        return user
    except SQLAlchemyError as exc:
        db.rollback()
        logger.error("Password change failed: exception=%s", type(exc).__name__)
        raise ProfileUnavailableError("Password change failed") from exc


def update_profile(db: Session, user_id: str, full_name: str) -> User:
    """Update only the authenticated user's full name."""
    user = get_profile(db, user_id)

    try:
        user.full_name = full_name.strip()
        db.add(user)
        db.commit()
        db.refresh(user)
        return user
    except SQLAlchemyError as exc:
        db.rollback()
        logger.error("Profile update failed: exception=%s", type(exc).__name__)
        raise ProfileUnavailableError("Profile update failed") from exc
