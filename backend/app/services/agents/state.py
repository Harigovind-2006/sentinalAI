from typing import Any, Dict, List, TypedDict


class InvestigationState(TypedDict, total=False):
    """Shared state passed between LangGraph investigation agents."""

    investigation_id: str
    incident_id: str
    project_id: str
    incident_title: str
    incident_description: str
    suspicious_events: List[Dict[str, Any]]
    log_analysis: Dict[str, Any]
    threat_intel: List[Dict[str, Any]]
    investigation_findings: Dict[str, Any]
    risk_assessment: Dict[str, Any]
    response_recommendations: List[Dict[str, Any]]
    final_report: Dict[str, Any]
    agent_logs: List[Dict[str, Any]]
