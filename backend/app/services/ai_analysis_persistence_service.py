import logging
from datetime import datetime
from typing import Any, Dict, Optional

from fastapi import HTTPException, status

from ..schemas.ai_analysis import AIAnalysisResult
from ..utils.config import settings
from ..utils.supabase import get_supabase_client

logger = logging.getLogger("scamshield.ai.persistence")


class AIAnalysisPersistenceService:
    """Persists and retrieves validated, user-scoped Gemini analysis results."""

    async def save(self, result: AIAnalysisResult, user_id: str, access_token: str) -> AIAnalysisResult:
        if not settings.is_supabase_configured:
            raise HTTPException(status_code=500, detail="Supabase is not configured on the server.")
        payload = {
            "evidence_id": result.evidence_id,
            "user_id": user_id,
            "summary": result.summary,
            "entities": [item.model_dump(mode="json") for item in result.entities],
            "events": [item.model_dump(mode="json") for item in result.events],
            "scam_indicators": [item.model_dump(mode="json") for item in result.scam_indicators],
            "risk_level": result.risk_level,
            "confidence": result.confidence,
            "provider": result.provider,
            "analyzed_at": (result.analyzed_at or datetime.utcnow()).isoformat(),
        }
        try:
            response = get_supabase_client(access_token).table("ai_analysis_results").insert(payload).execute()
        except Exception as exc:
            logger.error("Failed to save AI analysis for evidence %s: %s", result.evidence_id, exc, exc_info=True)
            raise HTTPException(status_code=500, detail="Failed to save AI analysis result.") from exc
        row = (response.data or [{}])[0]
        result.analyzed_at = row.get("analyzed_at") or result.analyzed_at
        return result

    async def get_latest(self, evidence_id: str, user_id: str, access_token: str) -> AIAnalysisResult:
        try:
            response = (
                get_supabase_client(access_token).table("ai_analysis_results")
                .select("*").eq("evidence_id", evidence_id).eq("user_id", user_id)
                .order("analyzed_at", desc=True).limit(1).execute()
            )
        except Exception as exc:
            logger.error("Failed to retrieve AI analysis for evidence %s: %s", evidence_id, exc, exc_info=True)
            raise HTTPException(status_code=500, detail="Failed to retrieve AI analysis result.") from exc
        rows = response.data or []
        if not rows:
            raise HTTPException(status_code=404, detail="No AI analysis found for this evidence item.")
        row = rows[0]
        return AIAnalysisResult(
            evidence_id=str(row["evidence_id"]), summary=row["summary"], entities=row.get("entities") or [],
            events=row.get("events") or [], scam_indicators=row.get("scam_indicators") or [],
            risk_level=row["risk_level"], confidence=row["confidence"], provider=row.get("provider", "gemini"),
            analyzed_at=row.get("analyzed_at"),
        )
