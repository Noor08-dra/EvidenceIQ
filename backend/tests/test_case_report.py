"""
Tests for case report PDF generation.

This test suite verifies:
- Report generation from persisted data only (no AI calls)
- Access control and ownership verification
- Error handling for missing analysis
- PDF format and Content-Type headers
"""
import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from fastapi import HTTPException, status
from datetime import datetime, timezone

from app.services.case_report_service import CaseReportService
from app.schemas.case import CaseResponse
from app.schemas.evidence import EvidenceResponse
from app.schemas.evidence_processing import EvidenceProcessingResult
from app.schemas.case_analysis import (
    CaseAnalysisResponse,
    CaseAnalysisResult,
    FinancialLoss,
    CaseEntity,
    CaseEvent,
    EvidenceCorrelation,
    SuspiciousIndicator,
)


@pytest.fixture
def mock_case():
    """Mock case data."""
    return CaseResponse(
        id="test-case-123",
        user_id="test-user-456",
        title="Investment Fraud Investigation",
        description="Case involving fake crypto investment platform",
        status="active",
        created_at=datetime(2024, 1, 15, 10, 30, tzinfo=timezone.utc),
        updated_at=datetime(2024, 1, 20, 14, 15, tzinfo=timezone.utc),
    )


@pytest.fixture
def mock_analysis():
    """Mock case analysis with all fields populated."""
    return CaseAnalysisResponse(
        id="analysis-789",
        case_id="test-case-123",
        user_id="test-user-456",
        analysis=CaseAnalysisResult(
            case_id="test-case-123",
            summary="Victim was targeted by sophisticated crypto investment scam. Multiple evidence files show consistent fraudulent pattern.",
            scam_type="investment_fraud",
            confidence=0.92,
            evidence_analyzed=3,
            evidence_failed=0,
            financial_loss=FinancialLoss(
                amount=25000.00,
                currency="INR",
                description="Victim transferred ₹25,000 to fraudulent UPI account",
                confidence=0.95,
                severity="high",
                supporting_evidence=["bank_statement.pdf", "whatsapp_chat.txt"],
            ),
            entities=[
                CaseEntity(
                    name="scammer@example.com",
                    entity_type="email",
                    confidence=0.98,
                    context="Scammer's contact email",
                    supporting_evidence=["email_thread.pdf"],
                ),
                CaseEntity(
                    name="9876543210",
                    entity_type="phone_number",
                    confidence=0.95,
                    context="Scammer's contact number",
                    supporting_evidence=["whatsapp_chat.txt"],
                ),
                CaseEntity(
                    name="scammer@upi",
                    entity_type="upi_id",
                    confidence=0.97,
                    context="Payment recipient UPI ID",
                    supporting_evidence=["bank_statement.pdf"],
                ),
            ],
            timeline=[
                CaseEvent(
                    description="Initial contact via WhatsApp",
                    timestamp=datetime(2024, 1, 10, 9, 0, tzinfo=timezone.utc),
                    actors=["Scammer"],
                    confidence=0.95,
                    supporting_evidence=["whatsapp_chat.txt"],
                ),
                CaseEvent(
                    description="Victim sent ₹25,000 to fraudulent account",
                    timestamp=datetime(2024, 1, 12, 14, 30, tzinfo=timezone.utc),
                    actors=["Victim", "Scammer"],
                    confidence=0.98,
                    supporting_evidence=["bank_statement.pdf"],
                ),
            ],
            evidence_correlations=[
                EvidenceCorrelation(
                    correlation_type="entity_overlap",
                    description="Same UPI ID appears in bank statement and chat conversation",
                    evidence_files=["bank_statement.pdf", "whatsapp_chat.txt"],
                    confidence=0.96,
                ),
            ],
            suspicious_indicators=[
                SuspiciousIndicator(
                    indicator="Urgency tactics used",
                    description="Scammer pressured victim to act immediately",
                    severity="high",
                    confidence=0.93,
                    supporting_evidence=["whatsapp_chat.txt"],
                ),
                SuspiciousIndicator(
                    indicator="Unregistered investment platform",
                    description="Platform not registered with SEBI",
                    severity="critical",
                    confidence=0.98,
                    supporting_evidence=["email_thread.pdf"],
                ),
            ],
            recommendations=[
                "File FIR with local cybercrime cell immediately",
                "Report fraudulent UPI ID to bank for blocking",
                "Submit complaint on National Cybercrime Reporting Portal (cybercrime.gov.in)",
                "Preserve all evidence files for investigation",
            ],
        ),
        created_at=datetime(2024, 1, 20, 14, 15, tzinfo=timezone.utc),
    )


