"""
Core emissions tracking models.
"""

from datetime import date, datetime
from typing import Optional

from sqlalchemy import String, Text, Float, Integer, ForeignKey, Enum as SQLEnum, Boolean, Date
from sqlalchemy.orm import Mapped, mapped_column, relationship
import enum

from carboniq.models.base import BaseModel


class EmissionScope(str, enum.Enum):
    """GHG Protocol emission scopes."""
    SCOPE_1 = "scope_1"
    SCOPE_2_LOCATION = "scope_2_location"
    SCOPE_2_MARKET = "scope_2_market"
    SCOPE_3 = "scope_3"


class Scope3Category(str, enum.Enum):
    """GHG Protocol Scope 3 categories."""
    PURCHASED_GOODS_SERVICES = "1_purchased_goods_services"
    CAPITAL_GOODS = "2_capital_goods"
    FUEL_ENERGY_ACTIVITIES = "3_fuel_energy_activities"
    UPSTREAM_TRANSPORTATION = "4_upstream_transportation"
    WASTE_OPERATIONS = "5_waste_operations"
    BUSINESS_TRAVEL = "6_business_travel"
    EMPLOYEE_COMMUTING = "7_employee_commuting"
    UPSTREAM_LEASED_ASSETS = "8_upstream_leased_assets"
    DOWNSTREAM_TRANSPORTATION = "9_downstream_transportation"
    PROCESSING_SOLD_PRODUCTS = "10_processing_sold_products"
    USE_OF_SOLD_PRODUCTS = "11_use_of_sold_products"
    END_OF_LIFE_TREATMENT = "12_end_of_life_treatment"
    DOWNSTREAM_LEASED_ASSETS = "13_downstream_leased_assets"
    FRANCHISES = "14_franchises"
    INVESTMENTS = "15_investments"


class EmissionSourceType(str, enum.Enum):
    """Types of emission sources."""
    STATIONARY_COMBUSTION = "stationary_combustion"
    MOBILE_COMBUSTION = "mobile_combustion"
    PROCESS_EMISSIONS = "process_emissions"
    FUGITIVE_EMISSIONS = "fugitive_emissions"
    PURCHASED_ELECTRICITY = "purchased_electricity"
    PURCHASED_HEAT = "purchased_heat"
    PURCHASED_STEAM = "purchased_steam"
    PURCHASED_COOLING = "purchased_cooling"
    TRANSPORTATION = "transportation"
    WASTE = "waste"
    WATER = "water"
    PURCHASED_GOODS = "purchased_goods"
    OTHER = "other"


class CalculationMethod(str, enum.Enum):
    """Emission calculation methods."""
    EMISSION_FACTOR = "emission_factor"
    MASS_BALANCE = "mass_balance"
    DIRECT_MEASUREMENT = "direct_measurement"
    ENGINEERING_ESTIMATE = "engineering_estimate"
    SPEND_BASED = "spend_based"
    AVERAGE_DATA = "average_data"
    SUPPLIER_SPECIFIC = "supplier_specific"


