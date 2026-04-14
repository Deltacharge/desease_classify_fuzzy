"""
Export Module
=============
Generate PDF and CSV reports from prediction data.
"""

import io
import json
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT


def generate_pdf_report(predictions: list, user_info: dict) -> bytes:
    """
    Generate a PDF report from prediction history.

    Args:
        predictions: List of prediction dicts
        user_info: Dict with user information

    Returns:
        PDF bytes
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=25 * mm,
        leftMargin=25 * mm,
        topMargin=25 * mm,
        bottomMargin=25 * mm,
    )

    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Title'],
        fontSize=22,
        spaceAfter=20,
        textColor=colors.HexColor('#1e293b'),
    )

    subtitle_style = ParagraphStyle(
        'CustomSubtitle',
        parent=styles['Heading2'],
        fontSize=14,
        spaceAfter=12,
        textColor=colors.HexColor('#475569'),
    )

    body_style = ParagraphStyle(
        'CustomBody',
        parent=styles['Normal'],
        fontSize=10,
        spaceAfter=8,
        textColor=colors.HexColor('#334155'),
    )

    elements = []

    # Title
    elements.append(Paragraph("Disease Diagnosis Report", title_style))
    elements.append(Paragraph(
        f"Generated for: {user_info.get('full_name', user_info.get('username', 'User'))}",
        subtitle_style
    ))
    elements.append(Paragraph(
        f"Date: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}",
        body_style
    ))
    elements.append(Spacer(1, 12))
    elements.append(HRFlowable(
        width="100%", thickness=1,
        color=colors.HexColor('#e2e8f0')
    ))
    elements.append(Spacer(1, 12))

    # Summary
    elements.append(Paragraph("Summary", subtitle_style))
    elements.append(Paragraph(
        f"Total Predictions: {len(predictions)}",
        body_style
    ))

    if predictions:
        risk_counts = {}
        for p in predictions:
            level = p.get('risk_level', 'Unknown')
            risk_counts[level] = risk_counts.get(level, 0) + 1

        for level, count in risk_counts.items():
            elements.append(Paragraph(
                f"  • {level} Risk: {count} prediction(s)",
                body_style
            ))

    elements.append(Spacer(1, 20))

    # Predictions table
    if predictions:
        elements.append(Paragraph("Prediction History", subtitle_style))

        table_data = [['#', 'Date', 'Fever', 'Cough', 'Headache',
                       'Fatigue', 'Risk Score', 'Risk Level', 'Disease']]

        for i, p in enumerate(predictions, 1):
            created_at = p.get('created_at', '')
            if isinstance(created_at, str) and len(created_at) > 10:
                created_at = created_at[:10]

            table_data.append([
                str(i),
                created_at,
                f"{p.get('fever', 'N/A')}°F",
                str(p.get('cough', 'N/A')),
                str(p.get('headache', 'N/A')),
                str(p.get('fatigue', 'N/A')),
                f"{p.get('risk_score', 'N/A')}",
                p.get('risk_level', 'N/A'),
                p.get('disease', 'N/A'),
            ])

        table = Table(table_data, repeatRows=1)

        risk_colors = {
            'Low': colors.HexColor('#d1fae5'),
            'Medium': colors.HexColor('#fef3c7'),
            'High': colors.HexColor('#fee2e2'),
        }

        style_commands = [
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1e293b')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTSIZE', (0, 0), (-1, 0), 8),
            ('FONTSIZE', (0, 1), (-1, -1), 7),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1),
             [colors.white, colors.HexColor('#f8fafc')]),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ]

        # Highlight risk level cells
        for i, p in enumerate(predictions, 1):
            level = p.get('risk_level', '')
            if level in risk_colors:
                style_commands.append(
                    ('BACKGROUND', (7, i), (7, i), risk_colors[level])
                )

        table.setStyle(TableStyle(style_commands))
        elements.append(table)

    elements.append(Spacer(1, 30))

    # Disclaimer
    elements.append(HRFlowable(
        width="100%", thickness=1,
        color=colors.HexColor('#e2e8f0')
    ))
    elements.append(Spacer(1, 8))
    disclaimer_style = ParagraphStyle(
        'Disclaimer',
        parent=styles['Normal'],
        fontSize=8,
        textColor=colors.HexColor('#94a3b8'),
        alignment=TA_CENTER,
    )
    elements.append(Paragraph(
        "DISCLAIMER: This report is generated by an AI-based decision support system "
        "using fuzzy logic. It is NOT a substitute for professional medical diagnosis. "
        "Always consult a qualified healthcare provider for medical decisions.",
        disclaimer_style
    ))

    doc.build(elements)
    buffer.seek(0)
    return buffer.read()