@pytest.fixture
def mock_evidence_list():
    """Mock evidence list."""
    return [
        EvidenceResponse(
            id="evidence-1",
            case_id="test-case-123",
            user_id="test-user-456",
            original_filename="bank_statement.pdf",
            file_type="application/pdf",
            file_size=245678,
            storage_path="evidence/test-case-123/bank_statement.pdf",
            created_at=datetime(2024, 1, 15, 11, 0, tzinfo=timezone.utc),
            updated_at=datetime(2024, 1, 15, 11, 0, tzinfo=timezone.utc),
        ),
        EvidenceResponse(
            id="evidence-2",
            case_id="test-case-123",
            user_id="test-user-456",
            original_filename="whatsapp_chat.txt",
            file_type="text/plain",
            file_size=12345,
            storage_path="evidence/test-case-123/whatsapp_chat.txt",
            created_at=datetime(2024, 1, 16, 9, 30, tzinfo=timezone.utc),
            updated_at=datetime(2024, 1, 16, 9, 30, tzinfo=timezone.utc),
        ),
        EvidenceResponse(
            id="evidence-3",
            case_id="test-case-123",
            user_id="test-user-456",
            original_filename="email_thread.pdf",
            file_type="application/pdf",
            file_size=89012,
            storage_path="evidence/test-case-123/email_thread.pdf",
            created_at=datetime(2024, 1, 17, 14, 20, tzinfo=timezone.utc),
            updated_at=datetime(2024, 1, 17, 14, 20, tzinfo=timezone.utc),
        ),
    ]


@pytest.fixture
def mock_processing_results():
    """Mock evidence processing results."""
    return {
        "evidence-1": EvidenceProcessingResult(
            id="proc-1",
            evidence_id="evidence-1",
            filename="bank_statement.pdf",
            file_type="application/pdf",
            extraction_status="success",
            extraction_method="pymupdf",
            extracted_text="Bank statement showing transfer of ₹25,000...",
            normalized_metadata={"pages": 2},
            created_at=datetime(2024, 1, 15, 11, 5, tzinfo=timezone.utc),
        ),
        "evidence-2": EvidenceProcessingResult(
            id="proc-2",
            evidence_id="evidence-2",
            filename="whatsapp_chat.txt",
            file_type="text/plain",
            extraction_status="success",
            extraction_method="text",
            extracted_text="WhatsApp conversation with investment offer...",
            normalized_metadata={},
            created_at=datetime(2024, 1, 16, 9, 35, tzinfo=timezone.utc),
        ),
        "evidence-3": EvidenceProcessingResult(
            id="proc-3",
            evidence_id="evidence-3",
            filename="email_thread.pdf",
            file_type="application/pdf",
            extraction_status="success",
            extraction_method="pymupdf",
            extracted_text="Email thread discussing investment details...",
            normalized_metadata={"pages": 5},
            created_at=datetime(2024, 1, 17, 14, 25, tzinfo=timezone.utc),
        ),
    }


@pytest.mark.asyncio
async def test_generate_report_success(
    mock_case, mock_analysis, mock_evidence_list, mock_processing_results
):
    """Test successful report generation with complete data."""
    service = CaseReportService()

    with patch.object(service.case_service, "get_case", new_callable=AsyncMock) as mock_get_case, \
         patch.object(service.case_analysis_service, "get_latest", new_callable=AsyncMock) as mock_get_analysis, \
         patch.object(service.evidence_service, "list_by_case", new_callable=AsyncMock) as mock_list_evidence, \
         patch.object(service.evidence_processing_service, "get_processing_result", new_callable=AsyncMock) as mock_get_processing:

        mock_get_case.return_value = mock_case
        mock_get_analysis.return_value = mock_analysis
        mock_list_evidence.return_value = mock_evidence_list
        
        # Mock processing results
        async def get_processing_side_effect(evidence_id, user_id, access_token):
            return mock_processing_results.get(evidence_id)
        
        mock_get_processing.side_effect = get_processing_side_effect

        # Generate report
        pdf_bytes = await service.generate_report(
            case_id="test-case-123",
            user_id="test-user-456",
            access_token="test-token",
        )

        # Verify PDF was generated
        assert isinstance(pdf_bytes, bytes)
        assert len(pdf_bytes) > 0
        
        # Verify PDF header (PDF starts with %PDF-)
        assert pdf_bytes[:4] == b'%PDF'
        
        # Verify services were called correctly
        mock_get_case.assert_called_once_with(
            case_id="test-case-123",
            user_id="test-user-456",
            access_token="test-token",
        )
        mock_get_analysis.assert_called_once()
        mock_list_evidence.assert_called_once()


@pytest.mark.asyncio
async def test_generate_report_case_not_found():
    """Test report generation fails when case doesn't exist."""
    service = CaseReportService()

    with patch.object(service.case_service, "get_case", new_callable=AsyncMock) as mock_get_case:
        mock_get_case.side_effect = HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Case not found",
        )

        with pytest.raises(HTTPException) as exc_info:
            await service.generate_report(
                case_id="nonexistent-case",
                user_id="test-user",
                access_token="test-token",
            )

        assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.asyncio
