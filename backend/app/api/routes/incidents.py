from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.deps import get_current_user, verify_project_access
from app.core.security import AuthenticatedUser
from app.db.supabase_client import get_supabase_client
from app.schemas.incident import IncidentResponse, IncidentUpdate

router = APIRouter(prefix="/api/incidents", tags=["Incidents"])


@router.get("", response_model=List[IncidentResponse])
def list_incidents(
    project_id: str = Query(...),
    status_filter: Optional[str] = Query(default=None, alias="status"),
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    verify_project_access(project_id, current_user.id)
    db = get_supabase_client(use_service_role=True)
    query = db.table("incidents").select("*").eq("project_id", project_id)
    if status_filter:
        query = query.eq("status", status_filter)
    res = query.order("created_at", desc=True).execute()
    return res.data or []


@router.get("/{incident_id}", response_model=IncidentResponse)
def get_incident(
    incident_id: str,
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    db = get_supabase_client(use_service_role=True)
    inc_res = db.table("incidents").select("*").eq("id", incident_id).limit(1).execute()
    if not inc_res.data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Incident not found.")

    incident = inc_res.data[0]
    verify_project_access(incident["project_id"], current_user.id)

    ev_res = db.table("incident_evidence").select("*").eq("incident_id", incident_id).execute()
    return IncidentResponse(**incident, evidence=ev_res.data or [])


@router.patch("/{incident_id}", response_model=IncidentResponse)
def update_incident(
    incident_id: str,
    payload: IncidentUpdate,
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    db = get_supabase_client(use_service_role=True)
    inc_res = db.table("incidents").select("*").eq("id", incident_id).limit(1).execute()
    if not inc_res.data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Incident not found.")

    verify_project_access(inc_res.data[0]["project_id"], current_user.id)

    updates = payload.model_dump(exclude_none=True)
    if not updates:
        return inc_res.data[0]

    updated = db.table("incidents").update(updates).eq("id", incident_id).execute()
    return updated.data[0]
