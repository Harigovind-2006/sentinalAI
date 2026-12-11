from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class InvestigationStartRequest(BaseModel):
    project_id: str
    incident_id: str


class AgentExecutionRecord(BaseModel):
    id: Optional[str] = None
    agent_name: str
    status: str = "completed"
    output: Dict[str, Any] = Field(default_factory=dict)
    executed_at: Optional[datetime] = None


class InvestigationResponse(BaseModel):
    id: str
    incident_id: str
    project_id: str
    status: str
    error_message: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    agent_executions: List[AgentExecutionRecord] = Field(default_factory=list)
    report_id: Optional[str] = None


class ReportResponse(BaseModel):
    id: str
    incident_id: str
    investigation_id: Optional[str] = None
    summary: str = ""
    report_content: Dict[str, Any] = Field(default_factory=dict)
    created_at: Optional[datetime] = None
