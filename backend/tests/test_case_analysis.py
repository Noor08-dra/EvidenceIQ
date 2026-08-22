"""
Comprehensive tests for case-level analysis feature.

Tests cover:
- Schema validation
- Multiple evidence formats
- Cross-evidence analysis
- Ownership enforcement
- Error handling
- Mocked Gemini responses
"""
import asyncio
from datetime import datetime
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from fastapi import HTTPException

from app.schemas.case_analysis import (
    CaseAnalysisInput,
    CaseAnalysisResult,
    CaseEntity,
    CaseEvent,
    EvidenceCorrelation,
    FinancialLoss,
    KeyFinding,
    SuspiciousIndicator,
)
from app.schemas.evidence_processing import EvidenceProcessingResult
from app.services.gemini_case_analysis_service import GeminiCaseAnalysisService


# ==============================================================================
# Schema Tests
# ==============================================================================


def test_gemini_case_analysis_service_imports_successfully():
    """Test that GeminiCaseAnalysisService can be imported and instantiated without ModuleNotFoundError."""
    try:
        from app.services.gemini_case_analysis_service import GeminiCaseAnalysisService
        from app.schemas.case_analysis import CaseAnalysisInput, CaseAnalysisResult
        from google.genai import types
        
        # Instantiate service
        service = GeminiCaseAnalysisService(api_key="test-key")
        
        # Try to create config with schema (this is where ModuleNotFoundError might occur)
        config = types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=CaseAnalysisResult,
            temperature=0.1,
        )
        
        assert service is not None
        assert config is not None
    except ModuleNotFoundError as e:
        pytest.fail(f"ModuleNotFoundError: missing module '{e.name}' - {e}")
    except Exception as e:
        pytest.fail(f"Unexpected error during import test: {type(e).__name__}: {e}")


def test_case_analysis_input_from_processing_results():
    """Test building CaseAnalysisInput from processing results."""
    processing_results = [
        EvidenceProcessingResult(
            evidence_id="evidence-1",
            filename="scam_chat.pdf",
            file_type="pdf",
            extracted_text="Send payment urgently to account 123456.",
            extraction_method="pdf_text_layer",
            extraction_status="success",
            normalized_metadata={"pages": 1, "char_count": 45},
        ),
        EvidenceProcessingResult(
            evidence_id="evidence-2",
            filename="transaction.txt",
            file_type="txt",
            extracted_text="Transaction to account 123456: ₹25,000",
            extraction_method="text_decode",
            extraction_status="success",
            normalized_metadata={"char_count": 40},
        ),
        EvidenceProcessingResult(
            evidence_id="evidence-3",
            filename="corrupted.jpg",
            file_type="jpg",
            extracted_text="",
            extraction_method="ocr",
            extraction_status="failed",
            normalized_metadata={},
            error_message="OCR failed: corrupted image",
        ),
    ]

    case_input = CaseAnalysisInput.from_case_and_processing_results(
        case_id="case-123",
        case_title="Investment Scam",
        case_description="Victim lost money in fake investment scheme",
        processing_results=processing_results,
    )

    assert case_input.case_id == "case-123"
    assert case_input.case_title == "Investment Scam"
    assert case_input.total_evidence_count == 3
    assert case_input.successful_extractions == 2
    assert case_input.failed_extractions == 1
    assert len(case_input.evidence_items) == 3

    # Verify evidence items structure
    assert case_input.evidence_items[0]["filename"] == "scam_chat.pdf"
    assert case_input.evidence_items[0]["extraction_status"] == "success"
    assert "account 123456" in case_input.evidence_items[0]["extracted_text"]

    assert case_input.evidence_items[2]["extraction_status"] == "failed"
    assert case_input.evidence_items[2]["error_message"] == "OCR failed: corrupted image"


def test_case_entity_with_provenance():
    """Test CaseEntity schema includes supporting evidence."""
    entity = CaseEntity(
        name="scammer@example.com",
        entity_type="email",
        confidence=0.95,
        context="Email address used for communication",
        supporting_evidence=["chat.pdf", "email.txt"],
    )

    assert entity.name == "scammer@example.com"
    assert entity.entity_type == "email"
    assert len(entity.supporting_evidence) == 2
    assert "chat.pdf" in entity.supporting_evidence


