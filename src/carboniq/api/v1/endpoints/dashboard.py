"""
Dashboard and visualization endpoints.
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from carboniq.database import get_db

router = APIRouter()


@router.get("/summary")
async def get_dashboard_summary(
    organization_id: str = Query(...),
    year: int = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """Get executive dashboard summary."""
    return {
        "organization_id": organization_id,
        "year": year or 2023,
        "total_emissions_tco2e": 16591.0,
        "yoy_change_percent": -5.2,
        "target_progress_percent": 35.5,
        "on_track": True,
        "scope_breakdown": {
            "scope_1": 1250.5,
            "scope_2": 2890.3,
            "scope_3": 12450.2,
        },
        "key_metrics": {
            "emissions_per_employee": 4.15,
            "emissions_per_revenue": 125.5,
        },
        "alerts": [],
    }


@router.get("/emissions-trend")
async def get_emissions_trend(
    organization_id: str = Query(...),
    period: str = Query("monthly"),
    years: int = Query(2),
    db: AsyncSession = Depends(get_db)
):
    """Get emissions trend data for visualization."""
    return {
        "organization_id": organization_id,
        "period": period,
        "data": [
            {"date": "2023-01", "scope_1": 105, "scope_2": 245, "scope_3": 1050},
            {"date": "2023-02", "scope_1": 102, "scope_2": 238, "scope_3": 1020},
            # ... more data points
        ]
    }


@router.get("/scope-breakdown")
async def get_scope_breakdown(
    organization_id: str = Query(...),
    year: int = Query(...),
    db: AsyncSession = Depends(get_db)
):
    """Get emissions breakdown by scope for visualization."""
    return {
        "scope_1": {
            "total": 1250.5,
            "breakdown": {
                "stationary_combustion": 800.2,
                "mobile_combustion": 350.1,
                "fugitive": 100.2,
            }
        },
        "scope_2": {
            "location_based": 3420.8,
            "market_based": 2890.3,
        },
        "scope_3": {
            "total": 12450.2,
            "by_category": {
                "1_purchased_goods_services": 8500.0,
                "4_upstream_transportation": 1250.5,
                "6_business_travel": 1250.5,
                "7_employee_commuting": 890.3,
            }
        }
    }


@router.get("/facility-comparison")
async def get_facility_comparison(
    organization_id: str = Query(...),
    year: int = Query(...),
    metric: str = Query("total_emissions"),
    db: AsyncSession = Depends(get_db)
):
    """Get facility comparison data."""
    return {
        "metric": metric,
        "facilities": []
    }


@router.get("/target-progress")
async def get_target_progress_dashboard(
    organization_id: str = Query(...),
    db: AsyncSession = Depends(get_db)
):
    """Get target progress visualization data."""
    return {
        "targets": [
            {
                "name": "2030 Net Zero",
                "type": "absolute",
                "progress_percent": 35.5,
                "on_track": True,
                "trajectory": [],
            }
        ]
    }


@router.get("/initiatives-status")
async def get_initiatives_status(
    organization_id: str = Query(...),
    db: AsyncSession = Depends(get_db)
):
    """Get reduction initiatives status summary."""
    return {
        "total": 15,
        "by_status": {
            "completed": 5,
            "in_progress": 7,
            "planned": 3,
        },
        "total_reduction_achieved": 2500,
        "total_investment": 500000,
    }


@router.get("/alerts")
async def get_alerts(
    organization_id: str = Query(...),
    db: AsyncSession = Depends(get_db)
):
    """Get dashboard alerts and notifications."""
    return {
        "alerts": [
            {
                "type": "warning",
                "message": "Q3 emissions 10% above quarterly target",
                "date": "2023-10-01",
            },
            {
                "type": "info",
                "message": "CDP submission deadline in 30 days",
                "date": "2023-10-01",
            },
        ]
    }


@router.get("/kpis")
async def get_kpis(
    organization_id: str = Query(...),
    year: int = Query(...),
    db: AsyncSession = Depends(get_db)
):
    """Get key performance indicators."""
    return {
        "total_emissions": {
            "value": 16591.0,
            "unit": "tCO2e",
            "trend": "decreasing",
            "change_percent": -5.2,
        },
        "emissions_intensity": {
            "value": 125.5,
            "unit": "tCO2e/$M revenue",
            "trend": "decreasing",
            "change_percent": -3.1,
        },
        "renewable_energy": {
            "value": 35,
            "unit": "%",
            "trend": "increasing",
            "change_percent": 8.5,
        },
        "target_achievement": {
            "value": 35.5,
            "unit": "%",
            "on_track": True,
        },
    }
