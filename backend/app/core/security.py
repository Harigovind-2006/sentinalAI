from typing import Optional

from fastapi import HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel

from app.db.supabase_client import get_supabase_client

bearer_scheme = HTTPBearer(auto_error=False)


class AuthenticatedUser(BaseModel):
    """Represents the authenticated user extracted from a Supabase JWT."""

    id: str
    email: str


def verify_supabase_token(credentials: Optional[HTTPAuthorizationCredentials]) -> AuthenticatedUser:
    """Validate a Bearer JWT against Supabase Auth and return the user."""
    if credentials is None or not credentials.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authentication credentials",
        )

    token = credentials.credentials
    client = get_supabase_client()
    try:
        user_response = client.auth.get_user(token)
        user = getattr(user_response, "user", None)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired authentication token",
            )
        return AuthenticatedUser(id=str(user.id), email=user.email or "")
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Token verification failed: {exc}",
        ) from exc