def test_evidence_correlation_requires_multiple_files():
    """Test EvidenceCorrelation requires at least 2 evidence files."""
    # Valid: 2 files
    correlation = EvidenceCorrelation(
        correlation_type="shared_entity",
        description="Same phone number appears in both files",
        evidence_files=["file1.pdf", "file2.txt"],
        confidence=0.9,
    )
    assert len(correlation.evidence_files) == 2

    # Invalid: 1 file should fail validation
    with pytest.raises(ValueError):
        EvidenceCorrelation(
            correlation_type="shared_entity",
            description="Invalid correlation",
            evidence_files=["only_one_file.pdf"],
            confidence=0.9,
        )


def test_financial_loss_with_provenance():
    """Test FinancialLoss includes supporting evidence."""
    loss = FinancialLoss(
        amount=25000.0,
        currency="INR",
        description="Payment made to scammer's account",
        confidence=0.95,
        supporting_evidence=["transaction.txt", "bank_statement.pdf"],
    )

    assert loss.amount == 25000.0
    assert loss.currency == "INR"
    assert len(loss.supporting_evidence) == 2


def test_case_analysis_result_schema():
    """Test complete CaseAnalysisResult schema."""
    result = CaseAnalysisResult(
        case_id="case-123",
        summary="Victim was targeted in investment fraud scheme",
        scam_type="investment_fraud",
        confidence=0.92,
        financial_loss=FinancialLoss(
            amount=50000.0,
            currency="INR",
            description="Total loss across two transactions",
            confidence=0.95,
            supporting_evidence=["transaction1.txt", "transaction2.txt"],
        ),
        entities=[
            CaseEntity(
                name="+91-9876543210",
                entity_type="phone",
                confidence=0.98,
                supporting_evidence=["chat.pdf", "sms.txt"],
            )
        ],
        timeline=[
            CaseEvent(
                description="Initial contact via phone",
                event_type="communication",
                timestamp=datetime(2024, 1, 15, 10, 30),
                actors=["Scammer"],
                supporting_evidence=["chat.pdf"],
            )
        ],
        key_findings=[
            KeyFinding(
                finding="Same account number appears in multiple communications",
                importance="critical",
                confidence=0.95,
                supporting_evidence=["chat.pdf", "email.txt"],
            )
        ],
        evidence_correlations=[
            EvidenceCorrelation(
                correlation_type="shared_entity",
                description="Phone number +91-9876543210 appears in both chat and SMS",
                evidence_files=["chat.pdf", "sms.txt"],
                confidence=0.98,
            )
        ],
        suspicious_indicators=[
            SuspiciousIndicator(
                indicator="Urgency tactics",
                description="Multiple messages pressuring immediate payment",
                severity="high",
                confidence=0.9,
                supporting_evidence=["chat.pdf"],
            )
        ],
        recommendations=["File police complaint", "Contact bank to freeze account"],
        provider="gemini",
        evidence_analyzed=3,
        evidence_failed=1,
    )

    assert result.scam_type == "investment_fraud"
    assert result.confidence == 0.92
    assert result.financial_loss.amount == 50000.0
    assert len(result.entities) == 1
    assert len(result.timeline) == 1
    assert len(result.key_findings) == 1
    assert len(result.evidence_correlations) == 1
    assert len(result.suspicious_indicators) == 1
    assert len(result.recommendations) == 2


# ==============================================================================
# Service Tests with Mocked Gemini
# ==============================================================================


