from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class KnowledgeIndexRequest(BaseModel):
    title: str = Field(..., min_length=1)
    source: str = Field(..., description="e.g. MITRE ATT&CK, OWASP, NIST SP 800-61, CISA")
    version: str = "1.0"
    source_url: str = ""
    content: str = Field(..., min_length=10)


class KnowledgeIndexResponse(BaseModel):
    document_id: str
    title: str
    source: str
    chunk_count: int
    indexed_at: Optional[datetime] = None


class KnowledgeQueryRequest(BaseModel):
    query: str = Field(..., min_length=3)
    top_k: int = Field(default=5, ge=1, le=20)
    source_filter: Optional[str] = None


class KnowledgeChunkResult(BaseModel):
    chunk_id: str
    text: str
    score: float
    title: str = ""
    source: str = ""
    version: str = ""
    source_url: str = ""


class KnowledgeQueryResponse(BaseModel):
    query: str
    results: List[KnowledgeChunkResult] = Field(default_factory=list)
