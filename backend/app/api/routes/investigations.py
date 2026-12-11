from datetime import datetime, timezone

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status

from app.api.deps import get_current_user, verify_project_access
from app.core.security import AuthenticatedUser
from app.db.supabase_client import get_supabase_client
from app.schemas.investigation import InvestigationResponse, InvestigationStartRequest
from app.services.agents.graph import investigation_graph

router = APIRouter(prefix="/api/investigations", tags=["Investigations"])


def _run_investigation_task(investigation_id: str, incident: dict) -> None:
    db = get_supabase_client(use_service_role=True)
    try:
        db.table("investigations").update({"status": "running"}).eq("id", investigation_id).execute()
        db.table("incidents").update({"status": "investigating"}).eq("id", incident["id"]).execute()

        events_res = (
            db.table("security_events")
            .select("*")
            .eq("project_id", incident["project_id"])
            .eq("is_suspicious", True)
            .limit(100)
            .execute()
        )

        initial_state = {
            "investigation_id": investigation_id,
            "incident_id": incident["id"],
            "project_id": incident["project_id"],
            "incident_title": incident["title"],
            "incident_description": incident.get("description", ""),
            "suspicious_events": events_res.data or [],
            "agent_logs": [],
        }

        final_state = investigation_graph.invoke(initial_state)

        for step in final_state.get("agent_logs", []):
            db.table("agent_executions").insert(
                {
                    "investigation_id": investigation_id,
                    "agent_name": step["agent_name"],
                    "status": step.get("status", "completed"),
                    "output": step.get("output", {}),
                }
            ).execute()

        final_report = final_state.get("final_report", {})
        db.table("reports").insert(
            {
                "incident_id": incident["id"],
                "investigation_id": investigation_id,
                "report_content": final_report,
                "summary": final_report.get("executive_summary", ""),
            }
        ).execute()

        risk = final_state.get("risk_assessment", {})
        db.table("incidents").update(
            {
                "severity": risk.get("severity", incident.get("severity", "medium")),
                "confidence": risk.get("confidence", incident.get("confidence", 0.5)),
            }
        ).eq("id", incident["id"]).execute()

        db.table("investigations").update(
            {
                "status": "completed",
                "completed_at": datetime.now(timezone.utc).isoformat(),
            }
        ).eq("id", investigation_id).execute()

    except Exception as exc:
        db.table("investigations").update(
            {
                "status": "failed",
                "error_message": str(exc),
                "completed_at": datetime.now(timezone.utc).isoformat(),
            }
        ).eq("id", investigation_id).execute()


@router.post("", response_model=InvestigationResponse, status_code=status.HTTP_202_ACCEPTED)
def start_investigation(
    payload: InvestigationStartRequest,
    background_tasks: BackgroundTasks,
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    verify_project_access(payload.project_id, current_user.id)
    db = get_supabase_client(use_service_role=True)

    inc_res = (
        db.table("incidents")
        .select("*")
        .eq("id", payload.incident_id)
        .eq("project_id", payload.project_id)
        .limit(1)
        .execute()
    )
    if not inc_res.data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Incident not found.")

    incident = inc_res.data[0]
    inv_res = (
        db.table("investigations")
        .insert(
            {
                "incident_id": payload.incident_id,
                "project_id": payload.project_id,
                "status": "queued",
            }
        )
        .execute()
    )
    investigation = inv_res.data[0]
    background_tasks.add_task(_run_investigation_task, investigation["id"], incident)
    return InvestigationResponse(**investigation)


@router.get("/{investigation_id}", response_model=InvestigationResponse)
def get_investigation(
    investigation_id: str,
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    db = get_supabase_client(use_service_role=True)
    inv_res = db.table("investigations").select("*").eq("id", investigation_id).limit(1).execute()
    if not inv_res.data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Investigation not found.")

    inv = inv_res.data[0]
    verify_project_access(inv["project_id"], current_user.id)

    execs = (
        db.table("agent_executions")
        .select("*")
        .eq("investigation_id", investigation_id)
        .order("executed_at", desc=False)
        .execute()
    )
    report_res = (
        db.table("reports")
        .select("id")
        .eq("investigation_id", investigation_id)
        .limit(1)
        .execute()
    )
    report_id = report_res.data[0]["id"] if report_res.data else None

    return InvestigationResponse(
        **inv,
        agent_executions=execs.data or [],
        report_id=report_id,
    )
