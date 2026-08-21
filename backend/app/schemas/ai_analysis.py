from datetime import datetime
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field

from .evidence_processing import EvidenceProcessingResult


RiskLevel = Literal["low", "medium", "high", "critical", "unknown"]


class AIAnalysisInput(BaseModel):
    """Provider-neutral input built from a persisted evidence processing result."""

    evidence_id: str
    filename: str
    file_type: str
    extracted_text: str = ""
    normalized_metadata: Dict[str, Any] = Field(default_factory=dict)
    extraction_status: str
    extraction_method: str

    @classmethod
    def from_processing_result(cls, result: EvidenceProcessingResult) -> "AIAnalysisInput":
        return cls(
            evidence_id=result.evidence_id,
            filename=result.filename,
            file_type=result.file_type,
            extracted_text=result.extracted_text,
            normalized_metadata=result.normalized_metadata,
            extraction_status=result.extraction_status,
            extraction_method=result.extraction_method,
        )


class AIEntity(BaseModel):
    name: str
    entity_type: str
    confidence: float = Field(ge=0, le=1)
    context: Optional[str] = None


class AIEvent(BaseModel):
    description: str
    event_type: Optional[str] = None
    timestamp: Optional[datetime] = None
    actors: List[str] = Field(default_factory=list)
    evidence_reference: Optional[str] = None


class ScamIndicator(BaseModel):
    indicator: str
    description: str
    severity: RiskLevel = "unknown"
    confidence: float = Field(ge=0, le=1)
    evidence_reference: Optional[str] = None


class AIAnalysisResult(BaseModel):
    evidence_id: str
    summary: str
    entities: List[AIEntity] = Field(default_factory=list)
    events: List[AIEvent] = Field(default_factory=list)
    scam_indicators: List[ScamIndicator] = Field(default_factory=list)
    risk_level: RiskLevel
    confidence: float = Field(ge=0, le=1)
    analyzed_at: Optional[datetime] = None
    provider: str = "unknown"
