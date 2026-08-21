import asyncio
from datetime import datetime

import pytest
from fastapi import HTTPException

from app.schemas.ai_analysis import (
    AIAnalysisInput,
    AIAnalysisResult,
    AIEntity,
    AIEvent,
    ScamIndicator,
)
from app.schemas.evidence_processing import EvidenceProcessingResult
from app.services.ai_analysis_service import AIAnalysisService
from app.services.anthropic_ai_service import AnthropicAIService
from app.services.gemini_ai_service import GeminiAIService


class FakeAIAnalysisService(AIAnalysisService):
    async def analyze(self, evidence: AIAnalysisInput) -> AIAnalysisResult:
        return AIAnalysisResult(
            evidence_id=evidence.evidence_id,
            summary="The evidence contains a suspicious payment request.",
            entities=[AIEntity(name="example@example.com", entity_type="email", confidence=0.98)],
            events=[AIEvent(description="Payment was requested", evidence_reference=evidence.filename)],
            scam_indicators=[
                ScamIndicator(
                    indicator="Urgent payment request",
                    description="The message pressures the recipient to pay quickly.",
                    severity="high",
                    confidence=0.91,
                    evidence_reference=evidence.filename,
                )
            ],
            risk_level="high",
            confidence=0.91,
            analyzed_at=datetime.utcnow(),
            provider="fake",
        )


def _processing_result() -> EvidenceProcessingResult:
    return EvidenceProcessingResult(
        evidence_id="evidence-1",
        filename="message.txt",
        file_type="txt",
        extracted_text="Send payment urgently.",
        extraction_method="text_decode",
        extraction_status="success",
        normalized_metadata={"char_count": 23},
    )


def test_input_contract_is_created_from_processing_result():
    result = _processing_result()
    analysis_input = AIAnalysisInput.from_processing_result(result)

    assert analysis_input.evidence_id == "evidence-1"
    assert analysis_input.extracted_text == "Send payment urgently."
    assert analysis_input.normalized_metadata == {"char_count": 23}


def test_fake_provider_returns_structured_analysis_without_network():
    service = FakeAIAnalysisService()
    analysis_input = AIAnalysisInput.from_processing_result(_processing_result())

    result = asyncio.run(service.analyze(analysis_input))

    assert result.provider == "fake"
    assert result.risk_level == "high"
    assert result.entities[0].entity_type == "email"
    assert result.scam_indicators[0].severity == "high"


def test_anthropic_adapter_reads_configuration_without_calling_api(monkeypatch):
    monkeypatch.setattr("app.services.anthropic_ai_service.settings.ANTHROPIC_API_KEY", "test-key")
    service = AnthropicAIService()

    assert service.api_key == "test-key"
    assert service.is_configured is True
    with pytest.raises(HTTPException) as error:
        asyncio.run(service.analyze(AIAnalysisInput.from_processing_result(_processing_result())))

    assert error.value.status_code == 501
    assert "No external request was made" in str(error.value.detail)


def test_analysis_schema_rejects_invalid_confidence():
    with pytest.raises(ValueError):
        AIAnalysisResult(
            evidence_id="evidence-1",
            summary="Invalid result",
            risk_level="low",
            confidence=1.5,
        )


class _FakeGeminiResponse:
    text = '{"evidence_id":"evidence-1","summary":"Fact-based summary","entities":[],"events":[],"scam_indicators":[],"risk_level":"low","confidence":0.8}'


class _FakeGeminiModels:
    async def generate_content(self, **kwargs):
        assert kwargs["config"].response_mime_type == "application/json"
        assert kwargs["config"].response_schema is AIAnalysisResult
        assert "Send payment urgently." in kwargs["contents"]
        return _FakeGeminiResponse()


class _FakeGeminiClient:
    class _Async:
        models = _FakeGeminiModels()

    aio = _Async()


def test_gemini_provider_uses_extracted_text_and_validates_response():
    service = GeminiAIService(api_key="test-key", client=_FakeGeminiClient())
    result = asyncio.run(service.analyze(AIAnalysisInput.from_processing_result(_processing_result())))

    assert result.provider == "gemini"
    assert result.evidence_id == "evidence-1"
    assert result.confidence == 0.8


def test_gemini_provider_rejects_missing_extracted_text():
    service = GeminiAIService(api_key="test-key", client=_FakeGeminiClient())
    empty = _processing_result().model_copy(update={"extracted_text": ""})

    with pytest.raises(HTTPException) as error:
        asyncio.run(service.analyze(AIAnalysisInput.from_processing_result(empty)))

    assert error.value.status_code == 422


def test_gemini_provider_maps_malformed_response():
    class MalformedClient(_FakeGeminiClient):
        class _Async:
            class _Models:
                async def generate_content(self, **kwargs):
                    class Response:
                        text = "not-json"
                    return Response()
            models = _Models()
        aio = _Async()

    service = GeminiAIService(api_key="test-key", client=MalformedClient())
    with pytest.raises(HTTPException) as error:
        asyncio.run(service.analyze(AIAnalysisInput.from_processing_result(_processing_result())))

    assert error.value.status_code == 502
