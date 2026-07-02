import os
import logging
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from app import models

logger = logging.getLogger(__name__)

def generate_pdf_report(scan_log: models.ScanLog, output_path: str) -> str:
    """
    Generates a professional PDF Summary Report for a completed document scan.
    """
    try:
        # Build Document
        doc = SimpleDocTemplate(
            output_path,
            pagesize=letter,
            rightMargin=36,
            leftMargin=36,
            topMargin=36,
            bottomMargin=36
        )
        
        styles = getSampleStyleSheet()
        
        # Define Premium Color Palette
        PRIMARY_COLOR = colors.HexColor("#1e293b")  # Slate 800
        ACCENT_COLOR = colors.HexColor("#0f766e")   # Teal 700
        BG_LIGHT = colors.HexColor("#f8fafc")       # Slate 50
        TEXT_DARK = colors.HexColor("#334155")      # Slate 700
        BORDER_COLOR = colors.HexColor("#e2e8f0")   # Slate 200
        
        # Custom Paragraph Styles
        title_style = ParagraphStyle(
            name='ReportTitle',
            parent=styles['Heading1'],
            fontName='Helvetica-Bold',
            fontSize=24,
            leading=28,
            textColor=PRIMARY_COLOR,
            spaceAfter=15
        )
        
        subtitle_style = ParagraphStyle(
            name='ReportSubtitle',
            parent=styles['Normal'],
            fontName='Helvetica',
            fontSize=10,
            leading=14,
            textColor=colors.HexColor("#64748b"),
            spaceAfter=20
        )
        
        heading_style = ParagraphStyle(
            name='SectionHeading',
            parent=styles['Heading2'],
            fontName='Helvetica-Bold',
            fontSize=14,
            leading=18,
            textColor=ACCENT_COLOR,
            spaceBefore=15,
            spaceAfter=10
        )
        
        body_style = ParagraphStyle(
            name='ReportBody',
            parent=styles['Normal'],
            fontName='Helvetica',
            fontSize=10,
            leading=14,
            textColor=TEXT_DARK
        )
        
        body_bold = ParagraphStyle(
            name='ReportBodyBold',
            parent=body_style,
            fontName='Helvetica-Bold'
        )

        table_header_style = ParagraphStyle(
            name='TableHeader',
            parent=styles['Normal'],
            fontName='Helvetica-Bold',
            fontSize=10,
            leading=12,
            textColor=colors.white
        )

        story = []
        
        # --- HEADER SECTION ---
        story.append(Paragraph("PII SCAN COMPLIANCE REPORT", title_style))
        scan_time_str = scan_log.scanned_at.strftime("%Y-%m-%d %H:%M:%S UTC")
        story.append(Paragraph(f"Generated automatically on {scan_time_str}", subtitle_style))
        story.append(Spacer(1, 10))
        
        # --- METADATA SUMMARY CARD (Table) ---
        metadata_data = [
            [
                Paragraph("Scan ID:", body_bold), 
                Paragraph(str(scan_log.id), body_style),
                Paragraph("File Name:", body_bold),
                Paragraph(scan_log.filename, body_style)
            ],
            [
                Paragraph("File Type:", body_bold),
                Paragraph(scan_log.file_type.upper(), body_style),
                Paragraph("File Size:", body_bold),
                Paragraph(f"{scan_log.file_size / 1024:.2f} KB", body_style)
            ],
            [
                Paragraph("Status:", body_bold),
                Paragraph(scan_log.status, body_style),
                Paragraph("PII Count:", body_bold),
                Paragraph(str(scan_log.pii_count), body_bold)
            ]
        ]
        
        # Widths must total 540 pt (7.5 inches printable area on letter size)
        meta_table = Table(metadata_data, colWidths=[90, 180, 90, 180])
        meta_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), BG_LIGHT),
            ('ALIGN', (0,0), (-1,-1), 'LEFT'),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ('PADDING', (0,0), (-1,-1), 8),
            ('BOX', (0,0), (-1,-1), 1, BORDER_COLOR),
            ('INNERGRID', (0,0), (-1,-1), 0.5, BORDER_COLOR),
        ]))
        
        story.append(meta_table)
        story.append(Spacer(1, 20))
        
        # --- DETECTED PII ENTITIES LIST ---
        story.append(Paragraph("Flagged PII Details", heading_style))
        
        if not scan_log.entities:
            story.append(Paragraph("No government-issued PII or sensitive assets were identified in this file.", body_style))
        else:
            # Table Header
            pii_data = [[
                Paragraph("No.", table_header_style),
                Paragraph("Entity Classification", table_header_style),
                Paragraph("Masked Value", table_header_style),
                Paragraph("Character Range", table_header_style),
                Paragraph("Confidence", table_header_style)
            ]]
            
            # Populate Row Data
            for index, entity in enumerate(scan_log.entities):
                # Mask values in the report to ensure the compliance report itself doesn't leak PII!
                val = entity.entity_value
                if len(val) > 4:
                    masked = "*" * (len(val) - 4) + val[-4:]
                else:
                    masked = "*" * len(val)
                
                confidence_pct = f"{entity.confidence * 100:.1f}%"
                
                pii_data.append([
                    Paragraph(str(index + 1), body_style),
                    Paragraph(entity.entity_type, body_bold),
                    Paragraph(masked, body_style),
                    Paragraph(f"{entity.start_char} - {entity.end_char}", body_style),
                    Paragraph(confidence_pct, body_style)
                ])
                
            pii_table = Table(pii_data, colWidths=[40, 150, 150, 100, 100])
            pii_table.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), PRIMARY_COLOR),
                ('ALIGN', (0,0), (-1,-1), 'LEFT'),
                ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
                ('PADDING', (0,0), (-1,-1), 6),
                ('GRID', (0,0), (-1,-1), 0.5, BORDER_COLOR),
                ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, BG_LIGHT])
            ]))
            story.append(pii_table)
            
        story.append(Spacer(1, 25))
        
        # --- COMPLIANCE NOTICE & SIGNATURE ---
        story.append(Paragraph("Compliance Statement", heading_style))
        notice_text = (
            "This report is generated automatically by the PII Scanning Suite. "
            "The contents of this document represent algorithmic predictions and pattern matches. "
            "While validation checks (Verhoeff and Luhn) are used to minimize errors, human verification is "
            "recommended before sharing or archiving datasets containing potential sensitive variables."
        )
        story.append(Paragraph(notice_text, body_style))
        
        # Build PDF
        doc.build(story)
        logger.info(f"PDF Summary Report successfully generated at {output_path}")
        return output_path
        
    except Exception as e:
        logger.error(f"Failed to generate compliance report: {e}")
        raise RuntimeError(f"PDF generation failed: {e}")
