"""
Supply chain and procurement endpoints.
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from carboniq.database import get_db

router = APIRouter()


@router.post("/suppliers")
async def create_supplier(
    organization_id: str,
    data: dict,
    db: AsyncSession = Depends(get_db)
):
    """Create a supplier."""
    return {"id": "supplier-123", "status": "created"}


@router.get("/suppliers")
async def list_suppliers(
    organization_id: str = Query(...),
    status: str = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """List suppliers."""
    return []


@router.get("/suppliers/{supplier_id}")
async def get_supplier(
    supplier_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Get supplier details."""
    return {"id": supplier_id}


@router.post("/purchases")
async def create_purchase_record(
    organization_id: str,
    data: dict,
    db: AsyncSession = Depends(get_db)
):
    """Record a purchase for Scope 3 calculation."""
    return {"id": "purchase-123", "status": "created"}


@router.get("/purchases")
async def list_purchases(
    organization_id: str = Query(...),
    year: int = Query(None),
    category: str = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """List purchase records."""
    return []


@router.get("/scope3-summary")
async def get_scope3_summary(
    organization_id: str = Query(...),
    year: int = Query(...),
    db: AsyncSession = Depends(get_db)
):
    """Get Scope 3 emissions summary from supply chain."""
    return {
        "organization_id": organization_id,
        "year": year,
        "total_scope3_tco2e": 12450.2,
        "by_category": {
            "1_purchased_goods_services": 8500.0,
            "4_upstream_transportation": 1250.5,
            "5_waste_operations": 350.2,
            "6_business_travel": 1250.5,
            "7_employee_commuting": 890.3,
        },
        "top_suppliers_by_emissions": [],
    }


@router.post("/supplier-emissions")
async def record_supplier_emissions(
    organization_id: str,
    supplier_id: str,
    data: dict,
    db: AsyncSession = Depends(get_db)
):
    """Record supplier-reported emissions data."""
    return {"id": "supplier-emission-123", "status": "created"}
