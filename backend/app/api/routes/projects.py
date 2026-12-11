from typing import List

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import get_current_user
from app.core.security import AuthenticatedUser
from app.db.supabase_client import get_supabase_client
from app.schemas.project import ProjectCreate, ProjectResponse

router = APIRouter(prefix="/api/projects", tags=["Projects"])


@router.post("", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
def create_project(
    payload: ProjectCreate,
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    db = get_supabase_client(use_service_role=True)
    res = (
        db.table("projects")
        .insert(
            {
                "user_id": current_user.id,
                "name": payload.name,
                "description": payload.description,
            }
        )
        .execute()
    )
    if not res.data:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to create project.")
    return res.data[0]


@router.get("", response_model=List[ProjectResponse])
def list_projects(current_user: AuthenticatedUser = Depends(get_current_user)):
    db = get_supabase_client(use_service_role=True)
    res = (
        db.table("projects")
        .select("*")
        .eq("user_id", current_user.id)
        .order("created_at", desc=True)
        .execute()
    )
    return res.data or []