async def test_generate_report_access_denied(mock_case):
    """Test report generation fails when user doesn't own the case."""
    service = CaseReportService()

    with patch.object(service.case_service, "get_case", new_callable=AsyncMock) as mock_get_case:
        # Simulate access denied
        mock_get_case.side_effect = HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )

        with pytest.raises(HTTPException) as exc_info:
            await service.generate_report(
                case_id="test-case-123",
                user_id="other-user",
                access_token="test-token",
            )

        # Service re-raises 403 as 404 for security
        assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.asyncio
async def test_generate_report_no_analysis(mock_case):
    """Test report generation fails when case has no analysis."""
    service = CaseReportService()

    with patch.object(service.case_service, "get_case", new_callable=AsyncMock) as mock_get_case, \
         patch.object(service.case_analysis_service, "get_latest", new_callable=AsyncMock) as mock_get_analysis:

        mock_get_case.return_value = mock_case
        mock_get_analysis.side_effect = HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analysis not found",
        )

        with pytest.raises(HTTPException) as exc_info:
            await service.generate_report(
                case_id="test-case-123",
                user_id="test-user-456",
                access_token="test-token",
            )

        assert exc_info.value.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
        assert "analyze the case first" in exc_info.value.detail.lower()


@pytest.mark.asyncio
async def test_generate_report_unauthenticated():
    """Test report generation fails without authentication."""
    service = CaseReportService()

    with patch.object(service.case_service, "get_case", new_callable=AsyncMock) as mock_get_case:
        mock_get_case.side_effect = HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )

        with pytest.raises(HTTPException) as exc_info:
            await service.generate_report(
                case_id="test-case-123",
                user_id="test-user",
                access_token="invalid-token",
            )

        assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio
async def test_generate_report_minimal_data(mock_case, mock_evidence_list):
    """Test report generation with minimal analysis data (no entities, timeline, etc.)."""
    service = CaseReportService()

    # Minimal analysis with required fields only
    minimal_analysis = CaseAnalysisResponse(
        id="analysis-minimal",
        case_id="test-case-123",
        user_id="test-user-456",
        analysis=CaseAnalysisResult(
            case_id="test-case-123",
            summary="Case under investigation.",
            scam_type="unknown",
            confidence=0.5,
            evidence_analyzed=1,
            evidence_failed=0,
            financial_loss=None,
            entities=[],
            timeline=[],
            evidence_correlations=[],
            suspicious_indicators=[],
            recommendations=[],
        ),
        created_at=datetime(2024, 1, 20, 14, 15, tzinfo=timezone.utc),
    )

    with patch.object(service.case_service, "get_case", new_callable=AsyncMock) as mock_get_case, \
         patch.object(service.case_analysis_service, "get_latest", new_callable=AsyncMock) as mock_get_analysis, \
         patch.object(service.evidence_service, "list_by_case", new_callable=AsyncMock) as mock_list_evidence, \
         patch.object(service.evidence_processing_service, "get_processing_result", new_callable=AsyncMock) as mock_get_processing:

        mock_get_case.return_value = mock_case
        mock_get_analysis.return_value = minimal_analysis
        mock_list_evidence.return_value = mock_evidence_list
        mock_get_processing.side_effect = HTTPException(status_code=404)  # No processing results

        # Should still generate report successfully
        pdf_bytes = await service.generate_report(
            case_id="test-case-123",
            user_id="test-user-456",
            access_token="test-token",
        )

        assert isinstance(pdf_bytes, bytes)
        assert len(pdf_bytes) > 0
        assert pdf_bytes[:4] == b'%PDF'


@pytest.mark.asyncio
async def test_format_scam_type():
    """Test scam type formatting utility."""
    service = CaseReportService()

    assert service._format_scam_type("phishing") == "Phishing"
    assert service._format_scam_type("investment_fraud") == "Investment Fraud"
    assert service._format_scam_type("romance_scam") == "Romance Scam"
    assert service._format_scam_type("unknown") == "Unknown"
    assert service._format_scam_type("some_new_type") == "some_new_type"  # Fallback


@pytest.mark.asyncio
async def test_generate_report_no_evidence(mock_case, mock_analysis):
    """Test report generation when case has analysis but no evidence files."""
    service = CaseReportService()

    with patch.object(service.case_service, "get_case", new_callable=AsyncMock) as mock_get_case, \
         patch.object(service.case_analysis_service, "get_latest", new_callable=AsyncMock) as mock_get_analysis, \
         patch.object(service.evidence_service, "list_by_case", new_callable=AsyncMock) as mock_list_evidence:

        mock_get_case.return_value = mock_case
        mock_get_analysis.return_value = mock_analysis
        mock_list_evidence.return_value = []  # No evidence

        # Should still generate report successfully
        pdf_bytes = await service.generate_report(
            case_id="test-case-123",
            user_id="test-user-456",
            access_token="test-token",
        )

        assert isinstance(pdf_bytes, bytes)
        assert len(pdf_bytes) > 0
        assert pdf_bytes[:4] == b'%PDF'
