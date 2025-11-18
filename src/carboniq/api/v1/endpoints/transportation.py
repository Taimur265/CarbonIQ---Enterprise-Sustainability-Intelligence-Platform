"""
Transportation and fleet endpoints.
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from carboniq.database import get_db

router = APIRouter()


@router.post("/vehicles")
async def create_vehicle(
    organization_id: str,
    data: dict,
    db: AsyncSession = Depends(get_db)
):
    """Register a fleet vehicle."""
    return {"id": "vehicle-123", "status": "created"}


@router.get("/vehicles")
async def list_vehicles(
    organization_id: str = Query(...),
    db: AsyncSession = Depends(get_db)
):
    """List fleet vehicles."""
    return []


@router.post("/fleet-data")
async def create_fleet_data(
    organization_id: str,
    data: dict,
    db: AsyncSession = Depends(get_db)
):
    """Record fleet operational data."""
    return {"id": "fleet-123", "status": "created"}


@router.post("/business-travel")
async def create_business_travel(
    organization_id: str,
    data: dict,
    db: AsyncSession = Depends(get_db)
):
    """Record business travel."""
    return {"id": "travel-123", "status": "created"}


@router.get("/business-travel")
async def list_business_travel(
    organization_id: str = Query(...),
    year: int = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """List business travel records."""
    return []


@router.post("/commute-data")
async def create_commute_data(
    organization_id: str,
    data: dict,
    db: AsyncSession = Depends(get_db)
):
    """Record employee commute data."""
    return {"id": "commute-123", "status": "created"}


@router.get("/commute-summary")
async def get_commute_summary(
    organization_id: str = Query(...),
    year: int = Query(...),
    db: AsyncSession = Depends(get_db)
):
    """Get employee commute emissions summary."""
    return {
        "organization_id": organization_id,
        "year": year,
        "total_employees": 500,
        "total_emissions_tco2e": 890.5,
        "by_mode": {
            "car_alone": 650.2,
            "public_transit": 125.8,
            "carpool": 85.5,
            "work_from_home": 0,
        }
    }
