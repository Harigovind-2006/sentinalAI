from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import Response

from app.api.deps import get_current_user, verify_project_access
from app.core.security import AuthenticatedUser
from app.db.supabase_client import get_supabase_client
from app.schemas.investigation import ReportResponse
from app.services.reports.pdf_export import generate_report_pdf

router = APIRouter(prefix="/api/reports", tags=["Reports"])


def _get_authorized_report(report_id: str, user_id: str) -> dict:
    db = get_supabase_client(use_service_role=True)
    rep_res = db.table("reports").select("*").eq("id", report_id).limit(1).execute()
    if not rep_res.data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found.")

    report = rep_res.data[0]
    inc_res = db.table("incidents").select("project_id").eq("id", report["incident_id"]).limit(1).execute()
    if not inc_res.data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Associated incident not found.")

    verify_project_access(inc_res.data[0]["project_id"], user_id)
    return report


@router.get("/{report_id}", response_model=ReportResponse)
def get_report(
    report_id: str,
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    report = _get_authorized_report(report_id, current_user.id)
    return ReportResponse(**report)


@router.get("/{report_id}/pdf")
def download_report_pdf(
    report_id: str,
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    report = _get_authorized_report(report_id, current_user.id)
    pdf_bytes = generate_report_pdf(report.get("report_content") or {})
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="sentinelai_report_{report_id}.pdf"'},
    )
