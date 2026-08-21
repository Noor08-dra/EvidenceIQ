from typing import List, Dict, Any, Optional
from datetime import datetime
from pydantic import BaseModel


class AnalysisTriggerRequest(BaseModel):
    case_id: str
    include_timeline: bool = True
    include_anomalies: bool = True
    include_relationships: bool = True


class AnomalyItem(BaseModel):
    id: str
    type: str
    severity: str  # low, medium, high, critical
    description: str
    related_evidence_id: Optional[str] = None


class RelationshipItem(BaseModel):
    source_entity: str
    target_entity: str
    relationship_type: str
    confidence: float
    description: str


class AnalysisResponse(BaseModel):
    case_id: str
    status: str
    summary: Optional[str] = None
    anomalies: List[AnomalyItem] = []
    relationships: List[RelationshipItem] = []
    analyzed_at: Optional[datetime] = None
