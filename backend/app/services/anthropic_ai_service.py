from datetime import datetime
from typing import Optional

from fastapi import HTTPException, status

from ..schemas.ai_analysis import AIAnalysisInput, AIAnalysisResult
from ..utils.config import settings
from .ai_analysis_service import AIAnalysisService


class AnthropicAIService(AIAnalysisService):
    """Anthropic adapter placeholder; deliberately performs no external requests."""

    provider_name = "anthropic"

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key if api_key is not None else settings.ANTHROPIC_API_KEY

    async def analyze(self, evidence: AIAnalysisInput) -> AIAnalysisResult:
        """Reserve the provider boundary until the Anthropic integration is enabled."""
        raise HTTPException(
            status_code=status.HTTP_501_NOT_IMPLEMENTED,
            detail="Anthropic AI analysis is not enabled yet. No external request was made.",
        )

    @property
    def is_configured(self) -> bool:
        return bool(self.api_key)
