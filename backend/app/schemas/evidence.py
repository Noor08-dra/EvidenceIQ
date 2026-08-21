from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel


class EvidenceResponse(BaseModel):
    id: str
    case_id: str
    user_id: str
    original_filename: str
    storage_path: str
    file_type: str
    file_size: int
    created_at: datetime
    updated_at: datetime


class EvidenceUploadResponse(BaseModel):
    message: str
    evidence: EvidenceResponse


class EvidenceListResponse(BaseModel):
    case_id: Optional[str] = None
    items: List[EvidenceResponse]
    total: int


class EvidenceSignedUrlResponse(BaseModel):
    evidence_id: str
    signed_url: str
    expires_in: int
