"""Pydantic schemas for authentication endpoints."""

import re
import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


_EMAIL_PATTERN = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
_PASSWORD_PATTERN = re.compile(r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d).+$")


class UserRegistrationRequest(BaseModel):
    """Validated request payload for creating a user account."""

    full_name: str = Field(min_length=2, max_length=150)
    email: str = Field(min_length=3, max_length=320)
    password: str = Field(min_length=8, max_length=128)

    @field_validator("full_name")
    @classmethod
    def validate_full_name(cls, value: str) -> str:
        """Trim the name and require at least one letter."""
        normalized = value.strip()
        if not normalized:
            raise ValueError("Full name must not be blank")
        if not any(character.isalpha() for character in normalized):
            raise ValueError("Full name must contain at least one letter")
        return normalized

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        """Trim and lowercase an email address."""
        normalized = value.strip().lower()
        if not _EMAIL_PATTERN.fullmatch(normalized):
            raise ValueError("Invalid email address")
        return normalized

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        """Require a moderate-strength password."""
        if not _PASSWORD_PATTERN.fullmatch(value):
            raise ValueError(
                "Password must contain uppercase, lowercase, and numeric characters"
            )
        return value


class UserRegistrationResponse(BaseModel):
    """Safe public representation of a newly registered user."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    full_name: str
    email: str
    is_active: bool
    is_verified: bool
    created_at: datetime


class UserLoginRequest(BaseModel):
    """Request payload for authenticating a user."""

    email: str = Field(min_length=3, max_length=320)
    password: str = Field(min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        """Trim and lowercase the login email address."""
        normalized = value.strip().lower()
        if not _EMAIL_PATTERN.fullmatch(normalized):
            raise ValueError("Invalid email address")
        return normalized


class TokenResponse(BaseModel):
    """Bearer access-token response."""

    access_token: str
    token_type: str = "bearer"


class CurrentUserResponse(BaseModel):
    """Safe public representation of the authenticated user."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    full_name: str
    email: str
    is_active: bool
    is_verified: bool
    created_at: datetime


class UserProfileResponse(BaseModel):
    """Safe public response for user profile management."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    full_name: str
    email: str
    is_active: bool
    is_verified: bool
    created_at: datetime


class UserProfileUpdate(BaseModel):
    """Request payload for updating the authenticated user's profile."""

    model_config = ConfigDict(extra="forbid")

    full_name: str = Field(min_length=1, max_length=150)

    @field_validator("full_name")
    @classmethod
    def validate_full_name(cls, value: str) -> str:
        """Trim and require a non-empty profile name."""
        normalized = value.strip()
        if not normalized:
            raise ValueError("Full name must not be blank")
        return normalized


class ChangePasswordRequest(BaseModel):
    """Request payload for changing the authenticated user's password."""

    model_config = ConfigDict(extra="forbid")

    current_password: str = Field(min_length=1, max_length=128)
    new_password: str = Field(min_length=8, max_length=128)

    @field_validator("new_password")
    @classmethod
    def validate_new_password(cls, value: str) -> str:
        """Apply the existing registration password-strength policy."""
        if not _PASSWORD_PATTERN.fullmatch(value):
            raise ValueError(
                "Password must contain uppercase, lowercase, and numeric characters"
            )
        return value

    @model_validator(mode="after")
    def reject_password_reuse(self) -> "ChangePasswordRequest":
        """Reject a new password identical to the current password."""
        if self.new_password == self.current_password:
            raise ValueError("New password must be different from the current password")
        return self
