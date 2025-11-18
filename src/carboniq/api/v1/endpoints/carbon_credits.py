"""
Carbon credit and offset management endpoints.
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from carboniq.database import get_db

router = APIRouter()


@router.get("/projects")
async def list_carbon_projects(
    project_type: str = Query(None),
    registry: str = Query(None),
    country: str = Query(None),
    min_rating: str = Query(None),
):
    """List available carbon offset projects."""
    return {
        "total": 0,
        "projects": []
    }


@router.get("/projects/{project_id}")
async def get_carbon_project(project_id: str):
    """Get carbon project details."""
    return {"id": project_id}


@router.post("/credits")
async def create_credit(
    organization_id: str,
    data: dict,
    db: AsyncSession = Depends(get_db)
):
    """Record carbon credit acquisition."""
    return {"id": "credit-123", "status": "created"}


@router.get("/credits")
async def list_credits(
    organization_id: str = Query(...),
    status: str = Query(None),
    vintage_year: int = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """List organization's carbon credits."""
    return []


@router.post("/credits/{credit_id}/retire")
async def retire_credit(
    credit_id: str,
    quantity: float,
    reason: str,
    beneficiary: str = None,
    db: AsyncSession = Depends(get_db)
):
    """Retire carbon credits."""
    return {
        "id": credit_id,
        "retired_quantity": quantity,
        "status": "retired"
    }


@router.get("/portfolio")
async def get_credit_portfolio(
    organization_id: str = Query(...),
    db: AsyncSession = Depends(get_db)
):
    """Get carbon credit portfolio summary."""
    return {
        "organization_id": organization_id,
        "total_credits": 5000,
        "available_credits": 3500,
        "retired_credits": 1500,
        "by_project_type": {},
        "by_vintage": {},
        "total_value": 75000,
    }


@router.get("/transactions")
async def list_transactions(
    organization_id: str = Query(...),
    transaction_type: str = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """List credit transactions."""
    return []


@router.get("/pricing")
async def get_market_pricing(
    project_type: str = Query(None),
):
    """Get current carbon credit market pricing."""
    return {
        "prices": {
            "reforestation": {"min": 8, "max": 25, "avg": 15},
            "renewable_energy": {"min": 5, "max": 12, "avg": 8},
            "direct_air_capture": {"min": 200, "max": 600, "avg": 400},
        },
        "currency": "USD",
        "unit": "per tCO2e",
    }


@router.post("/internal-price")
async def set_internal_carbon_price(
    organization_id: str,
    price: float,
    currency: str = "USD",
    db: AsyncSession = Depends(get_db)
):
    """Set internal carbon price for the organization."""
    return {
        "organization_id": organization_id,
        "internal_price": price,
        "currency": currency,
        "status": "active"
    }
