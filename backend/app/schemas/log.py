from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class NormalizedSecurityEvent(BaseModel):
    """Canonical representation of a parsed security log event."""

    timestamp: Optional[datetime] = None
    source_ip: Optional[str] = None
    username: Optional[str] = None
    event_type: str = "unknown"
    severity_hint: str = "info"
    is_suspicious: bool = False
    detection_rule: Optional[str] = None
    raw_data: Dict[str, Any] = Field(default_factory=dict)


class DetectionFinding(BaseModel):
    """Deterministic rule-based detection finding."""

    rule_id: str
    rule_name: str
    severity: str = "medium"
    confidence: float = Field(default=0.7, ge=0.0, le=1.0)
    description: str
    matched_event_indices: List[int] = Field(default_factory=list)
    source_ips: List[str] = Field(default_factory=list)
    usernames: List[str] = Field(default_factory=list)


class LogUploadResponse(BaseModel):
    file_id: str
    project_id: str
    filename: str
    file_type: str
    upload_status: str
    total_events: int
    suspicious_events: int
    findings: List[DetectionFinding] = Field(default_factory=list)
    created_incident_ids: List[str] = Field(default_factory=list)


class ParsedLogResponse(BaseModel):
    file_id: str
    project_id: str
    filename: str
    file_type: str
    upload_status: str
    total_events: int
    events: List[Dict[str, Any]] = Field(default_factory=list)
