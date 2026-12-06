"""FastAPI application entry point for MarketFlow."""

from fastapi import FastAPI

from app.api.v1.router import api_router
from app.config.settings import settings

app = FastAPI(title=settings.app_name)


@app.get("/", tags=["root"])
def read_root() -> dict[str, str]:
    """Return a welcome message for the API root."""
    return {"message": "Welcome to MarketFlow API"}


app.include_router(api_router)
