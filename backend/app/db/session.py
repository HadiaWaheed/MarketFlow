"""SQLAlchemy engine and database session configuration."""

import logging
import re
from collections.abc import Generator

from sqlalchemy import Engine, create_engine
from sqlalchemy.engine.url import make_url
from sqlalchemy.orm import Session, sessionmaker

from app.config.settings import settings

logger = logging.getLogger("marketflow.database")


class DatabaseConfigurationError(RuntimeError):
    """Raised when a valid database configuration is not available."""


def sanitize_database_error(error: Exception) -> str:
    """Return a bounded error message with database credentials removed."""
    message = str(error)

    message = re.sub(
        r"(?i)\b(?:postgres(?:ql)?(?:\+psycopg)?|postgres)://[^\s]+",
        "<redacted-database-url>",
        message,
    )
    message = re.sub(
        r"(?i)(password|passwd|pwd|token|secret)\s*[=:]\s*[^\s,;]+",
        r"\1=<redacted>",
        message,
    )

    sanitized = " ".join(message.split())
    return sanitized[:500] or "No diagnostic message"


def _database_url() -> str:
    """Return a validated psycopg-compatible PostgreSQL database URL."""
    configured_url = settings.database_url
    if configured_url is None or not configured_url.strip():
        raise DatabaseConfigurationError(
            "DATABASE_URL is not configured. Set it in the root .env file."
        )

    configured_url = configured_url.strip()
    placeholder_markers = (
        "[YOUR-DATABASE-PASSWORD]",
        "YOUR-DATABASE-PASSWORD",
        "YOUR_PASSWORD",
        "[PASSWORD]",
    )
    upper_url = configured_url.upper()
    if any(marker in upper_url for marker in placeholder_markers):
        raise DatabaseConfigurationError(
            "DATABASE_URL contains a password placeholder. Configure the real password securely."
        )

    if configured_url.startswith("postgresql://"):
        configured_url = configured_url.replace(
            "postgresql://", "postgresql+psycopg://", 1
        )
    elif configured_url.startswith("postgres://"):
        configured_url = configured_url.replace(
            "postgres://", "postgresql+psycopg://", 1
        )

    try:
        url = make_url(configured_url)
    except Exception as exc:
        raise DatabaseConfigurationError(
            "DATABASE_URL is invalid. Set a valid PostgreSQL URL in the root .env file."
        ) from exc

    if url.drivername not in {"postgresql", "postgresql+psycopg"}:
        raise DatabaseConfigurationError(
            "DATABASE_URL must use a PostgreSQL URL supported by psycopg 3."
        )

    if url.drivername == "postgresql":
        return configured_url.replace("postgresql://", "postgresql+psycopg://", 1)

    return configured_url


def create_database_engine() -> Engine:
    """Create the application SQLAlchemy engine with psycopg 3."""
    return create_engine(_database_url(), pool_pre_ping=True)


engine: Engine | None = None
SessionLocal: sessionmaker[Session] | None = None

try:
    engine = create_database_engine()
    SessionLocal = sessionmaker(
        bind=engine,
        autocommit=False,
        autoflush=False,
        expire_on_commit=False,
    )
except Exception as exc:
    # Keep startup available. Never log the configured URL or credentials.
    logger.error(
        "Database engine initialization failed: exception=%s message=%s",
        type(exc).__name__,
        sanitize_database_error(exc),
    )
    engine = None
    SessionLocal = None


def get_db() -> Generator[Session | None, None, None]:
    """Provide a SQLAlchemy session and always close it after use."""
    if SessionLocal is None:
        yield None
        return

    try:
        db = SessionLocal()
    except Exception as exc:
        logger.error(
            "Database session creation failed: exception=%s message=%s",
            type(exc).__name__,
            sanitize_database_error(exc),
        )
        yield None
        return

    try:
        yield db
    finally:
        db.close()
