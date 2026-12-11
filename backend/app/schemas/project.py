from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class ProjectCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    description: str = ""


class ProjectResponse(BaseModel):
    id: str
    user_id: str
    name: str
    description: str = ""
    created_at: Optional[datetime] = None
