from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel


class CaseCreateRequest(BaseModel):
    title: str
    description: Optional[str] = None


class CaseUpdateRequest(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None


class CaseResponse(BaseModel):
    id: str
    user_id: str
    title: str
    description: Optional[str] = None
    status: str = "active"
    created_at: datetime
    updated_at: datetime


class CaseListResponse(BaseModel):
    items: List[CaseResponse]
    total: int
