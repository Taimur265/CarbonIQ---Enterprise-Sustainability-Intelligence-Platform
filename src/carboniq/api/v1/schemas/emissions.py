"""
Emissions schemas.
"""

from datetime import date, datetime
from typing import Optional, Dict, List

from pydantic import BaseModel, Field

from carboniq.models.emissions import (
    EmissionScope,
    Scope3Category,
    EmissionSourceType,
    CalculationMethod,
)


class EmissionSourceCreate(BaseModel):
    """Schema for creating an emission source."""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    source_type: EmissionSourceType
    scope: EmissionScope
    scope_3_category: Optional[Scope3Category] = None
    facility_id: Optional[str] = None
    calculation_method: CalculationMethod = CalculationMethod.EMISSION_FACTOR
    activity_unit: str
    activity_description: Optional[str] = None


class EmissionRecordCreate(BaseModel):
    """Schema for creating an emission record."""
    emission_source_id: str
    period_start: date
    period_end: date
    activity_value: float
    activity_unit: str
    emission_factor_id: Optional[str] = None
    data_source: Optional[str] = None
    notes: Optional[str] = None


class EmissionRecordResponse(BaseModel):
    """Schema for emission record response."""
    id: str
    organization_id: str
    emission_source_id: str
    emission_factor_id: Optional[str]
    period_start: date
    period_end: date
    activity_value: float
    activity_unit: str
    co2_emissions: float
    ch4_emissions: Optional[float]
    n2o_emissions: Optional[float]
    other_ghg_emissions: Optional[float]
    total_emissions: float
    scope: EmissionScope
    scope_3_category: Optional[Scope3Category]
    biogenic_emissions: Optional[float]
    calculation_method: CalculationMethod
    data_quality_score: Optional[int]
    verified: bool
    created_at: datetime

    class Config:
        from_attributes = True


class EmissionsSummary(BaseModel):
    """Schema for emissions summary."""
    organization_id: str
    reporting_year: int
    scope_1_total: float
    scope_2_location_total: float
    scope_2_market_total: float
    scope_3_total: float
    total_emissions_location: float
    total_emissions_market: float
    scope_3_by_category: Dict[str, float]
    year_over_year_change: Optional[float]
    intensity_metrics: Dict[str, float]


class CalculationRequest(BaseModel):
    """Schema for emission calculation request."""
    calculation_type: str  # stationary_combustion, mobile_combustion, electricity, etc.
    parameters: Dict


class CalculationResponse(BaseModel):
    """Schema for emission calculation response."""
    co2_kg: Optional[float] = None
    ch4_kg: Optional[float] = None
    n2o_kg: Optional[float] = None
    co2e_kg: float
    co2e_tonnes: float
    scope: str
    scope_3_category: Optional[str] = None
    method: str
    additional_data: Optional[Dict] = None


class BulkEmissionUpload(BaseModel):
    """Schema for bulk emission data upload."""
    records: List[EmissionRecordCreate]
    validate_only: bool = False


class EmissionBreakdown(BaseModel):
    """Schema for emission breakdown response."""
    by_scope: Dict[str, float]
    by_source_type: Dict[str, float]
    by_facility: Dict[str, float]
    by_month: Dict[str, float]


class EmissionTrend(BaseModel):
    """Schema for emission trend data."""
    period: str
    value: float
    change_from_previous: Optional[float] = None
    change_percent: Optional[float] = None
