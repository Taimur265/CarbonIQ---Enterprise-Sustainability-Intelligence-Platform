"""
Emission targets and reduction initiative models.
"""

from datetime import date
from typing import Optional

from sqlalchemy import String, Text, Float, Integer, ForeignKey, Enum as SQLEnum, Boolean, Date
from sqlalchemy.orm import Mapped, mapped_column
import enum

from carboniq.models.base import BaseModel


class TargetType(str, enum.Enum):
    """Types of emission targets."""
    ABSOLUTE = "absolute"
    INTENSITY = "intensity"
    RENEWABLE_ENERGY = "renewable_energy"
    NET_ZERO = "net_zero"
    CARBON_NEUTRAL = "carbon_neutral"
    SUPPLIER_ENGAGEMENT = "supplier_engagement"
    CUSTOM = "custom"


class TargetScope(str, enum.Enum):
    """Scope coverage for targets."""
    SCOPE_1 = "scope_1"
    SCOPE_2 = "scope_2"
    SCOPE_1_2 = "scope_1_2"
    SCOPE_3 = "scope_3"
    ALL_SCOPES = "all_scopes"


class TargetStatus(str, enum.Enum):
    """Target status."""
    DRAFT = "draft"
    ACTIVE = "active"
    ACHIEVED = "achieved"
    MISSED = "missed"
    RETIRED = "retired"


class EmissionTarget(BaseModel):
    """Emission reduction target."""

    __tablename__ = "emission_targets"

    # Organization relationship
    organization_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Target identification
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)

    # Target type
    target_type: Mapped[TargetType] = mapped_column(SQLEnum(TargetType), nullable=False)
    scope: Mapped[TargetScope] = mapped_column(SQLEnum(TargetScope), nullable=False)

    # Timeline
    base_year: Mapped[int] = mapped_column(Integer, nullable=False)
    target_year: Mapped[int] = mapped_column(Integer, nullable=False)

    # Base year values
    base_year_emissions: Mapped[float] = mapped_column(Float, nullable=False)  # tCO2e
    base_year_intensity: Mapped[Optional[float]] = mapped_column(Float)
    intensity_metric: Mapped[Optional[str]] = mapped_column(String(100))  # e.g., "tCO2e/$M revenue"

    # Target values
    target_reduction_percent: Mapped[Optional[float]] = mapped_column(Float)
    target_absolute_value: Mapped[Optional[float]] = mapped_column(Float)
    target_intensity_value: Mapped[Optional[float]] = mapped_column(Float)

    # SBTi alignment
    is_sbti_approved: Mapped[bool] = mapped_column(Boolean, default=False)
    sbti_target_type: Mapped[Optional[str]] = mapped_column(String(50))  # near-term, long-term, net-zero
    temperature_alignment: Mapped[Optional[str]] = mapped_column(String(20))  # 1.5C, well-below-2C, 2C

    # Progress
    current_value: Mapped[Optional[float]] = mapped_column(Float)
    progress_percentage: Mapped[Optional[float]] = mapped_column(Float)
    on_track: Mapped[Optional[bool]] = mapped_column(Boolean)

    # Status
    status: Mapped[TargetStatus] = mapped_column(
        SQLEnum(TargetStatus),
        default=TargetStatus.DRAFT
    )

    # Public commitment
    is_public: Mapped[bool] = mapped_column(Boolean, default=False)
    public_commitment_url: Mapped[Optional[str]] = mapped_column(String(500))


class InitiativeStatus(str, enum.Enum):
    """Initiative implementation status."""
    PLANNED = "planned"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    ON_HOLD = "on_hold"
    CANCELLED = "cancelled"


class InitiativeCategory(str, enum.Enum):
    """Categories of reduction initiatives."""
    ENERGY_EFFICIENCY = "energy_efficiency"
    RENEWABLE_ENERGY = "renewable_energy"
    ELECTRIFICATION = "electrification"
    PROCESS_OPTIMIZATION = "process_optimization"
    SUPPLY_CHAIN = "supply_chain"
    TRANSPORTATION = "transportation"
    WASTE_REDUCTION = "waste_reduction"
    CARBON_CAPTURE = "carbon_capture"
    BEHAVIOR_CHANGE = "behavior_change"
    OTHER = "other"


