"""Document upload and processing endpoints."""
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from supabase import Client
from services.parser import PDFParserService, PDFParseError, FileTooLargeError
from services.cerebras_client import CerebrasClient, RuleBasedExtractor
from services.deal_service import DealService
from services.supabase_client import get_supabase_client
from models.document import DocumentCreate
from models.deal import Deal

router = APIRouter(prefix="/api/documents", tags=["documents"])


def get_deal_service(db: Client = Depends(get_supabase_client)) -> DealService:
    return DealService(db)


@router.post("/upload", response_model=Deal)
async def upload_document(
    file: UploadFile = File(...),
    deal_service: DealService = Depends(get_deal_service)
):
    """
    Upload a PDF or TXT loan document and extract deal data.
    
    The document is parsed, analyzed by AI, and stored with extracted
    deal information including covenants and reporting dates.
    """
    filename_lower = file.filename.lower()
    
    # Validate file type
    if not (filename_lower.endswith('.pdf') or filename_lower.endswith('.txt')):
        raise HTTPException(
            status_code=400,
            detail="Invalid file type. Only PDF and TXT files are accepted."
        )
    
    # Read file content
    file_bytes = await file.read()
    
    # Parse based on file type
    if filename_lower.endswith('.txt'):
        # Direct text file - decode and use as-is
        try:
            document_text = file_bytes.decode('utf-8')
        except UnicodeDecodeError:
            document_text = file_bytes.decode('latin-1')
        
        class ParsedText:
            def __init__(self, text):
                self.text = text
                self.is_empty = not text.strip()
        
        parsed_doc = ParsedText(document_text)
    else:
        # Parse PDF
        parser = PDFParserService()
        try:
            parsed_doc = parser.parse(file_bytes)
        except FileTooLargeError as e:
            raise HTTPException(status_code=413, detail=str(e))
        except PDFParseError as e:
            raise HTTPException(status_code=422, detail=str(e))
    
    if parsed_doc.is_empty:
        raise HTTPException(
            status_code=422,
            detail="Could not extract text from document. The file may be empty or corrupted."
        )
    
    # Create document record
    doc = await deal_service.create_document(DocumentCreate(
        filename=file.filename,
        file_size=len(file_bytes),
        mime_type="application/pdf",
        raw_text=parsed_doc.text[:50000]  # Store first 50k chars
    ))
    
    # Extract deal data using AI
    cerebras = CerebrasClient()
    extraction = await cerebras.extract_deal_data(parsed_doc.text)
    
    # Fall back to rule-based if AI failed
    if not extraction.ai_extracted or not extraction.borrower_name:
        rule_extractor = RuleBasedExtractor()
        rule_result = rule_extractor.extract(parsed_doc.text)
        
        # Merge results - prefer AI results where available
        if not extraction.borrower_name:
            extraction.borrower_name = rule_result.borrower_name
        if not extraction.loan_amount:
            extraction.loan_amount = rule_result.loan_amount
        if not extraction.covenants:
            extraction.covenants = rule_result.covenants
        extraction.ai_extracted = extraction.ai_extracted or False
    
    # Create deal from extraction
    deal = await deal_service.create_deal_from_extraction(extraction, doc.id)
    
    return deal