class _FakeGeminiCaseResponse:
    """Mock Gemini response for case analysis."""

    text = """{
        "case_id": "case-123",
        "summary": "The victim was targeted in a sophisticated investment fraud scheme. The scammer used multiple communication channels and provided fake account details.",
        "scam_type": "investment_fraud",
        "confidence": 0.92,
        "financial_loss": {
            "amount": 25000.0,
            "currency": "INR",
            "description": "Payment made to fraudulent account 123456",
            "confidence": 0.95,
            "supporting_evidence": ["scam_chat.pdf", "transaction.txt"]
        },
        "entities": [
            {
                "name": "account 123456",
                "entity_type": "account",
                "confidence": 0.98,
                "context": "Fraudulent account mentioned in multiple evidence files",
                "supporting_evidence": ["scam_chat.pdf", "transaction.txt"]
            }
        ],
        "timeline": [
            {
                "description": "Scammer requests urgent payment",
                "event_type": "communication",
                "actors": ["Scammer"],
                "supporting_evidence": ["scam_chat.pdf"]
            }
        ],
        "key_findings": [
            {
                "finding": "Same account number 123456 appears in both chat and transaction records",
                "importance": "critical",
                "confidence": 0.95,
                "supporting_evidence": ["scam_chat.pdf", "transaction.txt"]
            }
        ],
        "evidence_correlations": [
            {
                "correlation_type": "shared_entity",
                "description": "Account number 123456 appears in both scam_chat.pdf and transaction.txt",
                "evidence_files": ["scam_chat.pdf", "transaction.txt"],
                "confidence": 0.98
            }
        ],
        "suspicious_indicators": [
            {
                "indicator": "Urgency tactics",
                "description": "Messages pressuring immediate payment",
                "severity": "high",
                "confidence": 0.9,
                "supporting_evidence": ["scam_chat.pdf"]
            }
        ],
        "recommendations": [
            "File police complaint immediately",
            "Contact bank to freeze fraudulent account",
            "Report to cybercrime portal"
        ],
        "evidence_analyzed": 2,
        "evidence_failed": 0
    }"""


class _FakeGeminiCaseModels:
    async def generate_content(self, **kwargs):
        # Verify the prompt includes multiple evidence files
        assert "EVIDENCE FILE #1" in kwargs["contents"]
        assert "CROSS-EVIDENCE ANALYSIS" in kwargs["contents"]
        return _FakeGeminiCaseResponse()


class _FakeGeminiCaseClient:
    class _Async:
        models = _FakeGeminiCaseModels()

    aio = _Async()


def test_gemini_case_analysis_service_with_multiple_evidence():
    """Test Gemini case analysis service with multiple evidence files."""
    service = GeminiCaseAnalysisService(
        api_key="test-key", client=_FakeGeminiCaseClient()
    )

    processing_results = [
        EvidenceProcessingResult(
            evidence_id="evidence-1",
            filename="scam_chat.pdf",
            file_type="pdf",
            extracted_text="Send payment urgently to account 123456.",
            extraction_method="pdf_text_layer",
            extraction_status="success",
            normalized_metadata={"pages": 1},
        ),
        EvidenceProcessingResult(
            evidence_id="evidence-2",
            filename="transaction.txt",
            file_type="txt",
            extracted_text="Transaction to account 123456: ₹25,000",
            extraction_method="text_decode",
            extraction_status="success",
            normalized_metadata={"char_count": 40},
        ),
    ]

    case_input = CaseAnalysisInput.from_case_and_processing_results(
        case_id="case-123",
        case_title="Investment Scam",
        case_description="Test case",
        processing_results=processing_results,
    )

    result = asyncio.run(service.analyze_case(case_input))

    assert result.case_id == "case-123"
    assert result.scam_type == "investment_fraud"
    assert result.confidence == 0.92
    assert result.provider == "gemini"
    assert result.evidence_analyzed == 2

    # Verify cross-evidence correlation was identified
    assert len(result.evidence_correlations) > 0
    correlation = result.evidence_correlations[0]
    assert len(correlation.evidence_files) >= 2
    assert "scam_chat.pdf" in correlation.evidence_files
    assert "transaction.txt" in correlation.evidence_files

    # Verify provenance tracking
    assert len(result.entities) > 0
    entity = result.entities[0]
    assert len(entity.supporting_evidence) >= 2


