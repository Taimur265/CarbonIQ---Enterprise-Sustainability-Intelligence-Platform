"""
Reporting and compliance framework models.
"""

from datetime import date, datetime
from typing import Optional

from sqlalchemy import String, Text, Float, Integer, ForeignKey, Enum as SQLEnum, Boolean, Date
from sqlalchemy.orm import Mapped, mapped_column
import enum

from carboniq.models.base import BaseModel


class FrameworkType(str, enum.Enum):
    """Compliance framework types."""
    CDP_CLIMATE = "cdp_climate"
    CDP_WATER = "cdp_water"
    CDP_FORESTS = "cdp_forests"
    CDP_SUPPLY_CHAIN = "cdp_supply_chain"
    GRI = "gri"
    TCFD = "tcfd"
    SASB = "sasb"
    EU_CSRD = "eu_csrd"
    SEC_CLIMATE = "sec_climate"
    DJSI = "djsi"
    GRESB = "gresb"
    UN_GLOBAL_COMPACT = "un_global_compact"
    ISO_14001 = "iso_14001"
    ISO_14064 = "iso_14064"
    B_CORP = "b_corp"
    ECOVADIS = "ecovadis"
    UK_SECR = "uk_secr"
    EU_ETS = "eu_ets"
    CALIFORNIA_AB32 = "california_ab32"
    CUSTOM = "custom"


class ReportStatus(str, enum.Enum):
    """Report generation status."""
    DRAFT = "draft"
    IN_PROGRESS = "in_progress"
    REVIEW = "review"
    APPROVED = "approved"
    SUBMITTED = "submitted"
    VERIFIED = "verified"


class ComplianceFramework(BaseModel):
    """Compliance framework definition."""

    __tablename__ = "compliance_frameworks"

    # Framework identification
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    framework_type: Mapped[FrameworkType] = mapped_column(
        SQLEnum(FrameworkType),
        nullable=False,
        unique=True
    )
    description: Mapped[Optional[str]] = mapped_column(Text)

    # Version and updates
    version: Mapped[str] = mapped_column(String(50), nullable=False)
    effective_date: Mapped[Optional[date]] = mapped_column(Date)

    # Requirements
    requirements_json: Mapped[Optional[str]] = mapped_column(Text)  # JSON structure

    # Deadlines
    typical_deadline_month: Mapped[Optional[int]] = mapped_column(Integer)
    typical_deadline_day: Mapped[Optional[int]] = mapped_column(Integer)

    # Links
    official_url: Mapped[Optional[str]] = mapped_column(String(500))
    guidance_url: Mapped[Optional[str]] = mapped_column(String(500))

    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class Report(BaseModel):
    """Generated report."""

    __tablename__ = "reports"

    # Organization relationship
    organization_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Framework relationship
    framework_id: Mapped[Optional[str]] = mapped_column(
        String(36),
        ForeignKey("compliance_frameworks.id", ondelete="SET NULL")
    )

    # Report identification
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    report_type: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)

    # Reporting period
    reporting_year: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    period_start: Mapped[date] = mapped_column(Date, nullable=False)
    period_end: Mapped[date] = mapped_column(Date, nullable=False)

    # Status
    status: Mapped[ReportStatus] = mapped_column(
        SQLEnum(ReportStatus),
        default=ReportStatus.DRAFT
    )

    # Emissions summary
    scope_1_total: Mapped[Optional[float]] = mapped_column(Float)  # tCO2e
    scope_2_location_total: Mapped[Optional[float]] = mapped_column(Float)
    scope_2_market_total: Mapped[Optional[float]] = mapped_column(Float)
    scope_3_total: Mapped[Optional[float]] = mapped_column(Float)
    total_emissions: Mapped[Optional[float]] = mapped_column(Float)
    biogenic_total: Mapped[Optional[float]] = mapped_column(Float)

    # Document
    document_url: Mapped[Optional[str]] = mapped_column(String(500))
    document_format: Mapped[Optional[str]] = mapped_column(String(20))  # pdf, xlsx, docx

    # Workflow
    created_by_id: Mapped[Optional[str]] = mapped_column(String(36))
    approved_by_id: Mapped[Optional[str]] = mapped_column(String(36))
    approved_at: Mapped[Optional[datetime]] = mapped_column()

    # Assurance
    is_assured: Mapped[bool] = mapped_column(Boolean, default=False)
    assurance_provider: Mapped[Optional[str]] = mapped_column(String(255))
    assurance_level: Mapped[Optional[str]] = mapped_column(String(50))  # limited, reasonable
    assurance_statement_url: Mapped[Optional[str]] = mapped_column(String(500))


class ReportSubmission(BaseModel):
    """Report submission tracking."""

    __tablename__ = "report_submissions"

    # Report relationship
    report_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("reports.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Framework relationship
    framework_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("compliance_frameworks.id", ondelete="CASCADE"),
        nullable=False
    )

    # Submission details
    submission_date: Mapped[Optional[date]] = mapped_column(Date)
    deadline_date: Mapped[Optional[date]] = mapped_column(Date)

    # Status
    status: Mapped[str] = mapped_column(String(50), default="pending")
    confirmation_number: Mapped[Optional[str]] = mapped_column(String(100))

    # Response (for ratings-based frameworks)
    score: Mapped[Optional[str]] = mapped_column(String(50))
    rating: Mapped[Optional[str]] = mapped_column(String(50))
    percentile: Mapped[Optional[float]] = mapped_column(Float)

    # Feedback
    feedback: Mapped[Optional[str]] = mapped_column(Text)
    improvement_areas: Mapped[Optional[str]] = mapped_column(Text)

    # Documents
    submission_url: Mapped[Optional[str]] = mapped_column(String(500))
    response_url: Mapped[Optional[str]] = mapped_column(String(500))
