from datetime import datetime
from typing import Any, Dict, Optional

from pydantic import BaseModel, Field


class EvidenceProcessingResult(BaseModel):
    id: Optional[str] = None
    evidence_id: str
    filename: str
    file_type: str
    extracted_text: str = ""
    extraction_method: str
    extraction_status: str
    normalized_metadata: Dict[str, Any] = Field(default_factory=dict)
    error_message: Optional[str] = None
    created_at: Optional[datetime] = None
    extracted_at: Optional[datetime] = None