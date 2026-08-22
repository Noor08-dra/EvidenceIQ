"""
Pydantic schemas for case-level analysis.

A case analysis aggregates insights from multiple evidence files,
identifying cross-evidence relationships, timelines, and patterns.
"""
from datetime import datetime
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field

from .evidence_processing import EvidenceProcessingResult


RiskLevel = Literal["low", "medium", "high", "critical", "unknown"]
ScamType = Literal[
    "phishing",
    "investment_fraud",
    "romance_scam",
    "tech_support_scam",
    "impersonation",
    "payment_fraud",
    "loan_scam",
    "job_scam",
    "lottery_scam",
    "extortion",
    "identity_theft",
    "cryptocurrency_scam",
    "other",
    "unknown"
]


class CaseAnalysisInput(BaseModel):
    """
    Provider-neutral input aggregating all evidence processing results for a case.
    
    This structure is passed to the AI for comprehensive case analysis.
    """
    case_id: str
    case_title: str
    case_description: Optional[str] = None
    evidence_items: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="List of evidence metadata with extracted text and processing status"
    )
    total_evidence_count: int = 0
    successful_extractions: int = 0
    failed_extractions: int = 0

    @classmethod
    def from_case_and_processing_results(
        cls,
        case_id: str,
        case_title: str,
        case_description: Optional[str],
        processing_results: List[EvidenceProcessingResult],
    ) -> "CaseAnalysisInput":
        """
        Build a case analysis input from a case and its evidence processing results.
        """
        evidence_items = []
        successful = 0
        failed = 0

        for result in processing_results:
            evidence_items.append({
                "evidence_id": result.evidence_id,
                "filename": result.filename,
                "file_type": result.file_type,
                "extracted_text": result.extracted_text,
                "extraction_method": result.extraction_method,
                "extraction_status": result.extraction_status,
                "normalized_metadata": result.normalized_metadata,
                "error_message": result.error_message,
            })
            
            if result.extraction_status == "success":
                successful += 1
            else:
                failed += 1

        return cls(
            case_id=case_id,
            case_title=case_title,
            case_description=case_description,
            evidence_items=evidence_items,
            total_evidence_count=len(processing_results),
            successful_extractions=successful,
            failed_extractions=failed,
        )


class CaseEntity(BaseModel):
    """An entity extracted from case evidence with provenance tracking."""
    name: str
    entity_type: str = Field(
        description="Type: person, email, phone, url, organization, account, address, etc."
    )
    confidence: float = Field(ge=0, le=1)
    context: Optional[str] = None
    supporting_evidence: List[str] = Field(
        default_factory=list,
        description="Filenames of evidence files where this entity appears"
    )


class CaseEvent(BaseModel):
    """A significant event in the case timeline with provenance."""
    description: str
    event_type: Optional[str] = Field(
        None,
        description="Type: communication, transaction, threat, promise, etc."
    )
    timestamp: Optional[datetime] = None
    actors: List[str] = Field(default_factory=list, description="People/entities involved")
    supporting_evidence: List[str] = Field(
        default_factory=list,
        description="Filenames of evidence files that document this event"
    )


class FinancialLoss(BaseModel):
    """Financial loss information with provenance."""
    amount: Optional[float] = None
    currency: str = "INR"
    description: str
    confidence: float = Field(ge=0, le=1)
    supporting_evidence: List[str] = Field(
        default_factory=list,
        description="Filenames of evidence files that support this loss claim"
    )


class KeyFinding(BaseModel):
    """An important finding with provenance tracking."""
    finding: str
    importance: Literal["low", "medium", "high", "critical"] = "medium"
    confidence: float = Field(ge=0, le=1)
    supporting_evidence: List[str] = Field(
        default_factory=list,
        description="Filenames of evidence files that support this finding"
    )


class EvidenceCorrelation(BaseModel):
    """A relationship or pattern identified across multiple evidence files."""
    correlation_type: str = Field(
        description="Type: shared_entity, timeline_match, contradiction, corroboration, etc."
    )
    description: str
    evidence_files: List[str] = Field(
        min_length=2,
        description="At least 2 evidence files involved in this correlation"
    )
    confidence: float = Field(ge=0, le=1)


class SuspiciousIndicator(BaseModel):
    """A scam indicator identified across the case with provenance."""
    indicator: str
    description: str
    severity: RiskLevel = "unknown"
    confidence: float = Field(ge=0, le=1)
    supporting_evidence: List[str] = Field(
        default_factory=list,
        description="Filenames of evidence files showing this indicator"
    )


class CaseAnalysisResult(BaseModel):
    """
    Comprehensive structured analysis of all evidence in a case.
    
    This schema enforces provenance tracking: every significant finding
    must reference the evidence files that support it, which is critical
    for generating police-ready reports.
    """
    case_id: str
    
    # High-level assessment
    summary: str = Field(description="Executive summary of the case")
    scam_type: ScamType = Field(
        default="unknown",
        description="Primary scam classification"
    )
    confidence: float = Field(
        ge=0,
        le=1,
        description="Overall confidence in this analysis"
    )
    
    # Financial impact
    financial_loss: Optional[FinancialLoss] = None
    
    # Entities extracted from all evidence
    entities: List[CaseEntity] = Field(
        default_factory=list,
        description="People, organizations, accounts, contacts extracted from all evidence"
    )
    
    # Timeline of events
    timeline: List[CaseEvent] = Field(
        default_factory=list,
        description="Chronological sequence of events across all evidence"
    )
    
    # Important findings
    key_findings: List[KeyFinding] = Field(
        default_factory=list,
        description="Critical findings for the investigation"
    )
    
    # Cross-evidence relationships
    evidence_correlations: List[EvidenceCorrelation] = Field(
        default_factory=list,
        description="Relationships and patterns identified across multiple evidence files"
    )
    
    # Scam indicators
    suspicious_indicators: List[SuspiciousIndicator] = Field(
        default_factory=list,
        description="Scam indicators and red flags identified in the evidence"
    )
    
    # Recommendations
    recommendations: List[str] = Field(
        default_factory=list,
        description="Recommended actions for the victim or investigators"
    )
    
    # Metadata
    analyzed_at: Optional[datetime] = None
    provider: str = "unknown"
    evidence_analyzed: int = Field(
        default=0,
        description="Number of evidence files successfully analyzed"
    )
    evidence_failed: int = Field(
        default=0,
        description="Number of evidence files that could not be processed"
    )


class CaseAnalysisResponse(BaseModel):
    """Response schema for case analysis API endpoints."""
    id: Optional[str] = None
    case_id: str
    user_id: str
    analysis: CaseAnalysisResult
    created_at: Optional[datetime] = None
