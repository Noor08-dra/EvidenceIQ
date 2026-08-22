from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import Response
from ..schemas.case import CaseCreateRequest, CaseUpdateRequest, CaseResponse, CaseListResponse
from ..schemas.case_analysis import CaseAnalysisInput, CaseAnalysisResponse
from ..services.case_service import CaseService
from ..services.evidence_service import EvidenceService
from ..services.evidence_processing_service import EvidenceProcessingService
from ..services.gemini_case_analysis_service import GeminiCaseAnalysisService
from ..services.case_analysis_persistence_service import CaseAnalysisPersistenceService
from ..services.case_report_service import CaseReportService
from ..utils.auth import get_current_user, AuthenticatedUser
import logging

router = APIRouter(prefix="/cases", tags=["Cases"])
case_service = CaseService()
evidence_service = EvidenceService()
evidence_processing_service = EvidenceProcessingService()
gemini_case_analysis_service = GeminiCaseAnalysisService()
case_analysis_persistence_service = CaseAnalysisPersistenceService()
case_report_service = CaseReportService()

logger = logging.getLogger("evidenceiq.api.cases")


@router.get("", response_model=CaseListResponse)
async def list_cases(current_user: AuthenticatedUser = Depends(get_current_user)):
    """
    Retrieve all cases belonging strictly to the authenticated user.
    """
    items = await case_service.list_cases(
        user_id=current_user.id,
        access_token=current_user.access_token
    )
    return CaseListResponse(items=items, total=len(items))


@router.post("", response_model=CaseResponse, status_code=status.HTTP_201_CREATED)
async def create_case(
    payload: CaseCreateRequest,
    current_user: AuthenticatedUser = Depends(get_current_user)
):
    """
    Create a new fraud investigation case for the authenticated user.
    """
    return await case_service.create_case(
        user_id=current_user.id,
        payload=payload,
        access_token=current_user.access_token
    )


@router.get("/{case_id}", response_model=CaseResponse)
async def get_case(
    case_id: str,
    current_user: AuthenticatedUser = Depends(get_current_user)
):
    """
    Retrieve details for a specific case owned by the authenticated user.
    """
    return await case_service.get_case(
        case_id=case_id,
        user_id=current_user.id,
        access_token=current_user.access_token
    )


@router.patch("/{case_id}", response_model=CaseResponse)
async def update_case(
    case_id: str,
    payload: CaseUpdateRequest,
    current_user: AuthenticatedUser = Depends(get_current_user)
):
    """
    Update a case owned by the authenticated user.
    """
    return await case_service.update_case(
        case_id=case_id,
        user_id=current_user.id,
        payload=payload,
        access_token=current_user.access_token
    )


@router.delete("/{case_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_case(
    case_id: str,
    current_user: AuthenticatedUser = Depends(get_current_user)
):
    """
    Delete a case owned by the authenticated user.
    """
    await case_service.delete_case(
        case_id=case_id,
        user_id=current_user.id,
        access_token=current_user.access_token
    )
    return None


