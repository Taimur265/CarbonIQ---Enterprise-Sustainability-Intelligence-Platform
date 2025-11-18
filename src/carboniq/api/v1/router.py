"""
API v1 Router - Aggregates all endpoint routers.
"""

from fastapi import APIRouter

from carboniq.api.v1.endpoints import (
    auth,
    organizations,
    facilities,
    emissions,
    energy,
    transportation,
    supply_chain,
    reports,
    targets,
    analytics,
    carbon_credits,
    dashboard,
)

api_router = APIRouter()

# Authentication
api_router.include_router(
    auth.router,
    prefix="/auth",
    tags=["Authentication"]
)

# Core entities
api_router.include_router(
    organizations.router,
    prefix="/organizations",
    tags=["Organizations"]
)

api_router.include_router(
    facilities.router,
    prefix="/facilities",
    tags=["Facilities"]
)

# Emissions data
api_router.include_router(
    emissions.router,
    prefix="/emissions",
    tags=["Emissions"]
)

api_router.include_router(
    energy.router,
    prefix="/energy",
    tags=["Energy"]
)

api_router.include_router(
    transportation.router,
    prefix="/transportation",
    tags=["Transportation"]
)

api_router.include_router(
    supply_chain.router,
    prefix="/supply-chain",
    tags=["Supply Chain"]
)

# Reporting and compliance
api_router.include_router(
    reports.router,
    prefix="/reports",
    tags=["Reports"]
)

api_router.include_router(
    targets.router,
    prefix="/targets",
    tags=["Targets"]
)

# Analytics and intelligence
api_router.include_router(
    analytics.router,
    prefix="/analytics",
    tags=["Analytics"]
)

# Carbon marketplace
api_router.include_router(
    carbon_credits.router,
    prefix="/carbon-credits",
    tags=["Carbon Credits"]
)

# Dashboard
api_router.include_router(
    dashboard.router,
    prefix="/dashboard",
    tags=["Dashboard"]
)
