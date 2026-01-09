"""PDF parsing service using pdfplumber."""
import io
from typing import Optional
import pdfplumber
from models.document import ParsedDocument
from config import get_settings


class PDFParseError(Exception):
    """Exception raised when PDF parsing fails."""
    pass


class FileTooLargeError(Exception):
    """Exception raised when file exceeds size limit."""
    pass


class PDFParserService:
    """Service for parsing PDF documents and extracting text."""
    
    def __init__(self):
        self.settings = get_settings()
    
    def validate_file_size(self, file_bytes: bytes) -> bool:
        """
        Validate that file size is within limits.
        
        Args:
            file_bytes: Raw file bytes
            
        Returns:
            True if file size is valid
            
        Raises:
            FileTooLargeError: If file exceeds max size
        """
        file_size = len(file_bytes)
        max_size = self.settings.max_file_size_bytes
        
        if file_size > max_size:
            raise FileTooLargeError(
                f"File size ({file_size / (1024*1024):.2f}MB) exceeds "
                f"maximum allowed size ({self.settings.max_file_size_mb}MB)"
            )
        return True
    
    def parse(self, file_bytes: bytes) -> ParsedDocument:
        """
        Parse PDF and extract text content.
        
        Args:
            file_bytes: Raw PDF file bytes
            
        Returns:
            ParsedDocument with extracted text and metadata
            
        Raises:
            FileTooLargeError: If file exceeds size limit
            PDFParseError: If PDF cannot be parsed
        """
        # Validate file size first
        self.validate_file_size(file_bytes)
        
        try:
            # Open PDF from bytes
            pdf_stream = io.BytesIO(file_bytes)
            
            with pdfplumber.open(pdf_stream) as pdf:
                # Extract text from all pages
                text_parts = []
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text_parts.append(page_text)
                
                full_text = "\n\n".join(text_parts)
                
                # Extract metadata
                metadata = {
                    "page_count": len(pdf.pages),
                    "pdf_info": pdf.metadata or {}
                }
                
                return ParsedDocument(
                    text=full_text,
                    page_count=len(pdf.pages),
                    metadata=metadata
                )
                
        except pdfplumber.pdfminer.pdfparser.PDFSyntaxError as e:
            raise PDFParseError(f"Invalid PDF format: {str(e)}")
        except Exception as e:
            raise PDFParseError(f"Failed to parse PDF: {str(e)}")
    
    def extract_sections(self, text: str) -> dict[str, str]:
        """
        Split document text into logical sections.
        
        Common LMA loan document sections:
        - Definitions
        - Facility
        - Purpose
        - Conditions Precedent
        - Representations
        - Covenants (Financial, Information, General)
        - Events of Default
        - Fees
        - Interest
        
        Args:
            text: Full document text
            
        Returns:
            Dictionary mapping section names to content
        """
        sections = {}
        
        # Common section headers in LMA documents
        section_patterns = [
            "DEFINITIONS",
            "THE FACILITY", 
            "FACILITY",
            "PURPOSE",
            "CONDITIONS PRECEDENT",
            "REPRESENTATIONS",
            "UNDERTAKINGS",
            "COVENANTS",
            "FINANCIAL COVENANTS",
            "INFORMATION UNDERTAKINGS",
            "EVENTS OF DEFAULT",
            "FEES",
            "INTEREST",
            "REPAYMENT",
            "PREPAYMENT",
            "PAYMENTS",
            "GUARANTEE",
            "SECURITY",
        ]
        
        # Simple section extraction - find headers and capture content
        lines = text.split("\n")
        current_section = "PREAMBLE"
        current_content = []
        
        for line in lines:
            line_upper = line.strip().upper()
            
            # Check if this line is a section header
            is_header = False
            for pattern in section_patterns:
                if line_upper.startswith(pattern) or line_upper == pattern:
                    # Save previous section
                    if current_content:
                        sections[current_section] = "\n".join(current_content)
                    
                    # Start new section
                    current_section = pattern
                    current_content = []
                    is_header = True
                    break
            
            if not is_header:
                current_content.append(line)
        
        # Save last section
        if current_content:
            sections[current_section] = "\n".join(current_content)
        
        return sections