def test_gemini_case_analysis_rejects_no_successful_evidence():
    """Test case analysis rejects cases with no successfully processed evidence."""
    service = GeminiCaseAnalysisService(
        api_key="test-key", client=_FakeGeminiCaseClient()
    )

    # All evidence failed processing
    processing_results = [
        EvidenceProcessingResult(
            evidence_id="evidence-1",
            filename="corrupted.pdf",
            file_type="pdf",
            extracted_text="",
            extraction_method="pdf_text_layer",
            extraction_status="failed",
            normalized_metadata={},
            error_message="Corrupted file",
        ),
    ]

    case_input = CaseAnalysisInput.from_case_and_processing_results(
        case_id="case-123",
        case_title="Test Case",
        case_description=None,
        processing_results=processing_results,
    )

    with pytest.raises(HTTPException) as exc_info:
        asyncio.run(service.analyze_case(case_input))

    assert exc_info.value.status_code == 422
    assert "No successfully processed evidence" in exc_info.value.detail


def test_gemini_case_analysis_rejects_no_text_content():
    """Test case analysis rejects cases where successful evidence has no text."""
    service = GeminiCaseAnalysisService(
        api_key="test-key", client=_FakeGeminiCaseClient()
    )

    # Evidence marked as success but has no text
    processing_results = [
        EvidenceProcessingResult(
            evidence_id="evidence-1",
            filename="empty.txt",
            file_type="txt",
            extracted_text="   ",  # Only whitespace
            extraction_method="text_decode",
            extraction_status="success",
            normalized_metadata={},
        ),
    ]

    case_input = CaseAnalysisInput.from_case_and_processing_results(
        case_id="case-123",
        case_title="Test Case",
        case_description=None,
        processing_results=processing_results,
    )

    with pytest.raises(HTTPException) as exc_info:
        asyncio.run(service.analyze_case(case_input))

    assert exc_info.value.status_code == 422
    assert "No text content available" in exc_info.value.detail


def test_gemini_case_analysis_handles_mixed_success_and_failure():
    """Test case analysis handles mixture of successful and failed evidence."""
    service = GeminiCaseAnalysisService(
        api_key="test-key", client=_FakeGeminiCaseClient()
    )

    processing_results = [
        EvidenceProcessingResult(
            evidence_id="evidence-1",
            filename="valid.txt",
            file_type="txt",
            extracted_text="Valid evidence content",
            extraction_method="text_decode",
            extraction_status="success",
            normalized_metadata={},
        ),
        EvidenceProcessingResult(
            evidence_id="evidence-2",
            filename="failed.pdf",
            file_type="pdf",
            extracted_text="",
            extraction_method="pdf_text_layer",
            extraction_status="failed",
            normalized_metadata={},
            error_message="Corrupted PDF",
        ),
    ]

    case_input = CaseAnalysisInput.from_case_and_processing_results(
        case_id="case-123",
        case_title="Mixed Case",
        case_description=None,
        processing_results=processing_results,
    )

    # Should succeed with 1 valid evidence
    result = asyncio.run(service.analyze_case(case_input))

    assert result.evidence_analyzed == 1
    assert result.evidence_failed == 1


def test_gemini_case_analysis_builds_comprehensive_prompt():
    """Test that the prompt includes all evidence and instructions."""
    service = GeminiCaseAnalysisService(api_key="test-key")

    processing_results = [
        EvidenceProcessingResult(
            evidence_id="evidence-1",
            filename="file1.txt",
            file_type="txt",
            extracted_text="Evidence text 1",
            extraction_method="text_decode",
            extraction_status="success",
            normalized_metadata={"test": "metadata"},
        ),
        EvidenceProcessingResult(
            evidence_id="evidence-2",
            filename="file2.pdf",
            file_type="pdf",
            extracted_text="Evidence text 2",
            extraction_method="pdf_text_layer",
            extraction_status="success",
            normalized_metadata={},
        ),
    ]

    case_input = CaseAnalysisInput.from_case_and_processing_results(
        case_id="case-123",
        case_title="Test Case",
        case_description="Test description",
        processing_results=processing_results,
    )

    prompt = service._prompt(case_input)

    # Verify prompt includes key instructions
    assert "CROSS-EVIDENCE ANALYSIS" in prompt
    assert "PROVENANCE TRACKING" in prompt
    assert "TIMELINE CONSTRUCTION" in prompt
    assert "EVIDENCE CORRELATIONS" in prompt

    # Verify prompt includes case metadata
    assert "case-123" in prompt
    assert "Test Case" in prompt
    assert "Test description" in prompt

    # Verify prompt includes all evidence files
    assert "EVIDENCE FILE #1" in prompt
    assert "EVIDENCE FILE #2" in prompt
    assert "file1.txt" in prompt
    assert "file2.pdf" in prompt
    assert "Evidence text 1" in prompt
    assert "Evidence text 2" in prompt


