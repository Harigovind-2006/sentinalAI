from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials

from app.core.security import AuthenticatedUser, bearer_scheme, verify_supabase_token
from app.db.supabase_client import get_supabase_client


def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
) -> AuthenticatedUser:
    return verify_supabase_token(credentials)


def verify_project_access(project_id: str, user_id: str) -> dict:
    """Ensure the project exists and belongs to the authenticated user."""
    db = get_supabase_client(use_service_role=True)
    res = (
        db.table("projects")
        .select("*")
        .eq("id", project_id)
        .eq("user_id", user_id)
        .limit(1)
        .execute()
    )
    if not res.data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found or access denied.",
        )
    return res.data[0]
