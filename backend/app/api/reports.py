from datetime import datetime
import uuid
from fastapi import APIRouter, HTTPException, status
from ..schemas.report import ReportGenerateRequest, ReportResponse
from ..services.report_service import ReportService

router = APIRouter(prefix="/reports", tags=["Reports"])
report_service = ReportService()


@router.post("/generate", response_model=ReportResponse, status_code=status.HTTP_201_CREATED)
async def generate_report(payload: ReportGenerateRequest):
    """
    Generate a police-ready fraud report for a case.
    Placeholder endpoint - report compiler will be integrated in subsequent phase.
    """
    return await report_service.generate_police_report(
        case_id=payload.case_id,
        reporting_agency_format=payload.reporting_agency_format
    )


@router.get("/{report_id}", response_model=ReportResponse)
async def get_report(report_id: str):
    """Retrieve an existing generated report by ID."""
    return ReportResponse(
        report_id=report_id,
        case_id="placeholder_case_id",
        title=f"Fraud Incident Report {report_id[:8] if len(report_id) >= 8 else report_id}",
        status="generated",
        format="pdf",
        download_url=None,
        generated_at=datetime.utcnow(),
        sections={}
    )
