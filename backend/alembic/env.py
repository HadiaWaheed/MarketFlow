"""Alembic environment for MarketFlow database migrations."""

from logging.config import fileConfig
from pathlib import Path
import sys

from alembic import context
from sqlalchemy import engine_from_config, pool
from sqlalchemy.engine.url import make_url

BACKEND_DIRECTORY = Path(__file__).resolve().parents[1]
if str(BACKEND_DIRECTORY) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIRECTORY))

from app.config.settings import settings
from app.db.base import Base
import app.models  # noqa: F401

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)


def get_database_url() -> str:
    """Get a validated psycopg 3 PostgreSQL URL from application settings."""
    configured_url = settings.database_url
    if configured_url is None or not configured_url.strip():
        raise RuntimeError(
            "DATABASE_URL is not configured. Set it in the root .env file."
        )

    configured_url = configured_url.strip()
    placeholder_markers = (
        "[YOUR-DATABASE-PASSWORD]",
        "YOUR-DATABASE-PASSWORD",
        "YOUR_PASSWORD",
        "[PASSWORD]",
    )
    if any(marker in configured_url.upper() for marker in placeholder_markers):
        raise RuntimeError(
            "DATABASE_URL contains a password placeholder. "
            "Configure the real password securely."
        )

    if configured_url.startswith("postgres://"):
        configured_url = configured_url.replace(
            "postgres://", "postgresql+psycopg://", 1
        )
    elif configured_url.startswith("postgresql://"):
        configured_url = configured_url.replace(
            "postgresql://", "postgresql+psycopg://", 1
        )

    try:
        url = make_url(configured_url)
    except Exception as exc:
        raise RuntimeError("DATABASE_URL is invalid.") from exc

    if url.drivername not in {"postgresql", "postgresql+psycopg"}:
        raise RuntimeError(
            "DATABASE_URL must use PostgreSQL with the psycopg 3 driver."
        )

    if url.drivername == "postgresql":
        configured_url = configured_url.replace(
            "postgresql://", "postgresql+psycopg://", 1
        )

    return configured_url


def run_migrations_offline() -> None:
    """Run migrations without creating a database connection."""
    context.configure(
        url=get_database_url(),
        target_metadata=Base.metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations using a live SQLAlchemy connection."""
    configuration = config.get_section(config.config_ini_section) or {}
    configuration["sqlalchemy.url"] = get_database_url()

    connectable = engine_from_config(
        configuration,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=Base.metadata,
            compare_type=True,
        )

        with context.begin_transaction():
            context.run_migrations()

    connectable.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
