# backend/app/schemas.py
from pydantic import BaseModel
from typing import Optional

class IssueIn(BaseModel):
    description: str
    location: str
    zone: Optional[str] = None
    category: Optional[str] = None
    urgency: Optional[str] = None
    status: Optional[str] = None
    agent: Optional[str] = None
    created_at: Optional[str] = None

class IssueOut(IssueIn):
    id: int
