"""
Emissions management and calculation endpoints.
"""

from datetime import datetime
from typing import List, Dict

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from carboniq.database import get_db
from carboniq.services.calculation import CalculationService
from carboniq.api.v1.schemas.emissions import (
    EmissionSourceCreate,
    EmissionRecordCreate,
    EmissionRecordResponse,
    CalculationRequest,
    CalculationResponse,
    EmissionsSummary,
)

router = APIRouter()
calculation_service = CalculationService()


@router.post("/calculate", response_model=CalculationResponse)
async def calculate_emissions(
    request: CalculationRequest,
):
    """
    Calculate emissions for an activity.

    Supported calculation types:
    - stationary_combustion
    - mobile_combustion
    - purchased_electricity
    - business_travel_flight
    - employee_commuting
    - waste_disposal
    - upstream_transportation
    """
    calc_type = request.calculation_type
    params = request.parameters

    try:
        if calc_type == "stationary_combustion":
            result = calculation_service.calculate_stationary_combustion(
                fuel_type=params.get("fuel_type"),
                fuel_quantity=params.get("fuel_quantity"),
                fuel_unit=params.get("fuel_unit"),
                country=params.get("country", "US"),
                year=params.get("year", 2023),
            )
        elif calc_type == "mobile_combustion":
            result = calculation_service.calculate_mobile_combustion(
                fuel_type=params.get("fuel_type"),
                fuel_quantity=params.get("fuel_quantity"),
                fuel_unit=params.get("fuel_unit"),
                vehicle_type=params.get("vehicle_type", "passenger_car"),
                country=params.get("country", "US"),
            )
        elif calc_type == "purchased_electricity_location":
            result = calculation_service.calculate_purchased_electricity_location(
                electricity_kwh=params.get("electricity_kwh"),
                grid_region=params.get("grid_region"),
                country=params.get("country", "US"),
                year=params.get("year", 2023),
            )
        elif calc_type == "purchased_electricity_market":
            result = calculation_service.calculate_purchased_electricity_market(
                electricity_kwh=params.get("electricity_kwh"),
                supplier_factor=params.get("supplier_factor"),
                rec_percentage=params.get("rec_percentage", 0),
                grid_region=params.get("grid_region", "US"),
            )
        elif calc_type == "business_travel_flight":
            result = calculation_service.calculate_business_travel_flight(
                distance_km=params.get("distance_km"),
                travel_class=params.get("travel_class", "economy"),
                is_round_trip=params.get("is_round_trip", False),
                include_rfi=params.get("include_rfi", True),
            )
        elif calc_type == "employee_commuting":
            result = calculation_service.calculate_employee_commuting(
                distance_km=params.get("distance_km"),
                commute_mode=params.get("commute_mode"),
                days_per_week=params.get("days_per_week"),
                weeks_per_year=params.get("weeks_per_year", 48),
            )
        elif calc_type == "waste_disposal":
            result = calculation_service.calculate_waste_disposal(
                waste_kg=params.get("waste_kg"),
                waste_type=params.get("waste_type"),
                disposal_method=params.get("disposal_method"),
                country=params.get("country", "US"),
            )
        elif calc_type == "upstream_transportation":
            result = calculation_service.calculate_upstream_transportation(
                weight_tonnes=params.get("weight_tonnes"),
                distance_km=params.get("distance_km"),
                transport_mode=params.get("transport_mode"),
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unknown calculation type: {calc_type}"
            )

        return CalculationResponse(
            co2_kg=result.get("co2_kg"),
            ch4_kg=result.get("ch4_kg"),
            n2o_kg=result.get("n2o_kg"),
            co2e_kg=result["co2e_kg"],
            co2e_tonnes=result["co2e_tonnes"],
            scope=result["scope"],
            scope_3_category=result.get("scope_3_category"),
            method=result["method"],
            additional_data={k: v for k, v in result.items()
                          if k not in ["co2_kg", "ch4_kg", "n2o_kg", "co2e_kg",
                                      "co2e_tonnes", "scope", "scope_3_category", "method"]}
        )
    except KeyError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Missing required parameter: {e}"
        )


@router.post("/sources", status_code=status.HTTP_201_CREATED)
async def create_emission_source(
    organization_id: str,
    source_data: EmissionSourceCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new emission source.
    """
    return {
        "id": "source-123",
        "organization_id": organization_id,
        **source_data.model_dump(),
        "is_active": True,
        "created_at": datetime.utcnow(),
    }


@router.get("/sources")
async def list_emission_sources(
    organization_id: str = Query(...),
    scope: str = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """
    List emission sources for an organization.
    """
    return []


@router.post("/records", response_model=EmissionRecordResponse, status_code=status.HTTP_201_CREATED)
async def create_emission_record(
    organization_id: str,
    record_data: EmissionRecordCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new emission record.
    """
    # Calculate emissions based on activity data
    # This would use the calculation service

    return {
        "id": "record-123",
        "organization_id": organization_id,
        **record_data.model_dump(),
        "co2_emissions": 1000.0,
        "ch4_emissions": 0.5,
        "n2o_emissions": 0.1,
        "other_ghg_emissions": 0,
        "total_emissions": 1015.0,
        "scope": "scope_1",
        "scope_3_category": None,
        "biogenic_emissions": 0,
        "calculation_method": "emission_factor",
        "data_quality_score": 3,
        "verified": False,
        "created_at": datetime.utcnow(),
    }


@router.get("/records", response_model=List[EmissionRecordResponse])
async def list_emission_records(
    organization_id: str = Query(...),
    year: int = Query(None),
    scope: str = Query(None),
    facility_id: str = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: AsyncSession = Depends(get_db)
):
    """
    List emission records with filtering.
    """
    return []


@router.get("/summary", response_model=EmissionsSummary)
async def get_emissions_summary(
    organization_id: str = Query(...),
    year: int = Query(..., ge=2000, le=2100),
    db: AsyncSession = Depends(get_db)
):
    """
    Get emissions summary for an organization and year.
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
        "year_over_year_change": -5.2,
        "intensity_metrics": {
            "per_employee": 4.2,
            "per_million_revenue": 125.5,
        }
    }


@router.get("/breakdown")
async def get_emissions_breakdown(
    organization_id: str = Query(...),
    year: int = Query(...),
    breakdown_by: str = Query("scope"),  # scope, source_type, facility, month
    db: AsyncSession = Depends(get_db)
):
    """
    Get emissions breakdown by various dimensions.
    """
    return {
        "organization_id": organization_id,
        "year": year,
        "breakdown_by": breakdown_by,
        "data": {}
    }


@router.get("/factors")
async def list_emission_factors(
    category: str = Query(None),
    source: str = Query(None),
    country: str = Query(None),
    search: str = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
):
    """
    List available emission factors.
    """
    return {
        "total": 0,
        "factors": []
    }
