"""
Organization and facility schemas.
"""

from datetime import date, datetime
from typing import Optional, List

from pydantic import BaseModel, Field

from carboniq.models.organization import IndustryType, BoundaryApproach, FacilityType


class OrganizationCreate(BaseModel):
    """Schema for creating an organization."""
    name: str = Field(..., min_length=1, max_length=255)
    legal_name: Optional[str] = None
    industry: IndustryType
    sub_industry: Optional[str] = None
    description: Optional[str] = None
    website: Optional[str] = None
    headquarters_address: Optional[str] = None
    country: str = Field(..., min_length=2, max_length=100)
    region: Optional[str] = None
    annual_revenue: Optional[float] = None
    revenue_currency: str = "USD"
    fiscal_year_end_month: int = Field(12, ge=1, le=12)
    total_employees: Optional[int] = None
    boundary_approach: BoundaryApproach = BoundaryApproach.OPERATIONAL_CONTROL
    base_year: Optional[int] = None
    base_year_emissions: Optional[float] = None


class OrganizationUpdate(BaseModel):
    """Schema for updating an organization."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    legal_name: Optional[str] = None
    industry: Optional[IndustryType] = None
    sub_industry: Optional[str] = None
    description: Optional[str] = None
    website: Optional[str] = None
    headquarters_address: Optional[str] = None
    country: Optional[str] = None
    region: Optional[str] = None
    annual_revenue: Optional[float] = None
    revenue_currency: Optional[str] = None
    fiscal_year_end_month: Optional[int] = None
    total_employees: Optional[int] = None
    boundary_approach: Optional[BoundaryApproach] = None
    base_year: Optional[int] = None
    base_year_emissions: Optional[float] = None


class OrganizationResponse(BaseModel):
    """Schema for organization response."""
    id: str
    name: str
    legal_name: Optional[str]
    industry: IndustryType
    sub_industry: Optional[str]
    description: Optional[str]
    website: Optional[str]
    headquarters_address: Optional[str]
    country: str
    region: Optional[str]
    annual_revenue: Optional[float]
    revenue_currency: str
    fiscal_year_end_month: int
    total_employees: Optional[int]
    boundary_approach: BoundaryApproach
    base_year: Optional[int]
    base_year_emissions: Optional[float]
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class FacilityCreate(BaseModel):
    """Schema for creating a facility."""
    name: str = Field(..., min_length=1, max_length=255)
    facility_type: FacilityType
    description: Optional[str] = None
    address: str
    city: str
    state_province: Optional[str] = None
    postal_code: Optional[str] = None
    country: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    floor_area: Optional[float] = None
    floor_area_unit: str = "sqm"
    occupancy: Optional[int] = None
    operating_hours_per_week: Optional[float] = None
    ownership_percentage: float = 100.0
    is_leased: bool = False
    electricity_grid_region: Optional[str] = None


class FacilityResponse(BaseModel):
    """Schema for facility response."""
    id: str
    organization_id: str
    name: str
    facility_type: FacilityType
    description: Optional[str]
    address: str
    city: str
    state_province: Optional[str]
    postal_code: Optional[str]
    country: str
    latitude: Optional[float]
    longitude: Optional[float]
    floor_area: Optional[float]
    floor_area_unit: str
    occupancy: Optional[int]
    operating_hours_per_week: Optional[float]
    ownership_percentage: float
    is_leased: bool
    electricity_grid_region: Optional[str]
    grid_emission_factor: Optional[float]
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
