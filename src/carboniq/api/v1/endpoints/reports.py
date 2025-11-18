"""
Reporting and compliance endpoints.
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from carboniq.database import get_db
from carboniq.services.reporting import ReportingService

router = APIRouter()
reporting_service = ReportingService()


@router.post("/generate")
async def generate_report(
    organization_id: str,
    report_type: str,
    year: int,
    db: AsyncSession = Depends(get_db)
):
    """Generate a report."""
    return {
        "id": "report-123",
        "organization_id": organization_id,
        "report_type": report_type,
        "year": year,
        "status": "generating",
    }


@router.get("")
async def list_reports(
    organization_id: str = Query(...),
    year: int = Query(None),
    report_type: str = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """List generated reports."""
    return []


@router.get("/{report_id}")
async def get_report(
    report_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Get report details."""
    return {"id": report_id}


@router.get("/{report_id}/download")
async def download_report(
    report_id: str,
    format: str = Query("pdf"),
    db: AsyncSession = Depends(get_db)
):
    """Download report in specified format."""
    return {"download_url": f"/downloads/{report_id}.{format}"}


@router.get("/frameworks")
async def list_frameworks():
    """List supported compliance frameworks."""
    return {
        "frameworks": [
            {"id": "cdp_climate", "name": "CDP Climate Change"},
            {"id": "gri", "name": "GRI Standards"},
            {"id": "tcfd", "name": "TCFD"},
            {"id": "sasb", "name": "SASB"},
            {"id": "eu_csrd", "name": "EU CSRD"},
        ]
    }


@router.get("/frameworks/{framework_id}/requirements")
async def get_framework_requirements(framework_id: str):
    """Get requirements for a compliance framework."""
    return reporting_service.get_framework_requirements(framework_id)


@router.post("/ghg-inventory")
async def generate_ghg_inventory(
    organization_id: str,
    year: int,
    db: AsyncSession = Depends(get_db)
):
    """Generate GHG inventory report."""
    # This would fetch actual data from database
    emissions_data = {
        "scope_1": 1250.5,
        "scope_2_location": 3420.8,
        "scope_2_market": 2890.3,
        "scope_3": 12450.2,
    }

    inventory = reporting_service.generate_ghg_inventory(
        organization_name="Demo Organization",
        reporting_year=year,
        emissions_data=emissions_data,
        base_year=2019,
        base_year_emissions=20000.0,
    )

    return inventory


@router.post("/cdp-response")
async def generate_cdp_response(
    organization_id: str,
    year: int,
    db: AsyncSession = Depends(get_db)
):
    """Generate CDP Climate Change questionnaire response."""
    return {"status": "generating", "framework": "cdp_climate"}


@router.post("/tcfd-disclosure")
async def generate_tcfd_disclosure(
    organization_id: str,
    year: int,
    db: AsyncSession = Depends(get_db)
):
    """Generate TCFD-aligned disclosure."""
    return {"status": "generating", "framework": "tcfd"}


@router.post("/submissions")
async def record_submission(
    report_id: str,
    framework_id: str,
    data: dict,
    db: AsyncSession = Depends(get_db)
):
    """Record a report submission to a framework."""
    return {"id": "submission-123", "status": "submitted"}
