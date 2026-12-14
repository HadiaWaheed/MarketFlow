"""FastAPI application entry point for MarketFlow."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.config.settings import settings

app = FastAPI(title=settings.app_name)

allowed_origins = [
    origin.strip()
    for origin in settings.allowed_cors_origins.split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.get("/", tags=["root"])
def read_root() -> dict[str, str]:
    """Return a welcome message for the API root."""
    return {"message": "Welcome to MarketFlow API"}


app.include_router(api_router)