@router.post("/{case_id}/analyze", response_model=CaseAnalysisResponse)
async def analyze_case(
    case_id: str,
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    """
    Perform comprehensive case-level analysis on ALL evidence belonging to a case.
    
    This endpoint:
    1. Verifies case ownership
    2. Retrieves all evidence for the case
    3. Gets processing results for each evidence
    4. Builds unified analysis input
    5. Calls Gemini for cross-evidence analysis
    6. Persists the structured result
    7. Returns the complete case analysis
    
    The analysis identifies:
    - Cross-evidence relationships (same entities appearing in multiple files)
    - Unified timeline across all evidence
    - Financial loss with supporting evidence
    - Scam type and confidence
    - Key findings with provenance tracking
    """
    logger.info(
        "analyze_case called: case_id=%s user_id=%s",
        case_id,
        current_user.id,
    )

    try:
        # Step 1: Verify case ownership
        logger.info("Step 1: Verifying case ownership...")
        case = await case_service.get_case(
            case_id=case_id,
            user_id=current_user.id,
            access_token=current_user.access_token,
        )
        logger.info("Case verified: title=%s", case.title)

        # Step 2: Retrieve all evidence for the case
        logger.info("Step 2: Retrieving evidence for case...")
        evidence_items = await evidence_service.list_by_case(
            case_id=case_id,
            user_id=current_user.id,
            access_token=current_user.access_token,
        )
        logger.info("Found %d evidence files", len(evidence_items))

        if not evidence_items:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Case has no evidence files. Upload at least one evidence file before analyzing the case.",
            )

        # Step 3: Get processing results for each evidence
        logger.info("Step 3: Retrieving processing results...")
        processing_results = []
        skipped_count = 0

        for evidence in evidence_items:
            try:
                # Try to get the latest processing result for this evidence
                proc_result = await evidence_processing_service.get_processing_result(
                    evidence_id=evidence.id,
                    user_id=current_user.id,
                    access_token=current_user.access_token,
                )
                processing_results.append(proc_result)
                logger.info(
                    "Processing result retrieved: evidence_id=%s status=%s",
                    evidence.id,
                    proc_result.extraction_status,
                )
            except HTTPException as exc:
                if exc.status_code == 404:
                    # Evidence hasn't been processed yet - skip it but log
                    logger.warning(
                        "Evidence not yet processed, skipping: evidence_id=%s filename=%s",
                        evidence.id,
                        evidence.original_filename,
                    )
                    skipped_count += 1
                    continue
                # Re-raise other HTTP exceptions (auth failures, etc.)
                raise

        if not processing_results:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=(
                    f"None of the {len(evidence_items)} evidence files have been processed yet. "
                    "Process evidence files using POST /api/evidence/{{evidence_id}}/process before analyzing the case."
                ),
            )

        if skipped_count > 0:
            logger.info(
                "Skipped %d unprocessed evidence files out of %d total",
                skipped_count,
                len(evidence_items),
            )

        # Step 4: Build case analysis input
        logger.info("Step 4: Building case analysis input...")
        analysis_input = CaseAnalysisInput.from_case_and_processing_results(
            case_id=case_id,
            case_title=case.title,
            case_description=case.description,
            processing_results=processing_results,
        )
        logger.info(
            "Analysis input prepared: total=%d successful=%d failed=%d",
            analysis_input.total_evidence_count,
            analysis_input.successful_extractions,
            analysis_input.failed_extractions,
        )

        # Step 5: Call Gemini for case-level analysis
        logger.info("Step 5: Calling Gemini case analysis service...")
        analysis_result = await gemini_case_analysis_service.analyze_case(analysis_input)
        logger.info(
            "Case analysis completed: scam_type=%s confidence=%.2f entities=%d correlations=%d",
            analysis_result.scam_type,
            analysis_result.confidence,
            len(analysis_result.entities),
            len(analysis_result.evidence_correlations),
        )

        # Step 6: Persist the analysis result
        logger.info("Step 6: Persisting case analysis result...")
        saved_result = await case_analysis_persistence_service.save(
            result=analysis_result,
            user_id=current_user.id,
            access_token=current_user.access_token,
        )
        logger.info("Case analysis saved successfully: analysis_id=%s", saved_result.id)

        return saved_result

    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as exc:
        logger.error(
            "Unexpected error in analyze_case: case_id=%s error=%s",
            case_id,
            exc,
            exc_info=True,
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Case analysis failed: {type(exc).__name__}",
        ) from exc


@router.get("/{case_id}/analysis", response_model=CaseAnalysisResponse)
async def get_case_analysis(
    case_id: str,
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    """
    Retrieve the most recent case-level analysis for a case.
    
    Returns the latest comprehensive analysis that identifies:
    - Cross-evidence relationships
    - Unified timeline
    - Financial loss
    - Key findings with provenance
    - Scam indicators and recommendations
    """
    logger.info(
        "get_case_analysis called: case_id=%s user_id=%s",
        case_id,
        current_user.id,
    )

    # Verify case ownership first
    await case_service.get_case(
        case_id=case_id,
        user_id=current_user.id,
        access_token=current_user.access_token,
    )

    # Retrieve the latest case analysis
    return await case_analysis_persistence_service.get_latest(
        case_id=case_id,
        user_id=current_user.id,
        access_token=current_user.access_token,
    )


@router.get("/{case_id}/report")
async def generate_case_report(
    case_id: str,
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    """
    Generate a professional PDF case report from persisted analysis data.
    
    This endpoint generates a comprehensive police-ready investigation report including:
    - Executive summary with AI analysis
    - Financial loss assessment
    - Extracted entities with provenance
    - Incident timeline across all evidence
    - Cross-evidence correlations
    - Suspicious indicators and key findings
    - Recommendations
    - Complete evidence inventory
    
    Requirements:
    - User must own the case
    - Case must have completed analysis (POST /api/cases/{case_id}/analyze)
    
    Returns:
    - PDF file as application/pdf
    - Filename: EvidenceIQ_Case_Report_{case_id}.pdf
    """
    logger.info(
        "generate_case_report called: case_id=%s user_id=%s",
        case_id,
        current_user.id,
    )

    try:
        # Generate PDF bytes from persisted data
        pdf_bytes = await case_report_service.generate_report(
            case_id=case_id,
            user_id=current_user.id,
            access_token=current_user.access_token,
        )

        # Return PDF with download headers
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename=EvidenceIQ_Case_Report_{case_id}.pdf"
            },
        )

    except HTTPException:
        # Re-raise HTTP exceptions (404, 403, 422) as-is
        raise
    except Exception as exc:
        logger.error(
            "Unexpected error generating report: case_id=%s error=%s",
            case_id,
            exc,
            exc_info=True,
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Report generation failed: {type(exc).__name__}",
        ) from exc

