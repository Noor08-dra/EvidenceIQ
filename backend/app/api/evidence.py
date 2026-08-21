from typing import List, Optional
from datetime import datetime
import uuid
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, status
from ..schemas.evidence import EvidenceResponse, EvidenceUploadResponse, EvidenceListResponse
from ..services.evidence_service import EvidenceService

router = APIRouter(prefix="/evidence", tags=["Evidence"])
evidence_service = EvidenceService()


@router.get("/case/{case_id}", response_model=EvidenceListResponse)
async def list_evidence_by_case(case_id: str):
    """Retrieve all evidence files associated with a specific case."""
    items = await evidence_service.list_by_case(case_id)
    return EvidenceListResponse(case_id=case_id, items=items, total=len(items))


@router.post("/upload", response_model=EvidenceUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_evidence_file(
    case_id: str = Form(...),
    file: UploadFile = File(...)
):
    """
    Upload a piece of evidence (screenshot, PDF, chat export, etc.).
    Placeholder endpoint - file ingestion and storage integration will follow.
    """
    evidence = await evidence_service.upload_evidence(
        case_id=case_id,
        file_name=file.filename or "unknown_file",
        file_type=file.content_type or "application/octet-stream",
        file_size_bytes=0
    )
    return EvidenceUploadResponse(
        message="Evidence file uploaded successfully (placeholder).",
        evidence=evidence
    )


@router.delete("/{evidence_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_evidence(evidence_id: str):
    """Delete a piece of evidence."""
    return None
