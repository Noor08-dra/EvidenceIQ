from typing import Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel


class ReportGenerateRequest(BaseModel):
    case_id: str
    include_evidence_hashes: bool = True
    include_timeline: bool = True
    include_anomaly_findings: bool = True
    reporting_agency_format: str = "general_cybercrime"  # general_cybercrime, ic3, local_police


class ReportResponse(BaseModel):
    report_id: str
    case_id: str
    title: str
    status: str
    format: str
    download_url: Optional[str] = None
    generated_at: datetime
    sections: Dict[str, Any] = {}