class EmissionSource(BaseModel):
    """Emission source definition."""

    __tablename__ = "emission_sources"

    # Organization relationship
    organization_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Facility relationship (optional)
    facility_id: Mapped[Optional[str]] = mapped_column(
        String(36),
        ForeignKey("facilities.id", ondelete="SET NULL"),
        index=True
    )

    # Source identification
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)
    source_type: Mapped[EmissionSourceType] = mapped_column(
        SQLEnum(EmissionSourceType),
        nullable=False
    )

    # GHG Classification
    scope: Mapped[EmissionScope] = mapped_column(SQLEnum(EmissionScope), nullable=False)
    scope_3_category: Mapped[Optional[Scope3Category]] = mapped_column(SQLEnum(Scope3Category))

    # Calculation settings
    calculation_method: Mapped[CalculationMethod] = mapped_column(
        SQLEnum(CalculationMethod),
        default=CalculationMethod.EMISSION_FACTOR
    )
    default_emission_factor_id: Mapped[Optional[str]] = mapped_column(
        String(36),
        ForeignKey("emission_factors.id", ondelete="SET NULL")
    )

    # Activity data settings
    activity_unit: Mapped[str] = mapped_column(String(50), nullable=False)  # e.g., kWh, liters, km
    activity_description: Mapped[Optional[str]] = mapped_column(String(255))

    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class EmissionFactor(BaseModel):
    """Emission factor database entry."""

    __tablename__ = "emission_factors"

    # Identification
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    description: Mapped[Optional[str]] = mapped_column(Text)

    # Source
    source: Mapped[str] = mapped_column(String(100), nullable=False)  # EPA, DEFRA, IEA, etc.
    source_year: Mapped[int] = mapped_column(Integer, nullable=False)
    reference: Mapped[Optional[str]] = mapped_column(Text)

    # Classification
    category: Mapped[str] = mapped_column(String(100), nullable=False)
    subcategory: Mapped[Optional[str]] = mapped_column(String(100))
    region: Mapped[str] = mapped_column(String(100), default="Global")
    country: Mapped[Optional[str]] = mapped_column(String(100))

    # Factor values (kgCO2e per unit)
    co2_factor: Mapped[float] = mapped_column(Float, nullable=False)
    ch4_factor: Mapped[Optional[float]] = mapped_column(Float, default=0)
    n2o_factor: Mapped[Optional[float]] = mapped_column(Float, default=0)
    hfc_factor: Mapped[Optional[float]] = mapped_column(Float, default=0)
    pfc_factor: Mapped[Optional[float]] = mapped_column(Float, default=0)
    sf6_factor: Mapped[Optional[float]] = mapped_column(Float, default=0)
    nf3_factor: Mapped[Optional[float]] = mapped_column(Float, default=0)
    total_factor: Mapped[float] = mapped_column(Float, nullable=False)  # Total CO2e

    # Unit
    activity_unit: Mapped[str] = mapped_column(String(50), nullable=False)  # kWh, liter, kg, etc.
    emission_unit: Mapped[str] = mapped_column(String(20), default="kgCO2e")

    # Validity
    valid_from: Mapped[Optional[date]] = mapped_column(Date)
    valid_to: Mapped[Optional[date]] = mapped_column(Date)

    # Quality
    uncertainty_percentage: Mapped[Optional[float]] = mapped_column(Float)
    data_quality_score: Mapped[Optional[int]] = mapped_column(Integer)  # 1-5

    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class EmissionRecord(BaseModel):
    """Individual emission record/entry."""

    __tablename__ = "emission_records"

    # Organization relationship
    organization_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Source relationship
    emission_source_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("emission_sources.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Emission factor used
    emission_factor_id: Mapped[Optional[str]] = mapped_column(
        String(36),
        ForeignKey("emission_factors.id", ondelete="SET NULL")
    )

    # Time period
    period_start: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    period_end: Mapped[date] = mapped_column(Date, nullable=False)

    # Activity data
    activity_value: Mapped[float] = mapped_column(Float, nullable=False)
    activity_unit: Mapped[str] = mapped_column(String(50), nullable=False)

    # Calculated emissions (tCO2e)
    co2_emissions: Mapped[float] = mapped_column(Float, nullable=False)
    ch4_emissions: Mapped[Optional[float]] = mapped_column(Float, default=0)
    n2o_emissions: Mapped[Optional[float]] = mapped_column(Float, default=0)
    other_ghg_emissions: Mapped[Optional[float]] = mapped_column(Float, default=0)
    total_emissions: Mapped[float] = mapped_column(Float, nullable=False)  # Total tCO2e

    # GHG Classification (denormalized for performance)
    scope: Mapped[EmissionScope] = mapped_column(SQLEnum(EmissionScope), nullable=False)
    scope_3_category: Mapped[Optional[Scope3Category]] = mapped_column(SQLEnum(Scope3Category))

    # Biogenic carbon (separate tracking)
    biogenic_emissions: Mapped[Optional[float]] = mapped_column(Float, default=0)

    # Data quality
    calculation_method: Mapped[CalculationMethod] = mapped_column(SQLEnum(CalculationMethod))
    data_quality_score: Mapped[Optional[int]] = mapped_column(Integer)
    uncertainty_percentage: Mapped[Optional[float]] = mapped_column(Float)
    notes: Mapped[Optional[str]] = mapped_column(Text)

    # Audit trail
    data_source: Mapped[Optional[str]] = mapped_column(String(255))
    uploaded_by_id: Mapped[Optional[str]] = mapped_column(String(36))
    verified: Mapped[bool] = mapped_column(Boolean, default=False)
    verified_by_id: Mapped[Optional[str]] = mapped_column(String(36))
    verified_at: Mapped[Optional[datetime]] = mapped_column()


class ActivityData(BaseModel):
    """Raw activity data before emission calculation."""

    __tablename__ = "activity_data"

    # Organization relationship
    organization_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Source relationship
    emission_source_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("emission_sources.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Time
    timestamp: Mapped[datetime] = mapped_column(nullable=False, index=True)
    period_type: Mapped[str] = mapped_column(String(20), default="monthly")  # hourly, daily, monthly

    # Activity
    value: Mapped[float] = mapped_column(Float, nullable=False)
    unit: Mapped[str] = mapped_column(String(50), nullable=False)

    # Metadata
    data_source: Mapped[str] = mapped_column(String(100), nullable=False)  # manual, api, iot, etc.
    external_reference: Mapped[Optional[str]] = mapped_column(String(255))
    raw_data: Mapped[Optional[str]] = mapped_column(Text)  # Original data JSON

    # Processing status
    is_processed: Mapped[bool] = mapped_column(Boolean, default=False)
    emission_record_id: Mapped[Optional[str]] = mapped_column(String(36))
