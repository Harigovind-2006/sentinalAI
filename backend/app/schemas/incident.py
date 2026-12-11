from datetime import datetime
from typing import List, Literal, Optional

from pydantic import BaseModel, Field

SeverityLevel = Literal["low", "medium", "high", "critical"]
IncidentStatus = Literal["open", "investigating", "resolved", "false_positive"]


class IncidentEvidenceItem(BaseModel):
    id: Optional[str] = None
    event_id: Optional[str] = None
    description: str
    source_reference: str = ""


class IncidentUpdate(BaseModel):
    severity: Optional[SeverityLevel] = None
    confidence: Optional[float] = Field(default=None, ge=0.0, le=1.0)
    status: Optional[IncidentStatus] = None


class IncidentResponse(BaseModel):
    id: str
    project_id: str
    title: str
    description: str = ""
    severity: SeverityLevel = "medium"
    confidence: float = 0.5
    status: IncidentStatus = "open"
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    evidence: List[IncidentEvidenceItem] = Field(default_factory=list)
