from fastapi import APIRouter, Depends, File, Form, Query, UploadFile, status
from ..schemas.auth import MessageResponse
from ..schemas.evidence import (
    EvidenceListResponse,
    EvidenceSignedUrlResponse,
    EvidenceUploadResponse,
)
from ..schemas.evidence_processing import EvidenceProcessingResult
from ..services.evidence_processing_service import EvidenceProcessingService
from ..schemas.ai_analysis import AIAnalysisInput, AIAnalysisResult
from ..services.gemini_ai_service import GeminiAIService
from ..services.ai_analysis_persistence_service import AIAnalysisPersistenceService
from ..services.evidence_service import EvidenceService
from ..utils.auth import AuthenticatedUser, get_current_user

router = APIRouter(prefix="/evidence", tags=["Evidence"])
evidence_service = EvidenceService()
evidence_processing_service = EvidenceProcessingService()
gemini_ai_service = GeminiAIService()
ai_analysis_persistence_service = AIAnalysisPersistenceService()


@router.get("", response_model=EvidenceListResponse)
async def list_evidence_for_current_user(
    case_id: str | None = None,
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    """Retrieve all evidence files belonging to the authenticated user, optionally filtered by case."""
    items = await evidence_service.list_by_user(
        user_id=current_user.id,
        access_token=current_user.access_token,
        case_id=case_id,
    )
    return EvidenceListResponse(case_id=case_id, items=items, total=len(items))


@router.get("/case/{case_id}", response_model=EvidenceListResponse)
async def list_evidence_by_case(
    case_id: str,
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    """Retrieve all evidence files associated with a specific case."""
    items = await evidence_service.list_by_case(
        case_id=case_id,
        user_id=current_user.id,
        access_token=current_user.access_token,
    )
    return EvidenceListResponse(case_id=case_id, items=items, total=len(items))


@router.post("/upload", response_model=EvidenceUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_evidence_file(
    case_id: str = Form(...),
    file: UploadFile = File(...),
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    """Upload evidence to private Supabase Storage and persist metadata in DB."""
    evidence = await evidence_service.upload_evidence(
        user_id=current_user.id,
        access_token=current_user.access_token,
        case_id=case_id,
        file=file,
    )
    return EvidenceUploadResponse(
        message="Evidence file uploaded successfully.",
        evidence=evidence,
    )


@router.delete("/{evidence_id}", response_model=MessageResponse)
async def delete_evidence(
    evidence_id: str,
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    """Delete an evidence record and corresponding storage object."""
    await evidence_service.delete_evidence(
        evidence_id=evidence_id,
        user_id=current_user.id,
        access_token=current_user.access_token,
    )
    return MessageResponse(message="Evidence deleted successfully.")


@router.get("/{evidence_id}/signed-url", response_model=EvidenceSignedUrlResponse)
async def get_evidence_signed_url(
    evidence_id: str,
    expires_in: int = Query(300, ge=60, le=3600),
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    """Generate a short-lived signed URL for an owned evidence file."""
    signed_url = await evidence_service.get_signed_url(
        evidence_id=evidence_id,
        user_id=current_user.id,
        access_token=current_user.access_token,
        expires_in=expires_in,
    )
    return EvidenceSignedUrlResponse(
        evidence_id=evidence_id,
        signed_url=signed_url,
        expires_in=expires_in,
    )


@router.post("/{evidence_id}/process", response_model=EvidenceProcessingResult)
async def process_evidence(
    evidence_id: str,
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    """Download, extract, normalize, and persist text from an owned evidence item."""
    return await evidence_processing_service.process_evidence(
        evidence_id=evidence_id,
        user_id=current_user.id,
        access_token=current_user.access_token,
    )


@router.post("/{evidence_id}/analyze", response_model=AIAnalysisResult)
async def analyze_evidence(
    evidence_id: str,
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    """Analyze the latest persisted extraction for an owned evidence item."""
    import logging
    logger = logging.getLogger("scamshield.api.evidence")
    
    logger.info(f"analyze_evidence called: evidence_id={evidence_id} user_id={current_user.id}")
    
    try:
        logger.info("Step 1: Getting processing result...")
        processing_result = await evidence_processing_service.get_processing_result(
            evidence_id=evidence_id,
            user_id=current_user.id,
            access_token=current_user.access_token,
        )
        logger.info(f"Processing result retrieved: extraction_status={processing_result.extraction_status}")
        
        logger.info("Step 2: Creating AIAnalysisInput...")
        analysis_input = AIAnalysisInput.from_processing_result(processing_result)
        logger.info(f"AIAnalysisInput created: evidence_id={analysis_input.evidence_id}")
        
        logger.info("Step 3: Calling Gemini AI service...")
        result = await gemini_ai_service.analyze(analysis_input)
        logger.info(f"Gemini analysis complete: risk_level={result.risk_level}")
        
        logger.info("Step 4: Persisting analysis result...")
        saved_result = await ai_analysis_persistence_service.save(
            result=result,
            user_id=current_user.id,
            access_token=current_user.access_token,
        )
        logger.info("Analysis result saved successfully")
        
        return saved_result
    except Exception as e:
        logger.error(f"analyze_evidence failed: {type(e).__name__}: {str(e)}", exc_info=True)
        raise


@router.get("/{evidence_id}/analysis", response_model=AIAnalysisResult)
async def get_evidence_analysis(
    evidence_id: str,
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    """Retrieve the latest saved analysis for an owned evidence item."""
    await evidence_processing_service.get_processing_result(
        evidence_id=evidence_id,
        user_id=current_user.id,
        access_token=current_user.access_token,
    )
    return await ai_analysis_persistence_service.get_latest(
        evidence_id=evidence_id,
        user_id=current_user.id,
        access_token=current_user.access_token,
    )


@router.get("/{evidence_id}/process", response_model=EvidenceProcessingResult)
async def get_processing_result(
    evidence_id: str,
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    """Retrieve the latest persisted processing result for an owned evidence item."""
    return await evidence_processing_service.get_processing_result(
        evidence_id=evidence_id,
        user_id=current_user.id,
        access_token=current_user.access_token,
    )
