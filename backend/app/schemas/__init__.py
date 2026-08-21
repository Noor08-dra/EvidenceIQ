"""Pydantic schemas for request and response validation."""

from .auth import UserRegisterRequest, UserLoginRequest, AuthResponse, UserProfileResponse
from .case import CaseCreateRequest, CaseUpdateRequest, CaseResponse, CaseListResponse
from .evidence import EvidenceUploadResponse, EvidenceResponse, EvidenceListResponse, EvidenceSignedUrlResponse
from .evidence_processing import EvidenceProcessingResult
from .ai_analysis import AIAnalysisInput, AIAnalysisResult, AIEntity, AIEvent, ScamIndicator
from .analysis import AnalysisTriggerRequest, AnalysisResponse
from .report import ReportGenerateRequest, ReportResponse

__all__ = [
    "UserRegisterRequest",
    "UserLoginRequest",
    "AuthResponse",
    "UserProfileResponse",
    "CaseCreateRequest",
    "CaseUpdateRequest",
    "CaseResponse",
    "CaseListResponse",
    "EvidenceUploadResponse",
    "EvidenceResponse",
    "EvidenceListResponse",
    "EvidenceSignedUrlResponse",
    "EvidenceProcessingResult",
    "AIAnalysisInput",
    "AIAnalysisResult",
    "AIEntity",
    "AIEvent",
    "ScamIndicator",
    "AnalysisTriggerRequest",
    "AnalysisResponse",
    "ReportGenerateRequest",
    "ReportResponse",
]
