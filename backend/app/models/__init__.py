"""
Data models for ScamShield.
These represent the core entities of the domain model.
Database ORM bindings (e.g. via Supabase PostgREST / SQLAlchemy) will be attached in future phases.
"""

from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field


class User(BaseModel):
    id: str
    email: str
    full_name: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Case(BaseModel):
    id: str
    user_id: str
    title: str
    fraud_type: str
    status: str = "draft"  # draft, processing, analyzed, closed
    total_financial_loss: Optional[float] = 0.0
    currency: str = "USD"
    incident_date: Optional[datetime] = None
    description: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class Evidence(BaseModel):
    id: str
    case_id: str
    file_name: str
    file_type: str  # image, pdf, chat_export, email, text, document
    file_size_bytes: int
    storage_path: Optional[str] = None
    uploaded_at: datetime = Field(default_factory=datetime.utcnow)
    parsed_metadata: Dict[str, Any] = Field(default_factory=dict)


class TimelineEvent(BaseModel):
    id: str
    case_id: str
    evidence_id: Optional[str] = None
    timestamp: datetime
    title: str
    description: str
    actor: Optional[str] = None
    platform: Optional[str] = None


class AnalysisResult(BaseModel):
    id: str
    case_id: str
    status: str = "pending"  # pending, completed, failed
    anomalies: List[Dict[str, Any]] = Field(default_factory=list)
    relationships: List[Dict[str, Any]] = Field(default_factory=list)
    patterns: List[Dict[str, Any]] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Report(BaseModel):
    id: str
    case_id: str
    report_title: str
    content: Dict[str, Any] = Field(default_factory=dict)
    format: str = "pdf"
    generated_at: datetime = Field(default_factory=datetime.utcnow)
