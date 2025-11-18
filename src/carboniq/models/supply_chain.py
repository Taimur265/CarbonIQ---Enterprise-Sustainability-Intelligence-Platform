"""
Supply chain and procurement models.
"""

from datetime import date
from typing import Optional

from sqlalchemy import String, Text, Float, Integer, ForeignKey, Enum as SQLEnum, Boolean, Date
from sqlalchemy.orm import Mapped, mapped_column
import enum

from carboniq.models.base import BaseModel


class SupplierTier(str, enum.Enum):
    """Supplier tier classification."""
    TIER_1 = "tier_1"
    TIER_2 = "tier_2"
    TIER_3 = "tier_3"
    UNKNOWN = "unknown"


class SupplierStatus(str, enum.Enum):
    """Supplier engagement status."""
    ACTIVE = "active"
    INACTIVE = "inactive"
    PROSPECTIVE = "prospective"
    SUSPENDED = "suspended"


class Supplier(BaseModel):
    """Supplier entity."""

    __tablename__ = "suppliers"

    # Organization relationship
    organization_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Supplier identification
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    supplier_code: Mapped[Optional[str]] = mapped_column(String(100))
    legal_name: Mapped[Optional[str]] = mapped_column(String(255))

    # Contact
    contact_email: Mapped[Optional[str]] = mapped_column(String(255))
    contact_phone: Mapped[Optional[str]] = mapped_column(String(50))
    website: Mapped[Optional[str]] = mapped_column(String(255))

    # Location
    address: Mapped[Optional[str]] = mapped_column(Text)
    city: Mapped[Optional[str]] = mapped_column(String(100))
    country: Mapped[str] = mapped_column(String(100), nullable=False)
    region: Mapped[Optional[str]] = mapped_column(String(100))

    # Classification
    industry: Mapped[Optional[str]] = mapped_column(String(100))
    category: Mapped[Optional[str]] = mapped_column(String(100))
    tier: Mapped[SupplierTier] = mapped_column(
        SQLEnum(SupplierTier),
        default=SupplierTier.TIER_1
    )

    # Sustainability profile
    has_sustainability_report: Mapped[bool] = mapped_column(Boolean, default=False)
    has_cdp_response: Mapped[bool] = mapped_column(Boolean, default=False)
    has_sbti_target: Mapped[bool] = mapped_column(Boolean, default=False)
    sustainability_rating: Mapped[Optional[str]] = mapped_column(String(50))

    # Annual spend
    annual_spend: Mapped[Optional[float]] = mapped_column(Float)
    spend_currency: Mapped[str] = mapped_column(String(3), default="USD")

    # Status
    status: Mapped[SupplierStatus] = mapped_column(
        SQLEnum(SupplierStatus),
        default=SupplierStatus.ACTIVE
    )


class PurchaseCategory(str, enum.Enum):
    """Purchase category classification (UNSPSC-based)."""
    RAW_MATERIALS = "raw_materials"
    COMPONENTS = "components"
    PACKAGING = "packaging"
    EQUIPMENT = "equipment"
    SERVICES = "services"
    LOGISTICS = "logistics"
    IT_ELECTRONICS = "it_electronics"
    OFFICE_SUPPLIES = "office_supplies"
    MARKETING = "marketing"
    TRAVEL = "travel"
    UTILITIES = "utilities"
    OTHER = "other"


class PurchaseRecord(BaseModel):
    """Purchase/procurement record."""

    __tablename__ = "purchase_records"

    # Organization relationship
    organization_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Supplier relationship
    supplier_id: Mapped[Optional[str]] = mapped_column(
        String(36),
        ForeignKey("suppliers.id", ondelete="SET NULL"),
        index=True
    )

    # Purchase identification
    purchase_order: Mapped[Optional[str]] = mapped_column(String(100))
    invoice_number: Mapped[Optional[str]] = mapped_column(String(100))
    purchase_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)

    # Item details
    description: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[PurchaseCategory] = mapped_column(
        SQLEnum(PurchaseCategory),
        nullable=False
    )
    subcategory: Mapped[Optional[str]] = mapped_column(String(100))
    unspsc_code: Mapped[Optional[str]] = mapped_column(String(20))

    # Quantity and value
    quantity: Mapped[Optional[float]] = mapped_column(Float)
    quantity_unit: Mapped[Optional[str]] = mapped_column(String(50))
    unit_price: Mapped[Optional[float]] = mapped_column(Float)
    total_value: Mapped[float] = mapped_column(Float, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="USD")

    # Weight (for physical goods)
    weight: Mapped[Optional[float]] = mapped_column(Float)
    weight_unit: Mapped[str] = mapped_column(String(10), default="kg")

    # Emissions calculation
    emission_factor_id: Mapped[Optional[str]] = mapped_column(String(36))
    calculation_method: Mapped[str] = mapped_column(String(50), default="spend_based")
    calculated_emissions: Mapped[Optional[float]] = mapped_column(Float)  # kgCO2e

    # Scope 3 category
    scope_3_category: Mapped[str] = mapped_column(String(50), default="1_purchased_goods_services")


class SupplierEmission(BaseModel):
    """Supplier-reported emissions data."""

    __tablename__ = "supplier_emissions"

    # Organization relationship
    organization_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Supplier relationship
    supplier_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("suppliers.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Reporting period
    reporting_year: Mapped[int] = mapped_column(Integer, nullable=False, index=True)

    # Supplier's total emissions
    scope_1_emissions: Mapped[Optional[float]] = mapped_column(Float)  # tCO2e
    scope_2_emissions: Mapped[Optional[float]] = mapped_column(Float)  # tCO2e
    scope_3_emissions: Mapped[Optional[float]] = mapped_column(Float)  # tCO2e
    total_emissions: Mapped[Optional[float]] = mapped_column(Float)  # tCO2e

    # Revenue for intensity calculation
    annual_revenue: Mapped[Optional[float]] = mapped_column(Float)
    revenue_currency: Mapped[str] = mapped_column(String(3), default="USD")

    # Intensity metrics
    emission_intensity: Mapped[Optional[float]] = mapped_column(Float)  # kgCO2e/$

    # Allocated emissions (to our organization)
    allocation_method: Mapped[Optional[str]] = mapped_column(String(100))
    allocated_emissions: Mapped[Optional[float]] = mapped_column(Float)  # tCO2e

    # Data quality
    data_source: Mapped[str] = mapped_column(String(100))  # cdp, direct, estimated
    verification_status: Mapped[Optional[str]] = mapped_column(String(50))
    data_quality_score: Mapped[Optional[int]] = mapped_column(Integer)  # 1-5
