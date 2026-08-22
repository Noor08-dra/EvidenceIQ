"""
Service for generating professional police-ready PDF case reports.

This service generates comprehensive PDF reports from persisted case analysis data
without calling any AI services. All data comes from the database.
"""
import io
import logging
from datetime import datetime, timezone
from typing import Optional

from fastapi import HTTPException, status
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
    KeepTogether,
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY

from ..services.case_service import CaseService
from ..services.evidence_service import EvidenceService
from ..services.evidence_processing_service import EvidenceProcessingService
from ..services.case_analysis_persistence_service import CaseAnalysisPersistenceService

logger = logging.getLogger("scamshield.reports")


class CaseReportService:
    """
    Generates professional PDF investigation reports from persisted case data.
    
    Reports include:
    - Executive summary
    - Financial loss assessment
    - Extracted entities
    - Incident timeline
    - Evidence correlations
    - Key findings
    - Recommendations
    - Evidence inventory
    """

    def __init__(self):
        self.case_service = CaseService()
        self.evidence_service = EvidenceService()
        self.evidence_processing_service = EvidenceProcessingService()
        self.case_analysis_service = CaseAnalysisPersistenceService()

    @staticmethod
    def _create_header_footer(canvas, doc):
        """Add header/footer to each page."""
        canvas.saveState()
        
        # Footer
        footer_text = f"ScamShield — Case Investigation Report | Page {doc.page}"
        canvas.setFont('Helvetica', 8)
        canvas.setFillColor(colors.grey)
        canvas.drawString(inch, 0.5 * inch, footer_text)
        
        canvas.restoreState()

    async def generate_report(
        self,
        case_id: str,
        user_id: str,
        access_token: str,
    ) -> bytes:
        """
        Generate a comprehensive PDF report for a case.
        
        Args:
            case_id: The case UUID
            user_id: The authenticated user's ID (must own the case)
            access_token: User's access token for RLS
            
        Returns:
            PDF bytes ready to send as response
            
        Raises:
            HTTPException: If case not found, access denied, or analysis missing
        """
        logger.info("Generating report: case_id=%s user_id=%s", case_id, user_id)

        # 1. Verify case ownership
        try:
            case = await self.case_service.get_case(
                case_id=case_id,
                user_id=user_id,
                access_token=access_token,
            )
        except HTTPException as exc:
            if exc.status_code == 404:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Case not found or access denied.",
                ) from exc
            raise

        # 2. Get case analysis (required for report)
        try:
            analysis_response = await self.case_analysis_service.get_latest(
                case_id=case_id,
                user_id=user_id,
                access_token=access_token,
            )
            analysis = analysis_response.analysis
        except HTTPException as exc:
            if exc.status_code == 404:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="Case analysis must be completed before generating a report. Please analyze the case first.",
                ) from exc
            raise

        # 3. Get evidence list
        try:
            evidence_list = await self.evidence_service.list_by_case(
                case_id=case_id,
                user_id=user_id,
                access_token=access_token,
            )
        except Exception:
            evidence_list = []

        # 4. Get processing results for evidence inventory
        evidence_processing = {}
        for evidence in evidence_list:
            try:
                proc_result = await self.evidence_processing_service.get_processing_result(
                    evidence_id=evidence.id,
                    user_id=user_id,
                    access_token=access_token,
                )
                evidence_processing[evidence.id] = proc_result
            except Exception:
                # Evidence not processed yet - skip
                pass

        # 5. Generate PDF
        logger.info("Building PDF: case_id=%s", case_id)
        pdf_buffer = io.BytesIO()
        
        # Create document
        doc = SimpleDocTemplate(
            pdf_buffer,
            pagesize=letter,
            rightMargin=0.75 * inch,
            leftMargin=0.75 * inch,
            topMargin=0.75 * inch,
            bottomMargin=1 * inch,
        )

        # Build content
        story = []
        styles = getSampleStyleSheet()
        
        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a1a2e'),
            spaceAfter=12,
            alignment=TA_CENTER,
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#1a1a2e'),
            spaceAfter=12,
            spaceBefore=12,
        )
        
        body_style = ParagraphStyle(
            'CustomBody',
            parent=styles['BodyText'],
            fontSize=10,
            alignment=TA_JUSTIFY,
        )

        # Title Page
        story.append(Spacer(1, 1.5 * inch))
        story.append(Paragraph("SCAMSHIELD", title_style))
        story.append(Paragraph("CASE INVESTIGATION REPORT", title_style))
        story.append(Spacer(1, 0.5 * inch))
        
        # Case metadata
        metadata = [
            ["Case Title:", case.title],
            ["Case ID:", case_id],
            ["Report Generated:", datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")],
            ["Case Created:", case.created_at.strftime("%Y-%m-%d") if case.created_at else "N/A"],
            ["Case Status:", case.status.upper() if case.status else "ACTIVE"],
        ]
        
        metadata_table = Table(metadata, colWidths=[2 * inch, 4 * inch])
        metadata_table.setStyle(TableStyle([
            ('FONT', (0, 0), (-1, -1), 'Helvetica', 10),
            ('FONT', (0, 0), (0, -1), 'Helvetica-Bold', 10),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('ROWBACKGROUNDS', (0, 0), (-1, -1), [colors.white, colors.HexColor('#f5f5f5')]),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ]))
        
        story.append(metadata_table)
        story.append(PageBreak())

        # A. EXECUTIVE SUMMARY
        story.append(Paragraph("A. EXECUTIVE SUMMARY", heading_style))
        story.append(Paragraph(
            "<i>This section contains AI-assisted analysis of the case evidence.</i>",
            styles['Italic']
        ))
        story.append(Spacer(1, 0.1 * inch))
        
        summary_data = [
            ["Summary:", analysis.summary],
            ["Scam Type:", self._format_scam_type(analysis.scam_type)],
            ["Confidence:", f"{int(analysis.confidence * 100)}%"],
            ["Evidence Analyzed:", f"{analysis.evidence_analyzed} file(s)"],
        ]
        
        summary_table = Table(summary_data, colWidths=[1.5 * inch, 5 * inch])
        summary_table.setStyle(TableStyle([
            ('FONT', (0, 0), (-1, -1), 'Helvetica', 10),
            ('FONT', (0, 0), (0, -1), 'Helvetica-Bold', 10),
            ('ALIGN', (0, 0), (0, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0, 0), (-1, -1), [colors.HexColor('#f5f5f5'), colors.white]),
        ]))
        
        story.append(summary_table)
        story.append(Spacer(1, 0.3 * inch))

        # B. FINANCIAL LOSS
        story.append(Paragraph("B. FINANCIAL LOSS", heading_style))
        if analysis.financial_loss:
            fl = analysis.financial_loss
            loss_data = [
                ["Amount:", f"{fl.currency} {fl.amount:,.2f}" if fl.amount else "Not quantified"],
                ["Description:", fl.description],
                ["Confidence:", f"{int(fl.confidence * 100)}%"],
                ["Supporting Evidence:", ", ".join(fl.supporting_evidence) if fl.supporting_evidence else "N/A"],
            ]
            
            loss_table = Table(loss_data, colWidths=[1.5 * inch, 5 * inch])
            loss_table.setStyle(TableStyle([
                ('FONT', (0, 0), (-1, -1), 'Helvetica', 10),
                ('FONT', (0, 0), (0, -1), 'Helvetica-Bold', 10),
                ('ALIGN', (0, 0), (0, -1), 'LEFT'),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ]))
            
            story.append(loss_table)
        else:
            story.append(Paragraph("No confirmed financial loss identified.", body_style))
        
        story.append(Spacer(1, 0.3 * inch))

        # C. KEY ENTITIES
        story.append(Paragraph("C. KEY ENTITIES", heading_style))
        if analysis.entities:
            entity_data = [["Entity", "Type", "Confidence", "Evidence"]]
            for entity in analysis.entities[:20]:  # Limit to 20 entities
                entity_data.append([
                    Paragraph(entity.name[:50], styles['Normal']),  # Truncate long values
                    entity.entity_type,
                    f"{int(entity.confidence * 100)}%",
                    Paragraph(", ".join(entity.supporting_evidence[:2]) if entity.supporting_evidence else "N/A", styles['Normal']),
                ])
            
            entity_table = Table(entity_data, colWidths=[2 * inch, 1 * inch, 0.8 * inch, 2.7 * inch])
            entity_table.setStyle(TableStyle([
                ('FONT', (0, 0), (-1, 0), 'Helvetica-Bold', 10),
                ('FONT', (0, 1), (-1, -1), 'Helvetica', 9),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a1a2e')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5f5f5')]),
            ]))
            
            story.append(entity_table)
        else:
            story.append(Paragraph("No entities identified.", body_style))
        
        story.append(Spacer(1, 0.3 * inch))

        # D. INCIDENT TIMELINE
        story.append(Paragraph("D. INCIDENT TIMELINE", heading_style))
        if analysis.timeline:
            for idx, event in enumerate(analysis.timeline, 1):
                timestamp = event.timestamp.strftime("%Y-%m-%d %H:%M") if event.timestamp else "Time unknown"
                actors = ", ".join(event.actors) if event.actors else "N/A"
                evidence = ", ".join(event.supporting_evidence) if event.supporting_evidence else "N/A"
                
                event_content = [
                    Paragraph(f"<b>Event {idx}: {event.description}</b>", styles['Normal']),
                    Paragraph(f"<i>Time:</i> {timestamp} | <i>Actors:</i> {actors}", styles['Normal']),
                    Paragraph(f"<i>Evidence:</i> {evidence}", styles['Normal']),
                ]
                
                story.append(KeepTogether(event_content))
                story.append(Spacer(1, 0.15 * inch))
        else:
            story.append(Paragraph("No timeline events identified.", body_style))
        
        story.append(Spacer(1, 0.3 * inch))

        # E. EVIDENCE CORRELATIONS
        story.append(Paragraph("E. EVIDENCE CORRELATIONS", heading_style))
        story.append(Paragraph(
            "<i>Cross-evidence analysis showing relationships between different evidence files.</i>",
            styles['Italic']
        ))
        story.append(Spacer(1, 0.1 * inch))
        
        if analysis.evidence_correlations:
            for idx, corr in enumerate(analysis.evidence_correlations, 1):
                corr_content = [
                    Paragraph(f"<b>Correlation {idx}: {corr.correlation_type}</b>", styles['Normal']),
                    Paragraph(f"<i>Description:</i> {corr.description}", styles['Normal']),
                    Paragraph(f"<i>Evidence Files:</i> {', '.join(corr.evidence_files)}", styles['Normal']),
                    Paragraph(f"<i>Confidence:</i> {int(corr.confidence * 100)}%", styles['Normal']),
                ]
                
                story.append(KeepTogether(corr_content))
                story.append(Spacer(1, 0.15 * inch))
        else:
            story.append(Paragraph("No cross-evidence correlations identified.", body_style))
        
        story.append(Spacer(1, 0.3 * inch))

        # F. SUSPICIOUS INDICATORS
        story.append(Paragraph("F. SUSPICIOUS INDICATORS", heading_style))
        if analysis.suspicious_indicators:
            for idx, indicator in enumerate(analysis.suspicious_indicators, 1):
                evidence = ", ".join(indicator.supporting_evidence) if indicator.supporting_evidence else "N/A"
                
                indicator_content = [
                    Paragraph(f"<b>{idx}. {indicator.indicator}</b> [{indicator.severity.upper()}]", styles['Normal']),
                    Paragraph(f"{indicator.description}", styles['Normal']),
                    Paragraph(f"<i>Evidence:</i> {evidence} | <i>Confidence:</i> {int(indicator.confidence * 100)}%", styles['Normal']),
                ]
                
                story.append(KeepTogether(indicator_content))
                story.append(Spacer(1, 0.15 * inch))
        else:
            story.append(Paragraph("No suspicious indicators identified.", body_style))
        
        story.append(Spacer(1, 0.3 * inch))

        # G. RECOMMENDATIONS
        story.append(Paragraph("G. RECOMMENDATIONS", heading_style))
        if analysis.recommendations:
            for idx, rec in enumerate(analysis.recommendations, 1):
                story.append(Paragraph(f"{idx}. {rec}", body_style))
                story.append(Spacer(1, 0.1 * inch))
        else:
            story.append(Paragraph("No specific recommendations provided.", body_style))
        
        story.append(Spacer(1, 0.3 * inch))

        # H. EVIDENCE INVENTORY
        story.append(Paragraph("H. EVIDENCE INVENTORY", heading_style))
        if evidence_list:
            evidence_data = [["Filename", "Type", "Status", "Method", "Uploaded"]]
            for evidence in evidence_list:
                proc_result = evidence_processing.get(evidence.id)
                extraction_status = proc_result.extraction_status if proc_result else "Not processed"
                method = proc_result.extraction_method if proc_result else "N/A"
                uploaded = evidence.created_at.strftime("%Y-%m-%d") if evidence.created_at else "N/A"
                
                evidence_data.append([
                    Paragraph(evidence.original_filename[:30], styles['Normal']),
                    evidence.file_type[:15],
                    extraction_status,
                    method[:15],
                    uploaded,
                ])
            
            evidence_table = Table(evidence_data, colWidths=[2.2 * inch, 1 * inch, 1 * inch, 1.2 * inch, 1.1 * inch])
            evidence_table.setStyle(TableStyle([
                ('FONT', (0, 0), (-1, 0), 'Helvetica-Bold', 9),
                ('FONT', (0, 1), (-1, -1), 'Helvetica', 8),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a1a2e')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5f5f5')]),
            ]))
            
            story.append(evidence_table)
        else:
            story.append(Paragraph("No evidence files attached to this case.", body_style))

        # Build PDF
        doc.build(story, onFirstPage=self._create_header_footer, onLaterPages=self._create_header_footer)
        
        pdf_bytes = pdf_buffer.getvalue()
        pdf_buffer.close()
        
        logger.info("Report generated successfully: case_id=%s size=%d bytes", case_id, len(pdf_bytes))
        return pdf_bytes

    @staticmethod
    def _format_scam_type(scam_type: str) -> str:
        """Format scam type for display."""
        types = {
            "phishing": "Phishing",
            "investment_fraud": "Investment Fraud",
            "romance_scam": "Romance Scam",
            "tech_support_scam": "Tech Support Scam",
            "impersonation": "Impersonation",
            "payment_fraud": "Payment Fraud",
            "loan_scam": "Loan Scam",
            "job_scam": "Job Scam",
            "lottery_scam": "Lottery Scam",
            "extortion": "Extortion",
            "identity_theft": "Identity Theft",
            "cryptocurrency_scam": "Cryptocurrency Scam",
            "other": "Other",
            "unknown": "Unknown",
        }
        return types.get(scam_type, scam_type)
