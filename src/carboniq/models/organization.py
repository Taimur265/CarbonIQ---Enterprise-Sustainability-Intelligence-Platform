"""
Organization, Facility, and Department models.
"""

from datetime import date
from typing import Optional, List

from sqlalchemy import String, Text, Float, Integer, ForeignKey, Enum as SQLEnum, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
import enum

from carboniq.models.base import BaseModel


class IndustryType(str, enum.Enum):
    """Industry classification types."""
    MANUFACTURING = "manufacturing"
    TECHNOLOGY = "technology"
    RETAIL = "retail"
    HEALTHCARE = "healthcare"
    FINANCIAL_SERVICES = "financial_services"
    ENERGY = "energy"
    TRANSPORTATION = "transportation"
    REAL_ESTATE = "real_estate"
    AGRICULTURE = "agriculture"
    CONSTRUCTION = "construction"
    HOSPITALITY = "hospitality"
    EDUCATION = "education"
    OTHER = "other"


class BoundaryApproach(str, enum.Enum):
    """GHG Protocol organizational boundary approaches."""
    EQUITY_SHARE = "equity_share"
    FINANCIAL_CONTROL = "financial_control"
    OPERATIONAL_CONTROL = "operational_control"


class Organization(BaseModel):
    """Organization/Company entity."""

    __tablename__ = "organizations"

    # Basic Information
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    legal_name: Mapped[Optional[str]] = mapped_column(String(255))
    industry: Mapped[IndustryType] = mapped_column(SQLEnum(IndustryType), nullable=False)
    sub_industry: Mapped[Optional[str]] = mapped_column(String(100))
    description: Mapped[Optional[str]] = mapped_column(Text)

    # Contact Information
    website: Mapped[Optional[str]] = mapped_column(String(255))
    headquarters_address: Mapped[Optional[str]] = mapped_column(Text)
    country: Mapped[str] = mapped_column(String(100), nullable=False)
    region: Mapped[Optional[str]] = mapped_column(String(100))

    # Financial Information
    annual_revenue: Mapped[Optional[float]] = mapped_column(Float)
    revenue_currency: Mapped[str] = mapped_column(String(3), default="USD")
    fiscal_year_end_month: Mapped[int] = mapped_column(Integer, default=12)

    # Employee Information
    total_employees: Mapped[Optional[int]] = mapped_column(Integer)

    # GHG Protocol Settings
    boundary_approach: Mapped[BoundaryApproach] = mapped_column(
        SQLEnum(BoundaryApproach),
        default=BoundaryApproach.OPERATIONAL_CONTROL
    )
    base_year: Mapped[Optional[int]] = mapped_column(Integer)
    base_year_emissions: Mapped[Optional[float]] = mapped_column(Float)  # tCO2e

    # Reporting Settings
    reporting_period_start: Mapped[Optional[date]] = mapped_column()
    reporting_period_end: Mapped[Optional[date]] = mapped_column()

    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    # Relationships
    facilities: Mapped[List["Facility"]] = relationship(
        "Facility",
        back_populates="organization",
        cascade="all, delete-orphan"
    )
    departments: Mapped[List["Department"]] = relationship(
        "Department",
        back_populates="organization",
        cascade="all, delete-orphan"
    )


class FacilityType(str, enum.Enum):
    """Types of facilities."""
    OFFICE = "office"
    MANUFACTURING = "manufacturing"
    WAREHOUSE = "warehouse"
    DATA_CENTER = "data_center"
    RETAIL = "retail"
    LABORATORY = "laboratory"
    MIXED_USE = "mixed_use"
    OTHER = "other"


class Facility(BaseModel):
    """Physical facility/site entity."""

    __tablename__ = "facilities"

    # Organization relationship
    organization_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Basic Information
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    facility_type: Mapped[FacilityType] = mapped_column(SQLEnum(FacilityType), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)

    # Location
    address: Mapped[str] = mapped_column(Text, nullable=False)
    city: Mapped[str] = mapped_column(String(100), nullable=False)
    state_province: Mapped[Optional[str]] = mapped_column(String(100))
    postal_code: Mapped[Optional[str]] = mapped_column(String(20))
    country: Mapped[str] = mapped_column(String(100), nullable=False)
    latitude: Mapped[Optional[float]] = mapped_column(Float)
    longitude: Mapped[Optional[float]] = mapped_column(Float)

    # Facility Details
    floor_area: Mapped[Optional[float]] = mapped_column(Float)  # square meters
    floor_area_unit: Mapped[str] = mapped_column(String(10), default="sqm")
    occupancy: Mapped[Optional[int]] = mapped_column(Integer)
    operating_hours_per_week: Mapped[Optional[float]] = mapped_column(Float)

    # Ownership
    ownership_percentage: Mapped[float] = mapped_column(Float, default=100.0)
    is_leased: Mapped[bool] = mapped_column(Boolean, default=False)

    # Energy Grid Information
    electricity_grid_region: Mapped[Optional[str]] = mapped_column(String(100))
    grid_emission_factor: Mapped[Optional[float]] = mapped_column(Float)  # kgCO2e/kWh

    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    # Relationships
    organization: Mapped["Organization"] = relationship(
        "Organization",
        back_populates="facilities"
    )


class Department(BaseModel):
    """Organizational department/business unit."""

    __tablename__ = "departments"

    # Organization relationship
    organization_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Basic Information
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    code: Mapped[Optional[str]] = mapped_column(String(50))
    description: Mapped[Optional[str]] = mapped_column(Text)

    # Hierarchy
    parent_department_id: Mapped[Optional[str]] = mapped_column(
        String(36),
        ForeignKey("departments.id", ondelete="SET NULL")
    )

    # Details
    employee_count: Mapped[Optional[int]] = mapped_column(Integer)
    budget_allocation: Mapped[Optional[float]] = mapped_column(Float)

    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    # Relationships
    organization: Mapped["Organization"] = relationship(
        "Organization",
        back_populates="departments"
    )
