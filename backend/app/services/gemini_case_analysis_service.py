"""
Gemini AI service for comprehensive case-level analysis.

This service analyzes ALL evidence belonging to a case together,
identifying cross-evidence relationships, timelines, and patterns.
"""
import json
import logging
import re
from datetime import datetime
from typing import Any, Optional

from fastapi import HTTPException, status

from ..schemas.case_analysis import CaseAnalysisInput, CaseAnalysisResult
from ..utils.config import settings

logger = logging.getLogger("scamshield.ai.case_analysis")


class GeminiCaseAnalysisService:
    """
    Google Gemini provider for comprehensive case-level analysis.
    
    Unlike single-evidence analysis, this service:
    - Analyzes multiple evidence files together
    - Identifies relationships BETWEEN evidence items
    - Builds a unified timeline across all evidence
    - Tracks provenance (which evidence supports each finding)
    """

    provider_name = "gemini"

    def __init__(self, api_key: Optional[str] = None, client: Any = None):
        self.api_key = api_key if api_key is not None else settings.GEMINI_API_KEY
        self.model = settings.GEMINI_MODEL
        self._client = client
        logger.info(
            "Gemini case analysis configuration: api_key_configured=%s model=%s client_injected=%s",
            bool(self.api_key),
            self.model,
            client is not None,
        )

    def _safe_error_message(self, exc: Exception) -> str:
        """Redact sensitive information from error messages."""
        message = str(exc)
        if self.api_key:
            message = message.replace(self.api_key, "[REDACTED_API_KEY]")
        message = re.sub(r"(?i)(authorization\s*[:=]\s*)([^,\s]+)", r"\1[REDACTED]", message)
        message = re.sub(r"(?i)(api[_ -]?key\s*[:=]\s*)([^,\s]+)", r"\1[REDACTED]", message)
        message = re.sub(r"\beyJ[a-zA-Z0-9_-]+\.[a-zA-Z0-9_-]+\.[a-zA-Z0-9_-]+\b", "[REDACTED_TOKEN]", message)
        return message[:1000]

    def _get_client(self) -> Any:
        """Initialize Gemini client on first use."""
        if self._client is None:
            if not self.api_key:
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail="Gemini AI is not configured on the server.",
                )
            try:
                from google import genai
                self._client = genai.Client(api_key=self.api_key)
                logger.info("Gemini case analysis client initialized successfully: model=%s", self.model)
            except Exception as exc:
                logger.error(
                    "Gemini case analysis client initialization failed: exception_type=%s message=%s",
                    type(exc).__name__,
                    self._safe_error_message(exc),
                )
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail="Gemini AI client could not be initialized.",
                ) from exc
        return self._client

    @staticmethod
    def _build_evidence_summary(evidence_items: list) -> str:
        """Build a formatted summary of all evidence for the prompt."""
        lines = []
        for idx, item in enumerate(evidence_items, 1):
            lines.append(f"\n{'='*80}")
            lines.append(f"EVIDENCE FILE #{idx}: {item['filename']}")
            lines.append(f"{'='*80}")
            lines.append(f"Evidence ID: {item['evidence_id']}")
            lines.append(f"File Type: {item['file_type']}")
            lines.append(f"Extraction Method: {item['extraction_method']}")
            lines.append(f"Extraction Status: {item['extraction_status']}")
            
            if item.get('normalized_metadata'):
                lines.append(f"Metadata: {json.dumps(item['normalized_metadata'], default=str)}")
            
            if item['extraction_status'] == 'success' and item.get('extracted_text'):
                lines.append(f"\nExtracted Content:")
                lines.append("-" * 80)
                lines.append(item['extracted_text'])
                lines.append("-" * 80)
            elif item.get('error_message'):
                lines.append(f"\nExtraction Failed: {item['error_message']}")
                lines.append("Note: This evidence could not be processed. Indicate this limitation in your analysis.")
            else:
                lines.append("\nNo text content available for this evidence.")
        
        return "\n".join(lines)

    @staticmethod
    def _prompt(case_input: CaseAnalysisInput) -> str:
        """
        Build comprehensive prompt for case-level analysis.
        
        This prompt explicitly instructs Gemini to:
        - Analyze relationships BETWEEN evidence files
        - Build a unified timeline
        - Track which evidence supports each finding
        - Distinguish facts from inferences
        """
        evidence_summary = GeminiCaseAnalysisService._build_evidence_summary(
            case_input.evidence_items
        )
        
        return f"""You are a fraud investigation analyst conducting a comprehensive case-level analysis.

You are analyzing ALL evidence belonging to a single fraud investigation case.
Your task is to identify patterns, relationships, and timelines ACROSS multiple evidence files.

CASE INFORMATION:
Case ID: {case_input.case_id}
Case Title: {case_input.case_title}
Case Description: {case_input.case_description or "Not provided"}

EVIDENCE SUMMARY:
- Total evidence files: {case_input.total_evidence_count}
- Successfully processed: {case_input.successful_extractions}
- Failed to process: {case_input.failed_extractions}

CRITICAL INSTRUCTIONS:

1. CROSS-EVIDENCE ANALYSIS:
   - Look for the SAME entities (people, phone numbers, emails, URLs, accounts) appearing in MULTIPLE evidence files
   - Identify timeline relationships between events in different files
   - Find corroborating or contradicting information across files
   - Detect patterns that only emerge when viewing all evidence together

2. PROVENANCE TRACKING (MANDATORY):
   - For EVERY entity, event, finding, or indicator you report, you MUST specify which evidence file(s) support it
   - Use the exact filename (e.g., "scam_chat.pdf", "transaction.txt") in the supporting_evidence field
   - If an entity appears in multiple files, list ALL files where it appears
   - This is critical for generating police-ready reports

3. DISTINGUISH FACTS FROM INFERENCE:
   - Directly observed facts: "Email scammer@example.com appears in files A and B"
   - Reasonable inference: "The same phone number in both files suggests coordination"
   - Uncertain conclusion: "This may indicate..."
   - NEVER invent facts, entities, amounts, or dates not present in the evidence

4. FINANCIAL LOSS:
   - Extract monetary amounts with currency
   - Track which evidence documents the loss
   - If multiple amounts appear, indicate the relationship (same transaction mentioned twice vs multiple losses)
   - Set confidence based on clarity of evidence

5. TIMELINE CONSTRUCTION:
   - Extract dates/timestamps from all evidence
   - Order events chronologically
   - Identify gaps or inconsistencies
   - Clearly indicate which evidence documents each event

6. SCAM TYPE CLASSIFICATION:
   Choose the most specific classification from: phishing, investment_fraud, romance_scam, 
   tech_support_scam, impersonation, payment_fraud, loan_scam, job_scam, lottery_scam, 
   extortion, identity_theft, cryptocurrency_scam, other, unknown

7. EVIDENCE CORRELATIONS:
   - Report relationships that span at least 2 evidence files
   - Types: shared_entity, timeline_match, contradiction, corroboration, pattern
   - Example: "Same phone number +91-XXXXXXXXXX appears in evidence files A, B, and C"

8. HANDLING FAILED EXTRACTIONS:
   - If some evidence failed to process, acknowledge this limitation
   - Indicate that the analysis is partial
   - Do NOT silently ignore unavailable evidence

9. CONFIDENCE SCORES:
   - Use 0.0 to 1.0 scale
   - Base confidence on evidence clarity and corroboration
   - Lower confidence for inferences, higher for directly observed facts

10. EMPTY ARRAYS:
    - If no entities/events/findings of a certain type exist, return empty array []
    - Do NOT invent data to fill fields

EVIDENCE FILES:
{evidence_summary}

Now analyze this case comprehensively. Return a structured JSON response matching the CaseAnalysisResult schema.
Focus on relationships BETWEEN evidence files and ensure every finding includes supporting_evidence filenames."""

    @staticmethod
    def _parse_response(response: Any, case_id: str) -> CaseAnalysisResult:
        """Parse and validate Gemini response into CaseAnalysisResult."""
        parsed = getattr(response, "parsed", None)
        if isinstance(parsed, CaseAnalysisResult):
            result = parsed
        else:
            raw_text = getattr(response, "text", None)
            if not raw_text:
                raise ValueError("Gemini returned an empty response.")
            try:
                payload = json.loads(raw_text)
            except (TypeError, json.JSONDecodeError) as exc:
                raise ValueError("Gemini returned malformed JSON.") from exc
            result = CaseAnalysisResult.model_validate(payload)

        # Ensure case_id matches and metadata is set
        if result.case_id != case_id:
            result.case_id = case_id
        result.provider = "gemini"
        result.analyzed_at = result.analyzed_at or datetime.utcnow()
        return result

    async def analyze_case(self, case_input: CaseAnalysisInput) -> CaseAnalysisResult:
        """
        Perform comprehensive case-level analysis on all evidence.
        
        Args:
            case_input: Aggregated evidence processing results for the case
            
        Returns:
            CaseAnalysisResult with cross-evidence relationships and provenance
            
        Raises:
            HTTPException: If analysis fails or evidence is insufficient
        """
        logger.info(
            "Gemini case analysis starting: case_id=%s total_evidence=%s successful=%s failed=%s",
            case_input.case_id,
            case_input.total_evidence_count,
            case_input.successful_extractions,
            case_input.failed_extractions,
        )

        # Validate we have at least one successfully processed evidence
        if case_input.successful_extractions == 0:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="No successfully processed evidence available for case analysis. Process at least one evidence file first.",
            )

        # Validate at least some evidence has text content
        has_text = any(
            item.get('extracted_text', '').strip()
            for item in case_input.evidence_items
            if item.get('extraction_status') == 'success'
        )
        
        if not has_text:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="No text content available in successfully processed evidence.",
            )

        try:
            from google.genai import types

            logger.info(
                "Gemini case analysis request: model=%s evidence_files=%s",
                self.model,
                [item['filename'] for item in case_input.evidence_items]
            )
            
            response = await self._get_client().aio.models.generate_content(
                model=self.model,
                contents=self._prompt(case_input),
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=CaseAnalysisResult,
                    temperature=0.1,
                ),
            )
            
            result = self._parse_response(response, case_input.case_id)
            
            # Set evidence counts
            result.evidence_analyzed = case_input.successful_extractions
            result.evidence_failed = case_input.failed_extractions
            
            logger.info(
                "Gemini case analysis completed: case_id=%s scam_type=%s confidence=%.2f entities=%d correlations=%d",
                result.case_id,
                result.scam_type,
                result.confidence,
                len(result.entities),
                len(result.evidence_correlations),
            )
            
            return result
            
        except HTTPException:
            raise
        except ValueError as exc:
            logger.warning(
                "Gemini case analysis response validation failed: case_id=%s exception_type=%s message=%s",
                case_input.case_id,
                type(exc).__name__,
                self._safe_error_message(exc),
            )
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Gemini returned an invalid case analysis response.",
            ) from exc
        except Exception as exc:
            # Extract the actual missing module name if this is a ModuleNotFoundError
            missing_module = "unknown"
            if isinstance(exc, ModuleNotFoundError):
                missing_module = getattr(exc, 'name', 'unknown')
                logger.error(
                    "ModuleNotFoundError in case analysis: case_id=%s missing_module=%s",
                    case_input.case_id,
                    missing_module,
                    exc_info=True,
                )
            else:
                logger.error(
                    "Gemini case analysis failed: case_id=%s exception_type=%s exception_module=%s message=%s",
                    case_input.case_id,
                    type(exc).__name__,
                    type(exc).__module__,
                    self._safe_error_message(exc),
                    exc_info=True,
                )
            
            error_text = str(exc).lower()
            if "429" in error_text or "rate limit" in error_text or "resource exhausted" in error_text:
                detail = "Gemini rate limit reached. Please retry later."
                code = status.HTTP_429_TOO_MANY_REQUESTS
            elif isinstance(exc, ModuleNotFoundError):
                detail = f"Gemini case analysis request failed: ModuleNotFoundError - missing module: {missing_module}"
                code = status.HTTP_502_BAD_GATEWAY
            else:
                detail = f"Gemini case analysis request failed: {type(exc).__name__}"
                code = status.HTTP_502_BAD_GATEWAY
            raise HTTPException(status_code=code, detail=detail) from exc
