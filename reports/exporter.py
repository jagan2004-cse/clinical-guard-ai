import io
import csv
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

class ReportExporterService:
    """Generates Clinical Data Quality Reports in CSV, Excel (.xlsx), and PDF formats."""

    @staticmethod
    def generate_csv(anomalies):
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write CSV Header
        writer.writerow([
            'Patient_ID', 'Visit_Number', 'Site_ID', 'Issue_Category',
            'Rule_Triggered', 'Original_Value', 'Expected_Range', 
            'Risk_Score', 'Risk_Level', 'AI_Confidence_Pct', 
            'Reviewer_Status', 'Reviewer_Comment', 'Explanation'
        ])
        
        for a in anomalies:
            writer.writerow([
                a.patient_id, a.visit_number, a.site_id, a.issue_category,
                a.rule_triggered, a.original_value, a.expected_range,
                a.risk_score, a.risk_level, a.ai_confidence,
                a.reviewer_status, a.reviewer_comment, a.explanation
            ])
            
        return output.getvalue()

    @staticmethod
    def generate_excel(dataset, anomalies):
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Clinical Data Quality Report"

        # Styling Definitions
        title_font = Font(name="Calibri", size=16, bold=True, color="1F4E78")
        header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
        center_align = Alignment(horizontal="center", vertical="center", wrap_text=True)

        # Title Block
        ws.merge_cells("A1:K1")
        ws["A1"] = f"ClinicalGuard AI - Data Quality Report: {dataset.title}"
        ws["A1"].font = title_font
        ws["A1"].alignment = Alignment(horizontal="left", vertical="center")

        ws.cell(row=2, column=1, value=f"Total Records: {dataset.total_records} | Total Columns: {dataset.total_columns} | Total Flagged Anomalies: {anomalies.count()}")
        ws.cell(row=2, column=1).font = Font(name="Calibri", size=11, italic=True)

        # Table Headers
        headers = [
            'Patient ID', 'Visit', 'Site ID', 'Issue Category', 'Rule Code',
            'Original Value', 'Expected Range', 'Risk Score', 'Risk Level',
            'AI Confidence', 'Reviewer Status'
        ]

        row_num = 4
        for col_num, header in enumerate(headers, 1):
            cell = ws.cell(row=row_num, column=col_num, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = center_align

        # Risk level fills
        red_fill = PatternFill(start_color="F8D7DA", end_color="F8D7DA", fill_type="solid")
        orange_fill = PatternFill(start_color="FFE5D0", end_color="FFE5D0", fill_type="solid")
        yellow_fill = PatternFill(start_color="FFF3CD", end_color="FFF3CD", fill_type="solid")
        green_fill = PatternFill(start_color="D1E7DD", end_color="D1E7DD", fill_type="solid")

        # Fill Data Rows
        for a in anomalies:
            row_num += 1
            ws.cell(row=row_num, column=1, value=a.patient_id)
            ws.cell(row=row_num, column=2, value=a.visit_number)
            ws.cell(row=row_num, column=3, value=a.site_id)
            ws.cell(row=row_num, column=4, value=a.issue_category)
            ws.cell(row=row_num, column=5, value=a.rule_triggered)
            ws.cell(row=row_num, column=6, value=a.original_value)
            ws.cell(row=row_num, column=7, value=a.expected_range)
            
            score_cell = ws.cell(row=row_num, column=8, value=a.risk_score)
            level_cell = ws.cell(row=row_num, column=9, value=a.risk_level)
            
            ws.cell(row=row_num, column=10, value=f"{a.ai_confidence}%")
            ws.cell(row=row_num, column=11, value=a.reviewer_status)

            # Highlight Risk Cells
            if a.risk_level == 'Red':
                level_cell.fill = red_fill
            elif a.risk_level == 'Orange':
                level_cell.fill = orange_fill
            elif a.risk_level == 'Yellow':
                level_cell.fill = yellow_fill
            else:
                level_cell.fill = green_fill

        # Auto-adjust Column Widths
        for col in ws.columns:
            max_len = max(len(str(cell.value or '')) for cell in col)
            col_letter = openpyxl.utils.get_column_letter(col[0].column)
            ws.column_dimensions[col_letter].width = max(max_len + 3, 12)

        output = io.BytesIO()
        wb.save(output)
        return output.getvalue()

    @staticmethod
    def generate_pdf(dataset, anomalies):
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
        elements = []
        styles = getSampleStyleSheet()

        title_style = ParagraphStyle(
            'ReportTitle',
            parent=styles['Heading1'],
            fontSize=20,
            leading=24,
            textColor=colors.HexColor('#1F4E78'),
            spaceAfter=6
        )

        subtitle_style = ParagraphStyle(
            'ReportSubTitle',
            parent=styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#6c757d'),
            spaceAfter=15
        )

        elements.append(Paragraph("ClinicalGuard AI - Executive Clinical Data Quality Report", title_style))
        elements.append(Paragraph(f"Dataset: <b>{dataset.title}</b> | Generated: {dataset.processed_at.strftime('%B %d, %Y') if dataset.processed_at else 'N/A'}", subtitle_style))
        elements.append(Spacer(1, 10))

        # KPI Summary Table
        kpi_data = [
            ["Total Records", "Total Columns", "Missing Data %", "Duplicate %", "Flagged Anomalies"],
            [str(dataset.total_records), str(dataset.total_columns), f"{dataset.missing_pct}%", f"{dataset.duplicate_pct}%", str(anomalies.count())]
        ]
        
        t_kpi = Table(kpi_data, colWidths=[108, 108, 108, 108, 108])
        t_kpi.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1F4E78')),
            ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('FONTSIZE', (0,0), (-1,0), 9),
            ('BOTTOMPADDING', (0,0), (-1,0), 6),
            ('BACKGROUND', (0,1), (-1,1), colors.HexColor('#F8F9FA')),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#DEE2E6')),
        ]))
        elements.append(t_kpi)
        elements.append(Spacer(1, 15))

        elements.append(Paragraph("Top Priority Flagged Anomalies & Clinical Review Action Items", styles['Heading2']))
        elements.append(Spacer(1, 8))

        # Table Header
        table_data = [["Patient ID", "Visit", "Issue Category", "Risk", "Level", "Explanation"]]

        cell_style = ParagraphStyle('TableCell', parent=styles['Normal'], fontSize=8, leading=10)

        for a in anomalies[:40]: # Top 40 anomalies in PDF summary
            exp_short = a.explanation[:120] + "..." if len(a.explanation) > 120 else a.explanation
            table_data.append([
                Paragraph(a.patient_id, cell_style),
                Paragraph(a.visit_number, cell_style),
                Paragraph(a.issue_category, cell_style),
                str(a.risk_score),
                a.risk_level,
                Paragraph(exp_short, cell_style)
            ])

        t_anom = Table(table_data, colWidths=[65, 60, 110, 45, 55, 205])
        t_anom.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#212529')),
            ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
            ('ALIGN', (0,0), (-1,0), 'LEFT'),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('FONTSIZE', (0,0), (-1,0), 8),
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#DEE2E6')),
        ]))

        elements.append(t_anom)
        doc.build(elements)
        return buffer.getvalue()
