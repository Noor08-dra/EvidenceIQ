"""
Service for persisting and retrieving case-level analysis results.

This service handles database operations for case analysis results,
ensuring user ownership and proper serialization of complex nested structures.
"""
import logging
from datetime import datetime
from typing import Optional

from fastapi import HTTPException, status

from ..schemas.case_analysis import CaseAnalysisResult, CaseAnalysisResponse
from ..utils.config import settings
from ..utils.supabase import get_supabase_client

logger = logging.getLogger("scamshield.case_analysis.persistence")


class CaseAnalysisPersistenceService:
    """
    Persists and retrieves validated, user-scoped case analysis results.
    
    Unlike single-evidence analysis, case analysis results contain:
    - Cross-evidence relationships
    - Unified timeline across all evidence
    - Provenance tracking (which evidence supports each finding)
    """

    async def save(
        self,
        result: CaseAnalysisResult,
        user_id: str,
        access_token: str,
    ) -> CaseAnalysisResponse:
        """
        Save a case analysis result to the database.
        
        Args:
            result: The validated case analysis result from Gemini
            user_id: The authenticated user's ID (must own the case)
            access_token: User's access token for RLS
            
        Returns:
            CaseAnalysisResponse with database ID and timestamps
            
        Raises:
            HTTPException: If database operation fails or user doesn't own the case
        """
        if not settings.is_supabase_configured:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Supabase is not configured on the server.",
            )

        # Prepare payload for database insertion
        # Complex nested objects are serialized to JSONB
        payload = {
            "case_id": result.case_id,
            "user_id": user_id,
            "summary": result.summary,
            "scam_type": result.scam_type,
            "confidence": float(result.confidence),
            "financial_loss": (
                result.financial_loss.model_dump(mode="json")
                if result.financial_loss
                else None
            ),
            "entities": [entity.model_dump(mode="json") for entity in result.entities],
            "timeline": [event.model_dump(mode="json") for event in result.timeline],
            "key_findings": [finding.model_dump(mode="json") for finding in result.key_findings],
            "evidence_correlations": [
                corr.model_dump(mode="json") for corr in result.evidence_correlations
            ],
            "suspicious_indicators": [
                indicator.model_dump(mode="json") for indicator in result.suspicious_indicators
            ],
            "recommendations": result.recommendations,
            "provider": result.provider,
            "evidence_analyzed": result.evidence_analyzed,
            "evidence_failed": result.evidence_failed,
            "analyzed_at": (result.analyzed_at or datetime.utcnow()).isoformat(),
        }

        try:
            client = get_supabase_client(access_token)
            response = (
                client.table("case_analysis_results")
                .insert(payload)
                .execute()
            )
        except Exception as exc:
            logger.error(
                "Failed to save case analysis for case %s: %s",
                result.case_id,
                exc,
                exc_info=True,
            )
            # Check if it's an ownership/RLS violation
            error_str = str(exc).lower()
            if "policy" in error_str or "permission" in error_str or "denied" in error_str:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Access denied. You do not own this case.",
                ) from exc
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to save case analysis result.",
            ) from exc

        # Extract the inserted record
        rows = response.data or []
        if not rows:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Case analysis was not saved (no data returned).",
            )

        row = rows[0]
        
        logger.info(
            "Case analysis saved: case_id=%s analysis_id=%s user_id=%s scam_type=%s",
            result.case_id,
            row.get("id"),
            user_id,
            result.scam_type,
        )

        return CaseAnalysisResponse(
            id=row.get("id"),
            case_id=result.case_id,
            user_id=user_id,
            analysis=result,
            created_at=row.get("created_at"),
        )

    async def get_latest(
        self,
        case_id: str,
        user_id: str,
        access_token: str,
    ) -> CaseAnalysisResponse:
        """
        Retrieve the most recent case analysis result for a case.
        
        Args:
            case_id: The case UUID
            user_id: The authenticated user's ID (must own the case)
            access_token: User's access token for RLS
            
        Returns:
            CaseAnalysisResponse with the latest analysis
            
        Raises:
            HTTPException: If no analysis found or access denied
        """
        if not settings.is_supabase_configured:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Supabase is not configured on the server.",
            )

        try:
            client = get_supabase_client(access_token)
            response = (
                client.table("case_analysis_results")
                .select("*")
                .eq("case_id", case_id)
                .eq("user_id", user_id)
                .order("analyzed_at", desc=True)
                .limit(1)
                .execute()
            )
        except Exception as exc:
            logger.error(
                "Failed to retrieve case analysis for case %s: %s",
                case_id,
                exc,
                exc_info=True,
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to retrieve case analysis result.",
            ) from exc

        rows = response.data or []
        if not rows:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No case analysis found for this case.",
            )

        row = rows[0]

        # Reconstruct the CaseAnalysisResult from database JSONB fields
        try:
            analysis = CaseAnalysisResult(
                case_id=str(row["case_id"]),
                summary=row["summary"],
                scam_type=row["scam_type"],
                confidence=float(row["confidence"]),
                financial_loss=row.get("financial_loss"),
                entities=row.get("entities") or [],
                timeline=row.get("timeline") or [],
                key_findings=row.get("key_findings") or [],
                evidence_correlations=row.get("evidence_correlations") or [],
                suspicious_indicators=row.get("suspicious_indicators") or [],
                recommendations=row.get("recommendations") or [],
                provider=row.get("provider", "gemini"),
                evidence_analyzed=row.get("evidence_analyzed", 0),
                evidence_failed=row.get("evidence_failed", 0),
                analyzed_at=row.get("analyzed_at"),
            )
        except Exception as exc:
            logger.error(
                "Failed to parse case analysis from database: case_id=%s error=%s",
                case_id,
                exc,
                exc_info=True,
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to parse stored case analysis result.",
            ) from exc

        return CaseAnalysisResponse(
            id=row.get("id"),
            case_id=str(row["case_id"]),
            user_id=str(row["user_id"]),
            analysis=analysis,
            created_at=row.get("created_at"),
        )

    async def list_by_case(
        self,
        case_id: str,
        user_id: str,
        access_token: str,
        limit: int = 10,
    ) -> list[CaseAnalysisResponse]:
        """
        Retrieve all case analysis results for a case (most recent first).
        
        Useful for tracking analysis history over time as evidence is added.
        
        Args:
            case_id: The case UUID
            user_id: The authenticated user's ID (must own the case)
            access_token: User's access token for RLS
            limit: Maximum number of results to return
            
        Returns:
            List of CaseAnalysisResponse objects, ordered by analyzed_at DESC
            
        Raises:
            HTTPException: If query fails or access denied
        """
        if not settings.is_supabase_configured:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Supabase is not configured on the server.",
            )

        try:
            client = get_supabase_client(access_token)
            response = (
                client.table("case_analysis_results")
                .select("*")
                .eq("case_id", case_id)
                .eq("user_id", user_id)
                .order("analyzed_at", desc=True)
                .limit(limit)
                .execute()
            )
        except Exception as exc:
            logger.error(
                "Failed to list case analyses for case %s: %s",
                case_id,
                exc,
                exc_info=True,
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to retrieve case analysis history.",
            ) from exc

        rows = response.data or []
        results = []

        for row in rows:
            try:
                analysis = CaseAnalysisResult(
                    case_id=str(row["case_id"]),
                    summary=row["summary"],
                    scam_type=row["scam_type"],
                    confidence=float(row["confidence"]),
                    financial_loss=row.get("financial_loss"),
                    entities=row.get("entities") or [],
                    timeline=row.get("timeline") or [],
                    key_findings=row.get("key_findings") or [],
                    evidence_correlations=row.get("evidence_correlations") or [],
                    suspicious_indicators=row.get("suspicious_indicators") or [],
                    recommendations=row.get("recommendations") or [],
                    provider=row.get("provider", "gemini"),
                    evidence_analyzed=row.get("evidence_analyzed", 0),
                    evidence_failed=row.get("evidence_failed", 0),
                    analyzed_at=row.get("analyzed_at"),
                )

                results.append(
                    CaseAnalysisResponse(
                        id=row.get("id"),
                        case_id=str(row["case_id"]),
                        user_id=str(row["user_id"]),
                        analysis=analysis,
                        created_at=row.get("created_at"),
                    )
                )
            except Exception as exc:
                logger.warning(
                    "Failed to parse case analysis record %s: %s",
                    row.get("id"),
                    exc,
                )
                # Skip invalid records but continue processing others
                continue

        return results
