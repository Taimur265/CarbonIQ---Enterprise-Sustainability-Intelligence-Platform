"""
Energy consumption and utility tracking models.
"""

from datetime import date, datetime
from typing import Optional

from sqlalchemy import String, Text, Float, Integer, ForeignKey, Enum as SQLEnum, Boolean, Date
from sqlalchemy.orm import Mapped, mapped_column
import enum

from carboniq.models.base import BaseModel


class EnergyType(str, enum.Enum):
    """Types of energy consumption."""
    ELECTRICITY = "electricity"
    NATURAL_GAS = "natural_gas"
    PROPANE = "propane"
    FUEL_OIL = "fuel_oil"
    DIESEL = "diesel"
    DISTRICT_HEATING = "district_heating"
    DISTRICT_COOLING = "district_cooling"
    STEAM = "steam"
    BIOMASS = "biomass"
    SOLAR = "solar"
    WIND = "wind"
    OTHER = "other"


class EnergyConsumption(BaseModel):
    """Energy consumption record."""

    __tablename__ = "energy_consumption"

    # Organization relationship
    organization_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Facility relationship
    facility_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("facilities.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Energy type
    energy_type: Mapped[EnergyType] = mapped_column(SQLEnum(EnergyType), nullable=False)

    # Time period
    period_start: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    period_end: Mapped[date] = mapped_column(Date, nullable=False)

    # Consumption
    consumption_value: Mapped[float] = mapped_column(Float, nullable=False)
    consumption_unit: Mapped[str] = mapped_column(String(20), nullable=False)  # kWh, therms, gallons

    # Cost (optional)
    cost: Mapped[Optional[float]] = mapped_column(Float)
    cost_currency: Mapped[str] = mapped_column(String(3), default="USD")

    # Renewable energy
    renewable_percentage: Mapped[float] = mapped_column(Float, default=0)
    has_rec: Mapped[bool] = mapped_column(Boolean, default=False)  # Renewable Energy Certificate

    # Grid information (for electricity)
    grid_region: Mapped[Optional[str]] = mapped_column(String(100))
    emission_factor_used: Mapped[Optional[float]] = mapped_column(Float)  # kgCO2e/kWh

    # Source
    data_source: Mapped[str] = mapped_column(String(100), default="manual")
    utility_bill_id: Mapped[Optional[str]] = mapped_column(String(36))


class UtilityBill(BaseModel):
    """Utility bill record."""

    __tablename__ = "utility_bills"

    # Organization relationship
    organization_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Facility relationship
    facility_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("facilities.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Bill information
    utility_provider: Mapped[str] = mapped_column(String(255), nullable=False)
    account_number: Mapped[Optional[str]] = mapped_column(String(100))
    bill_number: Mapped[Optional[str]] = mapped_column(String(100))

    # Utility type
    utility_type: Mapped[EnergyType] = mapped_column(SQLEnum(EnergyType), nullable=False)

    # Billing period
    billing_period_start: Mapped[date] = mapped_column(Date, nullable=False)
    billing_period_end: Mapped[date] = mapped_column(Date, nullable=False)
    bill_date: Mapped[date] = mapped_column(Date, nullable=False)

    # Consumption
    total_consumption: Mapped[float] = mapped_column(Float, nullable=False)
    consumption_unit: Mapped[str] = mapped_column(String(20), nullable=False)

    # Demand (for electricity)
    peak_demand: Mapped[Optional[float]] = mapped_column(Float)
    demand_unit: Mapped[Optional[str]] = mapped_column(String(20))

    # Costs
    total_cost: Mapped[float] = mapped_column(Float, nullable=False)
    energy_cost: Mapped[Optional[float]] = mapped_column(Float)
    demand_cost: Mapped[Optional[float]] = mapped_column(Float)
    taxes_fees: Mapped[Optional[float]] = mapped_column(Float)
    currency: Mapped[str] = mapped_column(String(3), default="USD")

    # Document
    document_url: Mapped[Optional[str]] = mapped_column(String(500))
    ocr_processed: Mapped[bool] = mapped_column(Boolean, default=False)
    ocr_confidence: Mapped[Optional[float]] = mapped_column(Float)

    # Status
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)


class MeterReading(BaseModel):
    """Smart meter reading record."""

    __tablename__ = "meter_readings"

    # Organization relationship
    organization_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Facility relationship
    facility_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("facilities.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Meter identification
    meter_id: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    meter_type: Mapped[EnergyType] = mapped_column(SQLEnum(EnergyType), nullable=False)

    # Reading
    timestamp: Mapped[datetime] = mapped_column(nullable=False, index=True)
    reading_value: Mapped[float] = mapped_column(Float, nullable=False)
    reading_unit: Mapped[str] = mapped_column(String(20), nullable=False)

    # Calculated consumption (since last reading)
    consumption: Mapped[Optional[float]] = mapped_column(Float)

    # Power quality (for electricity)
    voltage: Mapped[Optional[float]] = mapped_column(Float)
    frequency: Mapped[Optional[float]] = mapped_column(Float)
    power_factor: Mapped[Optional[float]] = mapped_column(Float)

    # Data quality
    is_estimated: Mapped[bool] = mapped_column(Boolean, default=False)
    data_quality_flag: Mapped[Optional[str]] = mapped_column(String(50))
