"""
Emission targets and initiatives endpoints.
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from carboniq.database import get_db

router = APIRouter()


@router.post("")
async def create_target(
    organization_id: str,
    data: dict,
    db: AsyncSession = Depends(get_db)
):
    """Create an emission reduction target."""
    return {"id": "target-123", "status": "created"}


@router.get("")
async def list_targets(
    organization_id: str = Query(...),
    status: str = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """List emission targets."""
    return []


@router.get("/{target_id}")
async def get_target(
    target_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Get target details."""
    return {"id": target_id}


@router.get("/{target_id}/progress")
async def get_target_progress(
    target_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Get progress tracking for a target."""
    return {
        "target_id": target_id,
        "progress_percent": 35.5,
        "on_track": True,
        "trajectory": []
    }


@router.post("/initiatives")
async def create_initiative(
    organization_id: str,
    data: dict,
    db: AsyncSession = Depends(get_db)
):
    """Create a reduction initiative."""
    return {"id": "initiative-123", "status": "created"}


@router.get("/initiatives")
async def list_initiatives(
    organization_id: str = Query(...),
    status: str = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """List reduction initiatives."""
    return []


@router.get("/initiatives/{initiative_id}")
async def get_initiative(
    initiative_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Get initiative details."""
    return {"id": initiative_id}


@router.patch("/initiatives/{initiative_id}/status")
async def update_initiative_status(
    initiative_id: str,
    status: str,
    db: AsyncSession = Depends(get_db)
):
    """Update initiative status."""
    return {"id": initiative_id, "status": status}


@router.get("/sbti-trajectory")
async def get_sbti_trajectory(
    organization_id: str = Query(...),
    target_type: str = Query("1.5C"),
    db: AsyncSession = Depends(get_db)
):
    """Get SBTi-aligned target trajectory."""
    from carboniq.services.analytics import AnalyticsService
    analytics = AnalyticsService()

    return analytics.calculate_sbti_trajectory(
        base_year=2019,
        base_year_emissions=20000.0,
        target_year=2030,
        target_type=target_type,
    )
