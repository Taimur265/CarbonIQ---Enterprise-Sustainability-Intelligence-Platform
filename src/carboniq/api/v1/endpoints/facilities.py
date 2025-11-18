"""
Facility management endpoints.
"""

from datetime import datetime
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from carboniq.database import get_db
from carboniq.api.v1.schemas.organization import FacilityCreate, FacilityResponse

router = APIRouter()


@router.post("", response_model=FacilityResponse, status_code=status.HTTP_201_CREATED)
async def create_facility(
    organization_id: str,
    facility_data: FacilityCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new facility.
    """
    return {
        "id": "facility-123",
        "organization_id": organization_id,
        **facility_data.model_dump(),
        "grid_emission_factor": None,
        "is_active": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }


@router.get("", response_model=List[FacilityResponse])
async def list_facilities(
    organization_id: str = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: AsyncSession = Depends(get_db)
):
    """
    List facilities, optionally filtered by organization.
    """
    return []


@router.get("/{facility_id}", response_model=FacilityResponse)
async def get_facility(
    facility_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get facility by ID.
    """
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Facility {facility_id} not found"
    )


@router.get("/{facility_id}/emissions")
async def get_facility_emissions(
    facility_id: str,
    year: int = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """
    Get emissions data for a facility.
    """
    return {
        "facility_id": facility_id,
        "year": year or 2023,
        "scope_1": 450.5,
        "scope_2_location": 1250.8,
        "scope_2_market": 980.3,
        "total": 1681.1,
    }
