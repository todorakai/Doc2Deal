"""Deal data models."""
from datetime import date, datetime
from decimal import Decimal
from typing import Optional, List
from pydantic import BaseModel, Field


class InterestRate(BaseModel):
    """Interest rate structure."""
    base_rate: Optional[str] = Field(default="SOFR", description="Base rate type (SOFR, LIBOR, etc.)")
    margin: Optional[float] = Field(default=0.0, description="Margin in basis points")
    all_in_rate: Optional[float] = Field(default=None, description="All-in rate if specified")
    floor: Optional[float] = Field(default=None, description="Interest rate floor")


class DealCreate(BaseModel):
    """Model for creating a new deal."""
    document_id: str
    borrower_name: str
    facility_type: Optional[str] = None
    loan_amount: Decimal
    currency: str = "USD"
    interest_rate: InterestRate = Field(default_factory=InterestRate)
    maturity_date: Optional[date] = None
    signing_date: Optional[date] = None
    availability_date: Optional[date] = None
    ai_extracted: bool = True


class DealUpdate(BaseModel):
    """Model for updating a deal."""
    borrower_name: Optional[str] = None
    facility_type: Optional[str] = None
    loan_amount: Optional[Decimal] = None
    currency: Optional[str] = None
    interest_rate: Optional[InterestRate] = None
    maturity_date: Optional[date] = None
    status: Optional[str] = None


class Deal(BaseModel):
    """Full deal model with all fields."""
    id: str
    document_id: Optional[str] = None
    borrower_name: str
    facility_type: Optional[str] = None
    loan_amount: Decimal
    currency: str = "USD"
    interest_rate: InterestRate = Field(default_factory=InterestRate)
    maturity_date: Optional[date] = None
    signing_date: Optional[date] = None
    availability_date: Optional[date] = None
    status: str = "active"
    ai_extracted: bool = True
    created_at: datetime
    updated_at: datetime
    
    # Related data (populated separately)
    covenants: List["Covenant"] = Field(default_factory=list)
    reporting_dates: List["ReportingDate"] = Field(default_factory=list)
    
    class Config:
        from_attributes = True


class DealSummary(BaseModel):
    """Lightweight deal summary for list views."""
    id: str
    borrower_name: str
    facility_type: Optional[str] = None
    loan_amount: Decimal
    currency: str
    status: str
    created_at: datetime


# Forward references
from .covenant import Covenant
from .reporting import ReportingDate
Deal.model_rebuild()
