"""Export data models."""
from typing import Optional
from pydantic import BaseModel


class TermSheet(BaseModel):
    """Term sheet data for display and export."""
    deal_id: str
    borrower_name: str
    facility_type: Optional[str]
    loan_amount: str  # Formatted with currency
    currency: str
    base_rate: Optional[str] = None
    margin: Optional[str] = None
    all_in_rate: Optional[str] = None
    maturity_date: Optional[str] = None
    signing_date: Optional[str] = None
    availability_date: Optional[str] = None
    covenants_summary: list[dict]
    reporting_summary: list[dict]


class TradePack(BaseModel):
    """Trade pack export result."""
    csv_content: bytes
    pdf_content: bytes
    filename_base: str


class ExportUrls(BaseModel):
    """URLs for downloading exported files."""
    csv_url: str
    pdf_url: str
