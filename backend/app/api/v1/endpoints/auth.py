"""Authentication API endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.security import (
    InvalidAccessTokenError,
    SecurityConfigurationError,
    verify_access_token,
)
from app.db.session import get_db
from app.schemas.auth import (
    ChangePasswordRequest,
    CurrentUserResponse,
    TokenResponse,
    UserLoginRequest,
    UserProfileResponse,
    UserProfileUpdate,
    UserRegistrationRequest,
    UserRegistrationResponse,
)
from app.services.auth_service import (
    AuthenticationUnavailableError,
    DuplicateEmailError,
    IncorrectCurrentPasswordError,
    InvalidCredentialsError,
    PasswordReuseError,
    ProfileUnavailableError,
    UserRegistrationError,
    authenticate_user,
    change_password,
    create_login_token,
    get_profile,
    get_user_by_id,
    register_user,
    update_profile,
)

router = APIRouter(prefix="/auth", tags=["authentication"])
users_router = APIRouter(prefix="/users", tags=["users"])
bearer_scheme = HTTPBearer(auto_error=False)


@router.post(
    "/register",
    response_model=UserRegistrationResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(
    payload: UserRegistrationRequest,
    db: Session = Depends(get_db),
) -> UserRegistrationResponse:
    """Register a new MarketFlow user account."""
    if db is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database is unavailable",
        )

    try:
        user = register_user(
            db=db,
            full_name=payload.full_name,
            email=payload.email,
            password=payload.password,
        )
    except DuplicateEmailError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists",
        ) from exc
    except UserRegistrationError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="User registration failed",
        ) from exc

    return UserRegistrationResponse.model_validate(user)


@router.post("/login", response_model=TokenResponse)
def login(
    payload: UserLoginRequest,
    db: Session = Depends(get_db),
) -> TokenResponse:
    """Authenticate a user and return a bearer access token."""
    if db is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication unavailable",
        )

    try:
        user = authenticate_user(db, payload.email, payload.password)
        access_token = create_login_token(user)
    except InvalidCredentialsError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        ) from exc
    except AuthenticationUnavailableError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication unavailable",
        ) from exc
    except SecurityConfigurationError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication unavailable",
        ) from exc

    return TokenResponse(access_token=access_token, token_type="bearer")


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> CurrentUserResponse:
    """Resolve and validate the bearer-token current user."""
    if credentials is None or not credentials.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
        )
    if db is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication unavailable",
        )

    try:
        payload = verify_access_token(credentials.credentials)
        user = get_user_by_id(db, payload["sub"])
    except (InvalidAccessTokenError, InvalidCredentialsError) as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication failed",
        ) from exc
    except (SecurityConfigurationError, AuthenticationUnavailableError) as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication unavailable",
        ) from exc

    return CurrentUserResponse.model_validate(user)


@router.get("/me", response_model=CurrentUserResponse)
def read_current_user(
    current_user: CurrentUserResponse = Depends(get_current_user),
) -> CurrentUserResponse:
    """Return the authenticated user's safe public information."""
    return current_user


@users_router.get("/me", response_model=UserProfileResponse)
def read_user_profile(
    current_user: CurrentUserResponse = Depends(get_current_user),
    db: Session | None = Depends(get_db),
) -> UserProfileResponse:
    """Return the authenticated user's profile."""
    if db is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Profile unavailable",
        )

    try:
        user = get_profile(db, str(current_user.id))
    except InvalidCredentialsError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication failed",
        ) from exc
    except (ProfileUnavailableError, AuthenticationUnavailableError) as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Profile unavailable",
        ) from exc

    return UserProfileResponse.model_validate(user)


@users_router.patch("/me", response_model=UserProfileResponse)
def update_user_profile(
    payload: UserProfileUpdate,
    current_user: CurrentUserResponse = Depends(get_current_user),
    db: Session | None = Depends(get_db),
) -> UserProfileResponse:
    """Update the authenticated user's full name."""
    if db is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Profile unavailable",
        )

    try:
        user = update_profile(db, str(current_user.id), payload.full_name)
    except InvalidCredentialsError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication failed",
        ) from exc
    except (ProfileUnavailableError, AuthenticationUnavailableError) as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Profile unavailable",
        ) from exc

    return UserProfileResponse.model_validate(user)


@users_router.post("/me/password")
def change_user_password(
    payload: ChangePasswordRequest,
    current_user: CurrentUserResponse = Depends(get_current_user),
    db: Session | None = Depends(get_db),
) -> dict[str, str]:
    """Change the authenticated user's password safely."""
    if db is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Password change unavailable",
        )

    try:
        change_password(
            db=db,
            user_id=str(current_user.id),
            current_password=payload.current_password,
            new_password=payload.new_password,
        )
    except IncorrectCurrentPasswordError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect",
        ) from exc
    except PasswordReuseError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="New password must be different from the current password",
        ) from exc
    except InvalidCredentialsError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication failed",
        ) from exc
    except ProfileUnavailableError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Password change unavailable",
        ) from exc

    return {"message": "Password changed successfully"}
