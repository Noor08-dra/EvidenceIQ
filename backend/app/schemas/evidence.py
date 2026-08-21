from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel


class EvidenceResponse(BaseModel):
    id: str
    case_id: str
    file_name: str
    file_type: str
    file_size_bytes: int
    storage_path: Optional[str] = None
    uploaded_at: datetime
    metadata: Dict[str, Any] = {}


class EvidenceUploadResponse(BaseModel):
    message: str
    evidence: EvidenceResponse


class EvidenceListResponse(BaseModel):
    case_id: str
    items: List[EvidenceResponse]
    total: int
