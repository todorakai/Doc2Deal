"""Reporting date data models."""
from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel


class ReportingDateCreate(BaseModel):
    """Model for creating a reporting date."""
    deal_id: str
    report_type: str
    due_date: date
    frequency: Optional[str] = None
    description: Optional[str] = None


class ReportingDate(BaseModel):
    """Full reporting date model."""
    id: str
    deal_id: str
    report_type: str
    due_date: date
    frequency: Optional[str] = None
    description: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True
