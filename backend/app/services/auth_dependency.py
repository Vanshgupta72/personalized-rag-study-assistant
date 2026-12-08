# FastAPI dependencies used for authentication.
from fastapi import Depends, HTTPException, status

# HTTPBearer extracts the token from:
# Authorization: Bearer <token>
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

# SQLAlchemy session used to query PostgreSQL.
from sqlalchemy.orm import Session

# Database session dependency.
from backend.app.db.database import get_db

# User database model.
from backend.app.models.user import User

# JWT decoding function.
from backend.app.services.jwt_service import decode_access_token


# Return a consistent 401 response when credentials are missing or invalid.
security = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
    db: Session = Depends(get_db),
) -> User:
    """Resolve and validate the user represented by a bearer JWT."""

    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        payload = decode_access_token(credentials.credentials)
        subject = payload.get("sub")

        # Validate the subject before it is used in a database query.
        user_id = int(subject)
        if user_id <= 0:
            raise ValueError("Token subject must be a positive user ID.")

    except (TypeError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token.",
            headers={"WWW-Authenticate": "Bearer"},
        ) from None
    except Exception:
        # Keep signature, expiry, and decoder errors private.
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token.",
            headers={"WWW-Authenticate": "Bearer"},
        ) from None

    user = db.query(User).filter(User.id == user_id).first()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user
