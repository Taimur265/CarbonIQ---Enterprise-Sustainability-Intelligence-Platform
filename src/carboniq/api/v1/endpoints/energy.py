"""
Energy consumption endpoints.
"""

from typing import List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from carboniq.database import get_db

router = APIRouter()


@router.post("/consumption")
async def create_energy_consumption(
    organization_id: str,
    data: dict,
    db: AsyncSession = Depends(get_db)
):
    """Record energy consumption data."""
    return {"id": "energy-123", "status": "created"}


@router.get("/consumption")
async def list_energy_consumption(
    organization_id: str = Query(...),
    facility_id: str = Query(None),
    year: int = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """List energy consumption records."""
    return []


@router.post("/utility-bills")
async def upload_utility_bill(
    organization_id: str,
    facility_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Upload and process utility bill."""
    return {"id": "bill-123", "status": "processing"}


@router.get("/utility-bills")
async def list_utility_bills(
    organization_id: str = Query(...),
    facility_id: str = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """List utility bills."""
    return []


@router.get("/meter-readings")
async def list_meter_readings(
    facility_id: str = Query(...),
    start_date: str = Query(None),
    end_date: str = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """List meter readings for a facility."""
    return []
