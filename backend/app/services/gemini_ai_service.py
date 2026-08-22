import json
import logging
import re
from datetime import datetime
from typing import Any, Optional

from fastapi import HTTPException, status

from ..schemas.ai_analysis import AIAnalysisInput, AIAnalysisResult
from ..utils.config import settings
from .ai_analysis_service import AIAnalysisService

logger = logging.getLogger("scamshield.ai.gemini")


class GeminiAIService(AIAnalysisService):
    """Google Gemini provider for structured analysis of extracted evidence text."""

    provider_name = "gemini"

    def __init__(self, api_key: Optional[str] = None, client: Any = None):
        self.api_key = api_key if api_key is not None else settings.GEMINI_API_KEY
        self.model = settings.GEMINI_MODEL
        self._client = client
        logger.info(
            "Gemini configuration: api_key_configured=%s model=%s client_injected=%s",
            bool(self.api_key),
            self.model,
            client is not None,
        )

    def _safe_error_message(self, exc: Exception) -> str:
        message = str(exc)
        if self.api_key:
            message = message.replace(self.api_key, "[REDACTED_API_KEY]")
        message = re.sub(r"(?i)(authorization\s*[:=]\s*)([^,\s]+)", r"\1[REDACTED]", message)
        message = re.sub(r"(?i)(api[_ -]?key\s*[:=]\s*)([^,\s]+)", r"\1[REDACTED]", message)
        message = re.sub(r"\beyJ[a-zA-Z0-9_-]+\.[a-zA-Z0-9_-]+\.[a-zA-Z0-9_-]+\b", "[REDACTED_TOKEN]", message)
        return message[:1000]

    def _get_client(self) -> Any:
        if self._client is None:
            if not self.api_key:
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail="Gemini AI is not configured on the server.",
                )
            try:
                from google import genai
                self._client = genai.Client(api_key=self.api_key)
                logger.info("Gemini client initialized successfully: model=%s", self.model)
            except Exception as exc:
                logger.error(
                    "Gemini client initialization failed: exception_type=%s message=%s",
                    type(exc).__name__,
                    self._safe_error_message(exc),
                )
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail="Gemini AI client could not be initialized.",
                ) from exc
        return self._client

    @staticmethod
    def _prompt(evidence: AIAnalysisInput) -> str:
        return f"""You are a fraud-investigation evidence analyst. Analyze only the extracted text and metadata below.

Return JSON matching the supplied response schema. Identify useful investigation details, including people/names,
phone numbers, email addresses, URLs/domains, monetary amounts, dates/timestamps, payment methods,
transaction/reference IDs, suspicious claims, requests for money or credentials, impersonation indicators,
urgency/threat indicators, other scam indicators, and important events/actions.

Distinguish clearly in your wording between:
- facts explicitly present in the evidence;
- reasonable interpretations supported by those facts;
- uncertain or inferred information.
Never invent facts, entities, dates, amounts, or relationships. Use empty arrays when nothing is present.
Use confidence values from 0 to 1. Set risk_level to low, medium, high, critical, or unknown.

Evidence metadata:
{json.dumps(evidence.normalized_metadata, ensure_ascii=True, default=str)}

Evidence filename: {evidence.filename}
Evidence type: {evidence.file_type}
Extraction method: {evidence.extraction_method}
Extraction status: {evidence.extraction_status}

Extracted evidence text:
---
{evidence.extracted_text}
---"""

    @staticmethod
    def _parse_response(response: Any, evidence_id: str) -> AIAnalysisResult:
        parsed = getattr(response, "parsed", None)
        if isinstance(parsed, AIAnalysisResult):
            result = parsed
        else:
            raw_text = getattr(response, "text", None)
            if not raw_text:
                raise ValueError("Gemini returned an empty response.")
            try:
                payload = json.loads(raw_text)
            except (TypeError, json.JSONDecodeError) as exc:
                raise ValueError("Gemini returned malformed JSON.") from exc
            result = AIAnalysisResult.model_validate(payload)

        if result.evidence_id != evidence_id:
            result.evidence_id = evidence_id
        result.provider = "gemini"
        result.analyzed_at = result.analyzed_at or datetime.utcnow()
        return result

    async def analyze(self, evidence: AIAnalysisInput) -> AIAnalysisResult:
        logger.info(
            "Gemini analysis input: evidence_id=%s extraction_status=%s extraction_method=%s extracted_text_length=%s file_type=%s model=%s",
            evidence.evidence_id,
            evidence.extraction_status,
            evidence.extraction_method,
            len(evidence.extracted_text),
            evidence.file_type,
            self.model,
        )
        if not evidence.extracted_text.strip():
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Evidence has no extracted text to analyze.",
            )
        if evidence.extraction_status != "success":
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Evidence processing did not complete successfully.",
            )

        try:
            from google.genai import types

            logger.info(
                "Gemini request starting: model=%s sdk_method=client.aio.models.generate_content response_format=application/json",
                self.model,
            )
            response = await self._get_client().aio.models.generate_content(
                model=self.model,
                contents=self._prompt(evidence),
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=AIAnalysisResult,
                    temperature=0.1,
                ),
            )
            return self._parse_response(response, evidence.evidence_id)
        except HTTPException:
            raise
        except ValueError as exc:
            logger.warning(
                "Gemini response validation failed: evidence_id=%s exception_type=%s message=%s",
                evidence.evidence_id,
                type(exc).__name__,
                self._safe_error_message(exc),
            )
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Gemini returned an invalid analysis response.",
            ) from exc
        except Exception as exc:
            # Log the full exception with traceback for debugging
            logger.error(
                "Gemini analysis failed: evidence_id=%s exception_type=%s exception_module=%s message=%s",
                evidence.evidence_id,
                type(exc).__name__,
                type(exc).__module__,
                self._safe_error_message(exc),
                exc_info=True,  # This will log the full traceback
            )
            error_text = str(exc).lower()
            if "429" in error_text or "rate limit" in error_text or "resource exhausted" in error_text:
                detail = "Gemini rate limit reached. Please retry later."
                code = status.HTTP_429_TOO_MANY_REQUESTS
            else:
                # Include more context in the error message
                detail = f"Gemini analysis request failed: {type(exc).__name__}"
                code = status.HTTP_502_BAD_GATEWAY
            raise HTTPException(status_code=code, detail=detail) from exc
