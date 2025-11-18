"""
Organization management endpoints.
"""

from datetime import datetime
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from carboniq.database import get_db
from carboniq.api.v1.schemas.organization import (
    OrganizationCreate,
    OrganizationUpdate,
    OrganizationResponse,
)

router = APIRouter()


@router.post("", response_model=OrganizationResponse, status_code=status.HTTP_201_CREATED)
async def create_organization(
    org_data: OrganizationCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new organization.
    """
    return {
        "id": "org-123",
        **org_data.model_dump(),
        "is_active": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }


@router.get("", response_model=List[OrganizationResponse])
async def list_organizations(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: AsyncSession = Depends(get_db)
):
    """
    List all organizations.
    """
    return []


@router.get("/{organization_id}", response_model=OrganizationResponse)
async def get_organization(
    organization_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get organization by ID.
    """
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Organization {organization_id} not found"
    )


@router.patch("/{organization_id}", response_model=OrganizationResponse)
async def update_organization(
    organization_id: str,
    org_data: OrganizationUpdate,
    db: AsyncSession = Depends(get_db)
):
    """
    Update organization.
    """
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Organization {organization_id} not found"
    )


@router.delete("/{organization_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_organization(
    organization_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Delete organization.
    """
    pass


@router.get("/{organization_id}/emissions-summary")
async def get_organization_emissions_summary(
    organization_id: str,
    year: int = Query(..., ge=2000, le=2100),
    db: AsyncSession = Depends(get_db)
):
    """
    Get organization's emissions summary for a year.
    """
    return {
        "organization_id": organization_id,
        "reporting_year": year,
        "scope_1_total": 1250.5,
        "scope_2_location_total": 3420.8,
        "scope_2_market_total": 2890.3,
        "scope_3_total": 12450.2,
        "total_emissions_location": 17121.5,
        "total_emissions_market": 16591.0,
        "scope_3_by_category": {
            "1_purchased_goods_services": 8500.0,
            "6_business_travel": 1250.5,
            "7_employee_commuting": 890.3,
        },
        "intensity_metrics": {
            "per_employee": 4.2,
            "per_million_revenue": 125.5,
        }
    }
