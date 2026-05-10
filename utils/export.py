# -*- coding: utf-8 -*-
"""
PRONET - Export Utilities
أدوات تصدير التقارير إلى Excel و PDF
"""

import os
import pandas as pd
from datetime import datetime

# ReportLab imports for PDF generation
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

from config import EXPORTS_DIR, INVOICE_COMPANY_NAME, CURRENCY_SYMBOL


def ensure_reports_dir():
    """Ensure the reports directory exists."""
    if not os.path.exists(EXPORTS_DIR):
        os.makedirs(EXPORTS_DIR)


def export_to_excel(data: list[dict], filename_prefix: str) -> str | None:
    """
    Export a list of dictionaries to an Excel file.
    Returns the absolute path to the generated file or None on error.
    """
    if not data:
        print("[WARNING] No data to export.")
        return None

    try:
        ensure_reports_dir()
        df = pd.DataFrame(data)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{filename_prefix}_{timestamp}.xlsx"
        filepath = os.path.join(EXPORTS_DIR, filename)
        
        # Write to excel
        df.to_excel(filepath, index=False, engine='openpyxl')
        return os.path.abspath(filepath)
    except Exception as e:
        print(f"[ERROR] Failed to export to Excel: {e}")
        return None


def export_to_pdf(title: str, headers: list[str], data: list[list], filename_prefix: str) -> str | None:
    """
    Export tabular data to a PDF file.
    Args:
        title: Title of the document
        headers: List of column names
        data: List of rows (each row is a list of values matching headers)
        filename_prefix: Prefix for the generated file
    Returns the absolute path to the generated file or None on error.
    """
    if not data:
        print("[WARNING] No data to export.")
        return None

    try:
        ensure_reports_dir()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{filename_prefix}_{timestamp}.pdf"
        filepath = os.path.join(EXPORTS_DIR, filename)

        # Create document (Landscape for wide tables)
        doc = SimpleDocTemplate(filepath, pagesize=landscape(A4), rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=18)
        elements = []
        
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            spaceAfter=20,
            alignment=1 # Center
        )

        # Header
        elements.append(Paragraph(INVOICE_COMPANY_NAME, title_style))
        elements.append(Paragraph(title, styles['Heading2']))
        elements.append(Paragraph(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M')}", styles['Normal']))
        elements.append(Spacer(1, 20))

        # Prepare Table Data
        table_data = [headers]
        for row in data:
            # Convert all cells to strings
            table_data.append([str(cell) if cell is not None else "" for cell in row])

        # Create Table
        t = Table(table_data, repeatRows=1)
        
        # Table Style
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1E3A8A')), # Header BG
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),          # Header Text
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#F8FAFC')), # Row BG
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#CBD5E1')),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
        ]))
        
        # Alternating row colors
        for i in range(1, len(table_data)):
            if i % 2 == 0:
                t.setStyle(TableStyle([('BACKGROUND', (0, i), (-1, i), colors.HexColor('#F1F5F9'))]))

        elements.append(t)

        # Build PDF
        doc.build(elements)
        return os.path.abspath(filepath)
        
    except Exception as e:
        print(f"[ERROR] Failed to export to PDF: {e}")
        return None
