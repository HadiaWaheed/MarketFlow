"""Authentication business services."""

import logging

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.user import User

logger = logging.getLogger("marketflow.auth")


class DuplicateEmailError(ValueError):
    """Raised when an account already exists for an email address."""


class UserRegistrationError(RuntimeError):
    """Raised when user registration fails due to a database error."""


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
