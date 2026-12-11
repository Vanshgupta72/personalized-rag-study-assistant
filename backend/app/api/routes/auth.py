# Dependency used to identify the currently authenticated user.
from backend.app.services.auth_dependency import get_current_user

# FastAPI tools for creating routes, handling errors,
# and injecting dependencies.
from fastapi import APIRouter, Depends, HTTPException, status

# SQLAlchemy database session and race-safe uniqueness handling.
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

# Database session dependency.
from backend.app.db.database import get_db

# Request/response schemas.
from backend.app.schemas.user import (
    UserCreate,
    UserLogin,
    UserResponse
)

# User database operations.
from backend.app.services.user_service import (
    create_user,
    get_user_by_email
)

# Password verification function.
from backend.app.services.auth_service import verify_password

# JWT token generation.
from backend.app.services.jwt_service import create_access_token


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    """Register a user after validating input and hashing the password."""

    existing_user = get_user_by_email(db, user_data.email)

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered"
        )

    try:
        # The database unique constraint is the final authority under races.
        user = create_user(db, user_data)
    except IntegrityError:
        # Two simultaneous registrations can both pass the pre-check.
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered"
        ) from None

    return user


@router.post("/login")
def login(
    user_data: UserLogin,
    db: Session = Depends(get_db)
):
    """Authenticate an existing account and return a JWT access token."""

    user = get_user_by_email(db, user_data.email)

    # Keep the response identical for unknown email and incorrect password.
    if not user or not verify_password(
        user_data.password,
        user.password_hash
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    access_token = create_access_token(user.id)

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


@router.get("/me", response_model=UserResponse)
def get_me(
    current_user = Depends(get_current_user)
):
    """Return the profile of the currently authenticated user."""

    return current_user
