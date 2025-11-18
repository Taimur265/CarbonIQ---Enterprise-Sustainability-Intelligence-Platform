"""
Analytics and intelligence endpoints.
"""

from typing import List, Dict
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from carboniq.database import get_db
from carboniq.services.analytics import AnalyticsService

router = APIRouter()
analytics_service = AnalyticsService()


@router.post("/forecast")
async def forecast_emissions(
    organization_id: str,
    periods: int = Query(12, ge=1, le=60),
    method: str = Query("linear"),
    db: AsyncSession = Depends(get_db)
):
    """Forecast future emissions."""
    # This would fetch actual historical data
    historical_data = [
        {"date": "2023-01", "value": 1500},
        {"date": "2023-02", "value": 1480},
        {"date": "2023-03", "value": 1520},
        {"date": "2023-04", "value": 1450},
        {"date": "2023-05", "value": 1400},
        {"date": "2023-06", "value": 1380},
    ]

    forecast = analytics_service.forecast_emissions(
        historical_data=historical_data,
        periods=periods,
        method=method,
    )

    return forecast


@router.post("/anomaly-detection")
async def detect_anomalies(
    organization_id: str,
    threshold: float = Query(2.5),
    db: AsyncSession = Depends(get_db)
):
    """Detect anomalies in emissions data."""
    # This would fetch actual data
    data = [100, 102, 98, 105, 200, 103, 99, 101]  # 200 is anomaly

    return analytics_service.detect_anomalies(
        data=data,
        method="zscore",
        threshold=threshold,
    )


@router.get("/trends")
async def get_emission_trends(
    organization_id: str = Query(...),
    period: str = Query("monthly"),
    db: AsyncSession = Depends(get_db)
):
    """Get emission trends analysis."""
    data = [1500, 1480, 1520, 1450, 1400, 1380]

    return analytics_service.calculate_trend(
        data=data,
        period_type=period,
    )


@router.post("/reduction-opportunities")
async def identify_reduction_opportunities(
    organization_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Identify emission reduction opportunities."""
    # Mock data - would fetch from database
    emissions_by_source = {
        "electricity": 3500,
        "natural_gas": 1200,
        "fleet": 800,
    }
    benchmarks = {
        "electricity": 2800,
        "natural_gas": 1000,
        "fleet": 600,
    }
    cost_factors = {
        "electricity": 50,
        "natural_gas": 75,
        "fleet": 100,
    }

    return analytics_service.identify_reduction_opportunities(
        emissions_by_source=emissions_by_source,
        benchmarks=benchmarks,
        cost_factors=cost_factors,
    )


@router.post("/macc")
async def calculate_macc(
    organization_id: str,
    initiatives: List[Dict],
    db: AsyncSession = Depends(get_db)
):
    """Calculate marginal abatement cost curve."""
    return analytics_service.calculate_marginal_abatement_cost(initiatives)


@router.get("/benchmarking")
async def get_benchmarking(
    organization_id: str = Query(...),
    db: AsyncSession = Depends(get_db)
):
    """Get benchmarking analysis against industry and peers."""
    # Mock data
    org_metrics = {
        "emissions_per_employee": 5.2,
        "emissions_per_revenue": 150,
    }
    industry_benchmarks = {
        "emissions_per_employee": 4.0,
        "emissions_per_revenue": 120,
    }

    return analytics_service.benchmark_performance(
        organization_metrics=org_metrics,
        industry_benchmarks=industry_benchmarks,
    )


@router.post("/scenarios")
async def analyze_scenarios(
    organization_id: str,
    baseline_emissions: float,
    scenarios: List[Dict],
    target_year: int,
    base_year: int,
    db: AsyncSession = Depends(get_db)
):
    """Analyze different emission reduction scenarios."""
    return analytics_service.scenario_analysis(
        baseline_emissions=baseline_emissions,
        scenarios=scenarios,
        target_year=target_year,
        base_year=base_year,
    )


@router.get("/intensity-metrics")
async def get_intensity_metrics(
    organization_id: str = Query(...),
    year: int = Query(...),
    db: AsyncSession = Depends(get_db)
):
    """Get emission intensity metrics."""
    from carboniq.services.calculation import CalculationService
    calc_service = CalculationService()

    return calc_service.calculate_intensity_metrics(
        total_emissions=16500.0,
        revenue=100_000_000,
        employees=4000,
        floor_area=50000,
        production_units=1_000_000,
    )
