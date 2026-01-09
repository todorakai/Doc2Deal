"""Deal management service."""
from datetime import datetime, date
from decimal import Decimal
from typing import List, Optional
from supabase import Client
from models.deal import Deal, DealCreate, DealSummary, InterestRate
from models.covenant import Covenant, CovenantCreate
from models.reporting import ReportingDate, ReportingDateCreate
from models.document import Document, DocumentCreate
from services.cerebras_client import ExtractionResult


class DealService:
    """Service for managing deals in Supabase."""
    
    def __init__(self, supabase: Client):
        self.db = supabase
    
    async def create_document(self, doc: DocumentCreate) -> Document:
        """Create a document record."""
        result = self.db.table("documents").insert({
            "filename": doc.filename,
            "file_size": doc.file_size,
            "mime_type": doc.mime_type,
            "storage_path": doc.storage_path,
            "raw_text": doc.raw_text,
        }).execute()
        
        data = result.data[0]
        return Document(
            id=data["id"],
            filename=data["filename"],
            file_size=data["file_size"],
            mime_type=data["mime_type"],
            storage_path=data.get("storage_path"),
            raw_text=data.get("raw_text"),
            created_at=datetime.fromisoformat(data["created_at"].replace("Z", "+00:00"))
        )
    
    async def create_deal_from_extraction(
        self, 
        extraction: ExtractionResult, 
        document_id: str
    ) -> Deal:
        """
        Create a deal from extraction results.
        
        Args:
            extraction: AI or rule-based extraction result
            document_id: ID of the source document
            
        Returns:
            Created Deal object
        """
        # Parse dates
        maturity_date = self._parse_date(extraction.maturity_date)
        signing_date = self._parse_date(extraction.signing_date)
        availability_date = self._parse_date(extraction.availability_date)
        
        # Insert deal
        deal_data = {
            "document_id": document_id,
            "borrower_name": extraction.borrower_name or "Unknown Borrower",
            "facility_type": extraction.facility_type,
            "loan_amount": float(extraction.loan_amount) if extraction.loan_amount else 0,
            "currency": extraction.currency,
            "interest_rate": extraction.interest_rate,
            "maturity_date": maturity_date.isoformat() if maturity_date else None,
            "signing_date": signing_date.isoformat() if signing_date else None,
            "availability_date": availability_date.isoformat() if availability_date else None,
            "ai_extracted": extraction.ai_extracted,
        }
        
        result = self.db.table("deals").insert(deal_data).execute()
        deal_row = result.data[0]
        deal_id = deal_row["id"]
        
        # Insert covenants
        covenants = []
        for cov_data in extraction.covenants:
            cov = await self._create_covenant(deal_id, cov_data)
            covenants.append(cov)
        
        # Insert reporting dates
        reporting_dates = []
        for rep_data in extraction.reporting_dates:
            rep = await self._create_reporting_date(deal_id, rep_data)
            if rep:
                reporting_dates.append(rep)
        
        return self._row_to_deal(deal_row, covenants, reporting_dates)
    
    async def _create_covenant(self, deal_id: str, cov_data: dict) -> Covenant:
        """Create a covenant record."""
        next_test_date = self._parse_date(cov_data.get("next_test_date"))
        
        # Validate test_frequency against allowed values
        valid_frequencies = {'quarterly', 'annually', 'monthly', 'semi-annually'}
        test_frequency = cov_data.get("test_frequency")
        if test_frequency and test_frequency not in valid_frequencies:
            test_frequency = None  # Default to NULL if invalid
        
        result = self.db.table("covenants").insert({
            "deal_id": deal_id,
            "name": cov_data.get("name", "Unknown Covenant"),
            "type": cov_data.get("type", "financial"),
            "description": cov_data.get("description"),
            "threshold_value": cov_data.get("threshold_value"),
            "threshold_operator": cov_data.get("threshold_operator"),
            "threshold_max": cov_data.get("threshold_max"),
            "test_frequency": test_frequency,
            "next_test_date": next_test_date.isoformat() if next_test_date else None,
            "cure_period_days": cov_data.get("cure_period_days", 30),
        }).execute()
        
        row = result.data[0]
        return self._row_to_covenant(row)
    
    async def _create_reporting_date(self, deal_id: str, rep_data: dict) -> Optional[ReportingDate]:
        """Create a reporting date record."""
        due_date = self._parse_date(rep_data.get("due_date"))
        if not due_date:
            return None
        
        result = self.db.table("reporting_dates").insert({
            "deal_id": deal_id,
            "report_type": rep_data.get("report_type", "Financial Statements"),
            "due_date": due_date.isoformat(),
            "frequency": rep_data.get("frequency"),
            "description": rep_data.get("description"),
        }).execute()
        
        row = result.data[0]
        return self._row_to_reporting_date(row)
    
    async def get_deal(self, deal_id: str) -> Optional[Deal]:
        """Get a deal by ID with all related data."""
        # Get deal
        result = self.db.table("deals").select("*").eq("id", deal_id).execute()
        if not result.data:
            return None
        
        deal_row = result.data[0]
        
        # Get covenants
        cov_result = self.db.table("covenants").select("*").eq("deal_id", deal_id).execute()
        covenants = [self._row_to_covenant(row) for row in cov_result.data]
        
        # Get reporting dates
        rep_result = self.db.table("reporting_dates").select("*").eq("deal_id", deal_id).execute()
        reporting_dates = [self._row_to_reporting_date(row) for row in rep_result.data]
        
        return self._row_to_deal(deal_row, covenants, reporting_dates)
    
    async def list_deals(self, search: Optional[str] = None) -> List[DealSummary]:
        """
        List all deals with optional search filter.
        
        Args:
            search: Optional search string to filter by borrower name or facility type
            
        Returns:
            List of deal summaries
        """
        query = self.db.table("deals").select(
            "id, borrower_name, facility_type, loan_amount, currency, status, created_at"
        ).order("created_at", desc=True)
        
        if search:
            # Search in borrower_name or facility_type (case-insensitive)
            query = query.or_(
                f"borrower_name.ilike.%{search}%,facility_type.ilike.%{search}%"
            )
        
        result = query.execute()
        
        return [
            DealSummary(
                id=row["id"],
                borrower_name=row["borrower_name"],
                facility_type=row.get("facility_type"),
                loan_amount=Decimal(str(row["loan_amount"])),
                currency=row["currency"],
                status=row["status"],
                created_at=datetime.fromisoformat(row["created_at"].replace("Z", "+00:00"))
            )
            for row in result.data
        ]
    
    async def delete_deal(self, deal_id: str) -> bool:
        """
        Delete a deal and all related data.
        
        Args:
            deal_id: ID of deal to delete
            
        Returns:
            True if deleted, False if not found
        """
        # Check if exists
        result = self.db.table("deals").select("id").eq("id", deal_id).execute()
        if not result.data:
            return False
        
        # Delete (cascades to covenants, reporting_dates)
        self.db.table("deals").delete().eq("id", deal_id).execute()
        return True
    
    def _parse_date(self, date_str: Optional[str]) -> Optional[date]:
        """Parse date string to date object."""
        if not date_str:
            return None
        try:
            # Try ISO format first
            return date.fromisoformat(date_str)
        except ValueError:
            pass
        
        # Try common formats
        formats = ["%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%d-%m-%Y"]
        for fmt in formats:
            try:
                return datetime.strptime(date_str, fmt).date()
            except ValueError:
                continue
        return None
    
    def _row_to_deal(
        self, 
        row: dict, 
        covenants: List[Covenant] = None, 
        reporting_dates: List[ReportingDate] = None
    ) -> Deal:
        """Convert database row to Deal model."""
        interest_rate_data = row.get("interest_rate", {})
        if isinstance(interest_rate_data, str):
            import json
            interest_rate_data = json.loads(interest_rate_data)
        
        return Deal(
            id=row["id"],
            document_id=row.get("document_id"),
            borrower_name=row["borrower_name"],
            facility_type=row.get("facility_type"),
            loan_amount=Decimal(str(row["loan_amount"])),
            currency=row["currency"],
            interest_rate=InterestRate(**interest_rate_data),
            maturity_date=self._parse_date(row.get("maturity_date")),
            signing_date=self._parse_date(row.get("signing_date")),
            availability_date=self._parse_date(row.get("availability_date")),
            status=row.get("status", "active"),
            ai_extracted=row.get("ai_extracted", True),
            created_at=datetime.fromisoformat(row["created_at"].replace("Z", "+00:00")),
            updated_at=datetime.fromisoformat(row["updated_at"].replace("Z", "+00:00")),
            covenants=covenants or [],
            reporting_dates=reporting_dates or [],
        )
    
    def _row_to_covenant(self, row: dict) -> Covenant:
        """Convert database row to Covenant model."""
        return Covenant(
            id=row["id"],
            deal_id=row["deal_id"],
            name=row["name"],
            type=row["type"],
            description=row.get("description"),
            threshold_value=Decimal(str(row["threshold_value"])) if row.get("threshold_value") else None,
            threshold_operator=row.get("threshold_operator"),
            threshold_max=Decimal(str(row["threshold_max"])) if row.get("threshold_max") else None,
            test_frequency=row.get("test_frequency"),
            next_test_date=self._parse_date(row.get("next_test_date")),
            cure_period_days=row.get("cure_period_days", 30),
            created_at=datetime.fromisoformat(row["created_at"].replace("Z", "+00:00")),
        )
    
    def _row_to_reporting_date(self, row: dict) -> ReportingDate:
        """Convert database row to ReportingDate model."""
        return ReportingDate(
            id=row["id"],
            deal_id=row["deal_id"],
            report_type=row["report_type"],
            due_date=self._parse_date(row["due_date"]),
            frequency=row.get("frequency"),
            description=row.get("description"),
            created_at=datetime.fromisoformat(row["created_at"].replace("Z", "+00:00")),
        )
