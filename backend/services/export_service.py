"""Export service for generating trade packs (CSV and PDF)."""
import csv
import io
from datetime import date
from typing import Optional
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from models.deal import Deal
from models.export import TradePack, TermSheet


class ExportService:
    """Service for generating trade pack exports."""
    
    def generate_term_sheet(self, deal: Deal) -> TermSheet:
        """
        Generate term sheet data from a deal.
        
        Args:
            deal: Deal to generate term sheet for
            
        Returns:
            TermSheet with formatted data
        """
        # Format loan amount with currency
        loan_amount_str = f"{deal.currency} {deal.loan_amount:,.2f}"
        
        # Format interest rate
        ir = deal.interest_rate
        margin_str = f"{ir.margin:.2f}%" if ir.margin else "N/A"
        all_in_str = f"{ir.all_in_rate:.2f}%" if ir.all_in_rate else None
        
        # Format dates
        maturity_str = deal.maturity_date.isoformat() if deal.maturity_date else None
        signing_str = deal.signing_date.isoformat() if deal.signing_date else None
        availability_str = deal.availability_date.isoformat() if deal.availability_date else None
        
        # Covenant summaries
        covenants_summary = [
            {
                "name": cov.name,
                "type": cov.type,
                "threshold": f"{cov.threshold_operator or ''} {cov.threshold_value}" if cov.threshold_value else "N/A",
                "frequency": cov.test_frequency or "N/A"
            }
            for cov in deal.covenants
        ]
        
        # Reporting summaries
        reporting_summary = [
            {
                "type": rep.report_type,
                "due_date": rep.due_date.isoformat() if rep.due_date else "N/A",
                "frequency": rep.frequency or "N/A"
            }
            for rep in deal.reporting_dates
        ]
        
        return TermSheet(
            deal_id=deal.id,
            borrower_name=deal.borrower_name,
            facility_type=deal.facility_type,
            loan_amount=loan_amount_str,
            currency=deal.currency,
            base_rate=ir.base_rate,
            margin=margin_str,
            all_in_rate=all_in_str,
            maturity_date=maturity_str,
            signing_date=signing_str,
            availability_date=availability_str,
            covenants_summary=covenants_summary,
            reporting_summary=reporting_summary
        )
    
    def generate_csv(self, deal: Deal) -> bytes:
        """
        Generate CSV export with standard trade pack fields.
        
        Args:
            deal: Deal to export
            
        Returns:
            CSV content as bytes
        """
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Header row
        writer.writerow([
            "Field", "Value"
        ])
        
        # Deal information
        ir = deal.interest_rate
        rows = [
            ["Borrower", deal.borrower_name],
            ["Facility Type", deal.facility_type or "N/A"],
            ["Facility Amount", f"{deal.loan_amount:,.2f}"],
            ["Currency", deal.currency],
            ["Base Rate", ir.base_rate or "N/A"],
            ["Margin", f"{ir.margin:.2f}%" if ir.margin else "N/A"],
            ["All-in Rate", f"{ir.all_in_rate:.2f}%" if ir.all_in_rate else "N/A"],
            ["Maturity Date", deal.maturity_date.isoformat() if deal.maturity_date else "N/A"],
            ["Signing Date", deal.signing_date.isoformat() if deal.signing_date else "N/A"],
            ["Status", deal.status],
        ]
        
        for row in rows:
            writer.writerow(row)
        
        # Blank row before covenants
        writer.writerow([])
        writer.writerow(["COVENANTS"])
        writer.writerow(["Name", "Type", "Threshold", "Frequency"])
        
        for cov in deal.covenants:
            threshold = f"{cov.threshold_operator or ''} {cov.threshold_value}" if cov.threshold_value else "N/A"
            writer.writerow([
                cov.name,
                cov.type,
                threshold,
                cov.test_frequency or "N/A"
            ])
        
        # Covenant summary
        writer.writerow([])
        writer.writerow(["Covenant Summary", f"{len(deal.covenants)} covenants defined"])
        
        return output.getvalue().encode('utf-8')
    
    def generate_pdf(self, deal: Deal) -> bytes:
        """
        Generate PDF summary document.
        
        Args:
            deal: Deal to export
            
        Returns:
            PDF content as bytes
        """
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.5*inch, bottomMargin=0.5*inch)
        
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            spaceAfter=20,
            textColor=colors.HexColor('#1a365d')
        )
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=14,
            spaceBefore=15,
            spaceAfter=10,
            textColor=colors.HexColor('#2d3748')
        )
        normal_style = styles['Normal']
        
        elements = []
        
        # Title
        elements.append(Paragraph("Commercial Term Sheet", title_style))
        elements.append(Paragraph(f"<b>{deal.borrower_name}</b>", styles['Heading2']))
        elements.append(Spacer(1, 20))
        
        # Deal Summary Table
        ir = deal.interest_rate
        deal_data = [
            ["Facility Type", deal.facility_type or "N/A"],
            ["Facility Amount", f"{deal.currency} {deal.loan_amount:,.2f}"],
            ["Base Rate", ir.base_rate or "N/A"],
            ["Margin", f"{ir.margin:.2f}%" if ir.margin else "N/A"],
            ["All-in Rate", f"{ir.all_in_rate:.2f}%" if ir.all_in_rate else "N/A"],
            ["Maturity Date", deal.maturity_date.isoformat() if deal.maturity_date else "N/A"],
            ["Signing Date", deal.signing_date.isoformat() if deal.signing_date else "N/A"],
            ["Availability Date", deal.availability_date.isoformat() if deal.availability_date else "N/A"],
        ]
        
        deal_table = Table(deal_data, colWidths=[2*inch, 4*inch])
        deal_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f7fafc')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#2d3748')),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0')),
        ]))
        elements.append(deal_table)
        
        # Covenants Section
        if deal.covenants:
            elements.append(Spacer(1, 20))
            elements.append(Paragraph("Financial Covenants", heading_style))
            
            cov_header = ["Covenant", "Type", "Threshold", "Frequency"]
            cov_data = [cov_header]
            
            for cov in deal.covenants:
                threshold = f"{cov.threshold_operator or ''} {cov.threshold_value}" if cov.threshold_value else "N/A"
                cov_data.append([
                    cov.name,
                    cov.type.capitalize(),
                    threshold,
                    cov.test_frequency or "N/A"
                ])
            
            cov_table = Table(cov_data, colWidths=[2*inch, 1.2*inch, 1.5*inch, 1.3*inch])
            cov_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2d3748')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0')),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f7fafc')]),
            ]))
            elements.append(cov_table)
        
        # Reporting Requirements
        if deal.reporting_dates:
            elements.append(Spacer(1, 20))
            elements.append(Paragraph("Reporting Requirements", heading_style))
            
            rep_header = ["Report Type", "Due Date", "Frequency"]
            rep_data = [rep_header]
            
            for rep in deal.reporting_dates:
                rep_data.append([
                    rep.report_type,
                    rep.due_date.isoformat() if rep.due_date else "N/A",
                    rep.frequency or "N/A"
                ])
            
            rep_table = Table(rep_data, colWidths=[2.5*inch, 1.5*inch, 2*inch])
            rep_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2d3748')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0')),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f7fafc')]),
            ]))
            elements.append(rep_table)
        
        # Footer
        elements.append(Spacer(1, 30))
        elements.append(Paragraph(
            f"<i>Generated by Doc2Deal on {date.today().isoformat()}</i>",
            ParagraphStyle('Footer', parent=normal_style, fontSize=8, textColor=colors.gray)
        ))
        
        doc.build(elements)
        return buffer.getvalue()
    
    def generate_trade_pack(self, deal: Deal) -> TradePack:
        """
        Generate complete trade pack with CSV and PDF.
        
        Args:
            deal: Deal to export
            
        Returns:
            TradePack with both exports
        """
        csv_content = self.generate_csv(deal)
        pdf_content = self.generate_pdf(deal)
        
        # Generate filename base
        borrower_slug = deal.borrower_name.lower().replace(" ", "_")[:30]
        filename_base = f"trade_pack_{borrower_slug}_{date.today().isoformat()}"
        
        return TradePack(
            csv_content=csv_content,
            pdf_content=pdf_content,
            filename_base=filename_base
        )
