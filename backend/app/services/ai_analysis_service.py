from abc import ABC, abstractmethod

from ..schemas.ai_analysis import AIAnalysisInput, AIAnalysisResult


class AIAnalysisService(ABC):
    """Provider-neutral contract for analyzing extracted evidence."""

    @abstractmethod
    async def analyze(self, evidence: AIAnalysisInput) -> AIAnalysisResult:
        """Analyze one persisted evidence-processing result."""
        raise NotImplementedError
