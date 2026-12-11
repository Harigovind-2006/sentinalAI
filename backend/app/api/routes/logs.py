from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status

from app.api.deps import get_current_user, verify_project_access
from app.core.config import get_settings
from app.core.security import AuthenticatedUser
from app.db.supabase_client import get_supabase_client
from app.schemas.log import LogUploadResponse, ParsedLogResponse
from app.services.detection.engine import run_detection_rules
from app.services.ingestion.parser import parse_log_content, validate_log_file

router = APIRouter(prefix="/api/logs", tags=["Logs"])


@router.post("/upload", response_model=LogUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_log_file(
    project_id: str = Form(...),
    file: UploadFile = File(...),
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    verify_project_access(project_id, current_user.id)
    settings = get_settings()
    content_bytes = await file.read()

    try:
        file_type = validate_log_file(file.filename or "", content_bytes, settings.max_upload_size_bytes)
        events = parse_log_content(file_type, content_bytes)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    findings = run_detection_rules(events)
    suspicious_count = sum(1 for ev in events if ev.is_suspicious)

    db = get_supabase_client(use_service_role=True)
    file_row = (
        db.table("uploaded_files")
        .insert(
            {
                "project_id": project_id,
                "filename": file.filename,
                "file_type": file_type,
                "file_size_bytes": len(content_bytes),
                "upload_status": "parsed",
                "total_events": len(events),
                "suspicious_events": suspicious_count,
            }
        )
        .execute()
    )
    file_id = file_row.data[0]["id"]

    event_rows = [
        {
            "file_id": file_id,
            "project_id": project_id,
            "timestamp": ev.timestamp.isoformat() if ev.timestamp else None,
            "source_ip": ev.source_ip,
            "username": ev.username,
            "event_type": ev.event_type,
            "severity_hint": ev.severity_hint,
            "is_suspicious": ev.is_suspicious,
            "detection_rule": ev.detection_rule,
            "raw_data": ev.raw_data,
        }
        for ev in events
    ]
    inserted_events = db.table("security_events").insert(event_rows).execute().data or []

    created_incident_ids = []
    for finding in findings:
        inc_row = (
            db.table("incidents")
            .insert(
                {
                    "project_id": project_id,
                    "title": finding.rule_name,
                    "description": finding.description,
                    "severity": finding.severity,
                    "confidence": finding.confidence,
                    "status": "open",
                }
            )
            .execute()
        )
        incident_id = inc_row.data[0]["id"]
        created_incident_ids.append(incident_id)

        evidence_rows = []
        for idx in finding.matched_event_indices[:25]:
            ev_id = inserted_events[idx]["id"] if idx < len(inserted_events) else None
            evidence_rows.append(
                {
                    "incident_id": incident_id,
                    "event_id": ev_id,
                    "description": finding.description,
                    "source_reference": f"{file.filename} (rule {finding.rule_id})",
                }
            )
        if evidence_rows:
            db.table("incident_evidence").insert(evidence_rows).execute()

    return LogUploadResponse(
        file_id=file_id,
        project_id=project_id,
        filename=file.filename or "",
        file_type=file_type,
        upload_status="parsed",
        total_events=len(events),
        suspicious_events=suspicious_count,
        findings=findings,
        created_incident_ids=created_incident_ids,
    )


@router.get("/{file_id}", response_model=ParsedLogResponse)
def get_parsed_log(
    file_id: str,
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    db = get_supabase_client(use_service_role=True)
    file_res = db.table("uploaded_files").select("*").eq("id", file_id).limit(1).execute()
    if not file_res.data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Log file not found.")

    file_record = file_res.data[0]
    verify_project_access(file_record["project_id"], current_user.id)

    events_res = (
        db.table("security_events")
        .select("*")
        .eq("file_id", file_id)
        .order("timestamp", desc=False)
        .limit(500)
        .execute()
    )

    return ParsedLogResponse(
        file_id=file_record["id"],
        project_id=file_record["project_id"],
        filename=file_record["filename"],
        file_type=file_record["file_type"],
        upload_status=file_record["upload_status"],
        total_events=file_record["total_events"],
        events=events_res.data or [],
    )