def test_gemini_case_analysis_handles_malformed_response():
    """Test case analysis handles malformed Gemini responses."""

    class _MalformedClient:
        class _Async:
            class _Models:
                async def generate_content(self, **kwargs):
                    class Response:
                        text = "not-valid-json"

                    return Response()

            models = _Models()

        aio = _Async()

    service = GeminiCaseAnalysisService(api_key="test-key", client=_MalformedClient())

    processing_results = [
        EvidenceProcessingResult(
            evidence_id="evidence-1",
            filename="test.txt",
            file_type="txt",
            extracted_text="Test content",
            extraction_method="text_decode",
            extraction_status="success",
            normalized_metadata={},
        ),
    ]

    case_input = CaseAnalysisInput.from_case_and_processing_results(
        case_id="case-123",
        case_title="Test",
        case_description=None,
        processing_results=processing_results,
    )

    with pytest.raises(HTTPException) as exc_info:
        asyncio.run(service.analyze_case(case_input))

    assert exc_info.value.status_code == 502
    assert "invalid case analysis response" in exc_info.value.detail.lower()


# ==============================================================================
# Integration Tests
# ==============================================================================


def test_case_analysis_input_preserves_all_evidence_metadata():
    """Test that CaseAnalysisInput preserves all evidence metadata for AI."""
    processing_results = [
        EvidenceProcessingResult(
            evidence_id="evidence-1",
            filename="document.pdf",
            file_type="pdf",
            extracted_text="Document content",
            extraction_method="pdf_text_layer",
            extraction_status="success",
            normalized_metadata={"pages": 5, "author": "John Doe"},
        ),
    ]

    case_input = CaseAnalysisInput.from_case_and_processing_results(
        case_id="case-123",
        case_title="Test",
        case_description=None,
        processing_results=processing_results,
    )

    evidence_item = case_input.evidence_items[0]
    assert evidence_item["evidence_id"] == "evidence-1"
    assert evidence_item["filename"] == "document.pdf"
    assert evidence_item["file_type"] == "pdf"
    assert evidence_item["extracted_text"] == "Document content"
    assert evidence_item["extraction_method"] == "pdf_text_layer"
    assert evidence_item["extraction_status"] == "success"
    assert evidence_item["normalized_metadata"]["pages"] == 5
    assert evidence_item["normalized_metadata"]["author"] == "John Doe"


def test_evidence_correlation_enforces_minimum_files():
    """Test that EvidenceCorrelation validation enforces minimum 2 files."""
    # This is critical for ensuring correlations are actually cross-evidence
    with pytest.raises(ValueError) as exc_info:
        EvidenceCorrelation(
            correlation_type="shared_entity",
            description="Invalid",
            evidence_files=[],  # Empty list
            confidence=0.9,
        )
    assert "at least 2" in str(exc_info.value).lower()


def test_scam_type_enum_validation():
    """Test that scam_type is properly validated against allowed values."""
    # Valid scam type
    result = CaseAnalysisResult(
        case_id="case-123",
        summary="Test",
        scam_type="phishing",
        confidence=0.9,
    )
    assert result.scam_type == "phishing"

    # Invalid scam type should fail validation
    with pytest.raises(ValueError):
        CaseAnalysisResult(
            case_id="case-123",
            summary="Test",
            scam_type="invalid_scam_type",
            confidence=0.9,
        )