class ReductionInitiative(BaseModel):
    """Emission reduction initiative/project."""

    __tablename__ = "reduction_initiatives"

    # Organization relationship
    organization_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Target relationship (optional)
    target_id: Mapped[Optional[str]] = mapped_column(
        String(36),
        ForeignKey("emission_targets.id", ondelete="SET NULL")
    )

    # Initiative identification
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)
    category: Mapped[InitiativeCategory] = mapped_column(
        SQLEnum(InitiativeCategory),
        nullable=False
    )

    # Scope
    facility_id: Mapped[Optional[str]] = mapped_column(String(36))
    department_id: Mapped[Optional[str]] = mapped_column(String(36))

    # Timeline
    planned_start_date: Mapped[Optional[date]] = mapped_column(Date)
    planned_end_date: Mapped[Optional[date]] = mapped_column(Date)
    actual_start_date: Mapped[Optional[date]] = mapped_column(Date)
    actual_end_date: Mapped[Optional[date]] = mapped_column(Date)

    # Expected impact
    expected_annual_reduction: Mapped[Optional[float]] = mapped_column(Float)  # tCO2e/year
    expected_lifetime_reduction: Mapped[Optional[float]] = mapped_column(Float)  # tCO2e
    reduction_scope: Mapped[Optional[str]] = mapped_column(String(50))

    # Financial
    capital_cost: Mapped[Optional[float]] = mapped_column(Float)
    annual_savings: Mapped[Optional[float]] = mapped_column(Float)
    payback_years: Mapped[Optional[float]] = mapped_column(Float)
    npv: Mapped[Optional[float]] = mapped_column(Float)
    irr: Mapped[Optional[float]] = mapped_column(Float)
    currency: Mapped[str] = mapped_column(String(3), default="USD")

    # Actual results
    actual_annual_reduction: Mapped[Optional[float]] = mapped_column(Float)  # tCO2e/year
    actual_cost: Mapped[Optional[float]] = mapped_column(Float)
    actual_savings: Mapped[Optional[float]] = mapped_column(Float)

    # Co-benefits
    energy_savings_kwh: Mapped[Optional[float]] = mapped_column(Float)
    water_savings_m3: Mapped[Optional[float]] = mapped_column(Float)
    waste_reduction_kg: Mapped[Optional[float]] = mapped_column(Float)

    # Status
    status: Mapped[InitiativeStatus] = mapped_column(
        SQLEnum(InitiativeStatus),
        default=InitiativeStatus.PLANNED
    )
    completion_percentage: Mapped[float] = mapped_column(Float, default=0)

    # Ownership
    owner_id: Mapped[Optional[str]] = mapped_column(String(36))
    priority: Mapped[int] = mapped_column(Integer, default=3)  # 1-5


class ProgressTracking(BaseModel):
    """Progress tracking for targets and initiatives."""

    __tablename__ = "progress_tracking"

    # Organization relationship
    organization_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Target or initiative
    target_id: Mapped[Optional[str]] = mapped_column(
        String(36),
        ForeignKey("emission_targets.id", ondelete="CASCADE")
    )
    initiative_id: Mapped[Optional[str]] = mapped_column(
        String(36),
        ForeignKey("reduction_initiatives.id", ondelete="CASCADE")
    )

    # Tracking period
    tracking_year: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    tracking_period: Mapped[str] = mapped_column(String(20), default="annual")  # annual, quarterly

    # Values
    emissions_value: Mapped[Optional[float]] = mapped_column(Float)  # tCO2e
    intensity_value: Mapped[Optional[float]] = mapped_column(Float)
    reduction_achieved: Mapped[Optional[float]] = mapped_column(Float)  # tCO2e

    # Progress
    progress_percentage: Mapped[Optional[float]] = mapped_column(Float)
    vs_target_trajectory: Mapped[Optional[str]] = mapped_column(String(50))  # ahead, on_track, behind

    # Notes
    notes: Mapped[Optional[str]] = mapped_column(Text)
    key_achievements: Mapped[Optional[str]] = mapped_column(Text)
    challenges: Mapped[Optional[str]] = mapped_column(Text)
