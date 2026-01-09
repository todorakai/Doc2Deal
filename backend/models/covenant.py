"""Covenant data models."""
from datetime import date, datetime
from decimal import Decimal
from typing import Optional, Literal
from pydantic import BaseModel, Field


CovenantType = Literal["financial", "operational", "reporting"]
ThresholdOperator = Literal["gte", "lte", "eq", "between"]
TestFrequency = Literal["quarterly", "annually", "monthly", "semi-annually"]
BreachStatus = Literal["compliant", "warning", "breach"]


class CovenantCreate(BaseModel):
    """Model for creating a covenant."""
    deal_id: str
    name: str
    type: CovenantType
    description: Optional[str] = None
    threshold_value: Optional[Decimal] = None
    threshold_operator: Optional[ThresholdOperator] = None
    threshold_max: Optional[Decimal] = None
    test_frequency: Optional[TestFrequency] = None
    next_test_date: Optional[date] = None
    cure_period_days: Optional[int] = 30


class Covenant(BaseModel):
    """Full covenant model."""
    id: str
    deal_id: str
    name: str
    type: CovenantType
    description: Optional[str] = None
    threshold_value: Optional[Decimal] = None
    threshold_operator: Optional[ThresholdOperator] = None
    threshold_max: Optional[Decimal] = None
    test_frequency: Optional[TestFrequency] = None
    next_test_date: Optional[date] = None
    cure_period_days: Optional[int] = 30
    created_at: datetime
    
    class Config:
        from_attributes = True


class CovenantStatus(BaseModel):
    """Covenant with compliance status."""
    covenant: Covenant
    status: BreachStatus = "compliant"
    days_until_test: Optional[int] = None
    simulated_value: Optional[Decimal] = None
    remediation_steps: list[str] = Field(default_factory=list)


class CovenantSimulation(BaseModel):
    """Model for covenant simulation request."""
    covenant_id: str
    simulated_value: Decimal


class SimulationRequest(BaseModel):
    """Request model for simulating covenant breaches."""
    metrics: dict[str, Decimal] = Field(
        default_factory=dict,
        description="Map of covenant names to simulated values"
    )
