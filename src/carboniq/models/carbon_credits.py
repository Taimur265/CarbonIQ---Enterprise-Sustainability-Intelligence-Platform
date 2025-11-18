"""
Carbon credit and offset management models.
"""

from datetime import date
from typing import Optional

from sqlalchemy import String, Text, Float, Integer, ForeignKey, Enum as SQLEnum, Boolean, Date
from sqlalchemy.orm import Mapped, mapped_column
import enum

from carboniq.models.base import BaseModel


class ProjectType(str, enum.Enum):
    """Carbon project types."""
    REFORESTATION = "reforestation"
    AVOIDED_DEFORESTATION = "avoided_deforestation"
    RENEWABLE_ENERGY = "renewable_energy"
    ENERGY_EFFICIENCY = "energy_efficiency"
    METHANE_CAPTURE = "methane_capture"
    COOKSTOVE = "cookstove"
    BLUE_CARBON = "blue_carbon"
    DIRECT_AIR_CAPTURE = "direct_air_capture"
    BIOCHAR = "biochar"
    SOIL_CARBON = "soil_carbon"
    OTHER = "other"


class CreditRegistry(str, enum.Enum):
    """Carbon credit registries."""
    VERRA = "verra"
    GOLD_STANDARD = "gold_standard"
    CAR = "car"  # Climate Action Reserve
    ACR = "acr"  # American Carbon Registry
    PURO = "puro"
    CERCARBONO = "cercarbono"
    OTHER = "other"


class CreditStatus(str, enum.Enum):
    """Credit status."""
    AVAILABLE = "available"
    RESERVED = "reserved"
    RETIRED = "retired"
    CANCELLED = "cancelled"


class CarbonProject(BaseModel):
    """Carbon offset project."""

    __tablename__ = "carbon_projects"

    # Project identification
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    project_id: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    description: Mapped[Optional[str]] = mapped_column(Text)

    # Registry
    registry: Mapped[CreditRegistry] = mapped_column(SQLEnum(CreditRegistry), nullable=False)
    registry_url: Mapped[Optional[str]] = mapped_column(String(500))

    # Project type
    project_type: Mapped[ProjectType] = mapped_column(SQLEnum(ProjectType), nullable=False)
    methodology: Mapped[Optional[str]] = mapped_column(String(255))

    # Location
    country: Mapped[str] = mapped_column(String(100), nullable=False)
    region: Mapped[Optional[str]] = mapped_column(String(100))
    latitude: Mapped[Optional[float]] = mapped_column(Float)
    longitude: Mapped[Optional[float]] = mapped_column(Float)

    # Timeline
    start_date: Mapped[Optional[date]] = mapped_column(Date)
    crediting_period_start: Mapped[Optional[date]] = mapped_column(Date)
    crediting_period_end: Mapped[Optional[date]] = mapped_column(Date)

    # Capacity
    total_credits: Mapped[Optional[float]] = mapped_column(Float)  # tCO2e
    annual_credits: Mapped[Optional[float]] = mapped_column(Float)  # tCO2e/year

    # Quality indicators
    additionality_score: Mapped[Optional[float]] = mapped_column(Float)  # 0-100
    permanence_score: Mapped[Optional[float]] = mapped_column(Float)  # 0-100
    co_benefits_score: Mapped[Optional[float]] = mapped_column(Float)  # 0-100
    overall_rating: Mapped[Optional[str]] = mapped_column(String(10))

    # SDG alignment
    sdg_goals: Mapped[Optional[str]] = mapped_column(String(100))  # Comma-separated

    # Verification
    verifier: Mapped[Optional[str]] = mapped_column(String(255))
    last_verification_date: Mapped[Optional[date]] = mapped_column(Date)

    # Pricing
    indicative_price: Mapped[Optional[float]] = mapped_column(Float)  # $/tCO2e
    price_currency: Mapped[str] = mapped_column(String(3), default="USD")


class CarbonCredit(BaseModel):
    """Carbon credit inventory."""

    __tablename__ = "carbon_credits"

    # Organization relationship
    organization_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Project relationship
    project_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("carbon_projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Credit identification
    serial_number: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    vintage_year: Mapped[int] = mapped_column(Integer, nullable=False)

    # Quantity
    quantity: Mapped[float] = mapped_column(Float, nullable=False)  # tCO2e

    # Acquisition
    acquisition_date: Mapped[date] = mapped_column(Date, nullable=False)
    acquisition_price: Mapped[Optional[float]] = mapped_column(Float)  # per tCO2e
    total_cost: Mapped[Optional[float]] = mapped_column(Float)
    currency: Mapped[str] = mapped_column(String(3), default="USD")

    # Status
    status: Mapped[CreditStatus] = mapped_column(
        SQLEnum(CreditStatus),
        default=CreditStatus.AVAILABLE
    )

    # Retirement
    retirement_date: Mapped[Optional[date]] = mapped_column(Date)
    retirement_reason: Mapped[Optional[str]] = mapped_column(String(255))
    beneficiary: Mapped[Optional[str]] = mapped_column(String(255))
    retirement_certificate_url: Mapped[Optional[str]] = mapped_column(String(500))


class TransactionType(str, enum.Enum):
    """Credit transaction types."""
    PURCHASE = "purchase"
    SALE = "sale"
    RETIREMENT = "retirement"
    TRANSFER_IN = "transfer_in"
    TRANSFER_OUT = "transfer_out"
    CANCELLATION = "cancellation"


class CreditTransaction(BaseModel):
    """Carbon credit transaction."""

    __tablename__ = "credit_transactions"

    # Organization relationship
    organization_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Credit relationship
    credit_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("carbon_credits.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Transaction details
    transaction_type: Mapped[TransactionType] = mapped_column(
        SQLEnum(TransactionType),
        nullable=False
    )
    transaction_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    quantity: Mapped[float] = mapped_column(Float, nullable=False)

    # Financial
    unit_price: Mapped[Optional[float]] = mapped_column(Float)
    total_amount: Mapped[Optional[float]] = mapped_column(Float)
    currency: Mapped[str] = mapped_column(String(3), default="USD")

    # Counterparty
    counterparty_name: Mapped[Optional[str]] = mapped_column(String(255))
    counterparty_id: Mapped[Optional[str]] = mapped_column(String(100))

    # Documentation
    reference_number: Mapped[Optional[str]] = mapped_column(String(100))
    contract_url: Mapped[Optional[str]] = mapped_column(String(500))
    notes: Mapped[Optional[str]] = mapped_column(Text)
