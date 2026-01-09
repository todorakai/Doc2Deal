"""
Generate sample PDF loan documents for demo purposes.
Run this script to create PDF files from the sample text documents.
"""
import os
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak

# Get the directory of this script
DEMO_DIR = os.path.dirname(os.path.abspath(__file__))


def create_pdf_from_text(input_file: str, output_file: str, title: str):
    """Convert a text loan document to PDF."""
    
    # Read the text file
    with open(input_file, 'r') as f:
        content = f.read()
    
    # Create PDF
    doc = SimpleDocTemplate(
        output_file,
        pagesize=letter,
        topMargin=0.75*inch,
        bottomMargin=0.75*inch,
        leftMargin=1*inch,
        rightMargin=1*inch
    )
    
    # Styles
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontSize=16,
        spaceAfter=20,
        alignment=1,  # Center
        textColor=colors.HexColor('#1a365d')
    )
    
    heading_style = ParagraphStyle(
        'SectionHeading',
        parent=styles['Heading2'],
        fontSize=12,
        spaceBefore=15,
        spaceAfter=10,
        textColor=colors.HexColor('#2d3748'),
        borderWidth=0,
        borderPadding=0,
        borderColor=colors.HexColor('#e2e8f0'),
    )
    
    body_style = ParagraphStyle(
        'BodyText',
        parent=styles['Normal'],
        fontSize=10,
        leading=14,
        spaceBefore=6,
        spaceAfter=6
    )
    
    separator_style = ParagraphStyle(
        'Separator',
        parent=styles['Normal'],
        fontSize=8,
        textColor=colors.gray,
        alignment=1
    )
    
    elements = []
    
    # Process content
    lines = content.split('\n')
    
    for line in lines:
        line = line.strip()
        
        if not line:
            elements.append(Spacer(1, 6))
            continue
        
        # Separator lines
        if line.startswith('==='):
            elements.append(Spacer(1, 10))
            elements.append(Paragraph('─' * 80, separator_style))
            elements.append(Spacer(1, 10))
            continue
        
        # Section headers (all caps lines)
        if line.isupper() and len(line) > 3 and not line.startswith('|'):
            elements.append(Paragraph(line, heading_style))
            continue
        
        # Numbered sections
        if line and line[0].isdigit() and '.' in line[:3]:
            elements.append(Paragraph(f"<b>{line}</b>", body_style))
            continue
        
        # Table rows (skip for now, just show as text)
        if line.startswith('|'):
            # Simple table formatting
            elements.append(Paragraph(line.replace('|', ' │ '), body_style))
            continue
        
        # Regular paragraphs
        # Escape special characters for ReportLab
        line = line.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        elements.append(Paragraph(line, body_style))
    
    # Build PDF
    doc.build(elements)
    print(f"✅ Created: {output_file}")


def main():
    """Generate all sample PDFs."""
    print("📄 Generating sample PDF documents...")
    
    samples = [
        ('sample_loan_agreement.txt', 'ACME_Corporation_Facility_Agreement.pdf', 'ACME Corporation Facility Agreement'),
        ('sample_syndicated_loan.txt', 'TechGlobal_Syndicated_Facility.pdf', 'TechGlobal Syndicated Facility Agreement'),
        ('sample_real_estate_loan.txt', 'Skyline_Properties_Term_Loan.pdf', 'Skyline Properties Senior Secured Term Loan'),
    ]
    
    for input_file, output_file, title in samples:
        input_path = os.path.join(DEMO_DIR, input_file)
        output_path = os.path.join(DEMO_DIR, output_file)
        
        if os.path.exists(input_path):
            create_pdf_from_text(input_path, output_path, title)
        else:
            print(f"⚠️  Skipped: {input_file} (not found)")
    
    print("\n🎉 Done! Sample PDFs are ready in the demo/ folder.")


if __name__ == "__main__":
    main()
