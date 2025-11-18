"""
CarbonIQ - Main FastAPI Application
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware

from carboniq.config import get_settings
from carboniq.api.v1.router import api_router
from carboniq.database import init_db


settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    await init_db()
    yield
    # Shutdown
    pass


def create_application() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title="CarbonIQ",
        description="""
        ## Enterprise Sustainability Intelligence Platform

        CarbonIQ provides comprehensive carbon accounting and ESG management capabilities:

        - **Carbon Footprint Tracking**: Real-time Scope 1, 2, and 3 emissions monitoring
        - **GHG Protocol Compliance**: Full support for GHG Protocol, ISO 14064, and SBTi
        - **Predictive Analytics**: AI-powered emissions forecasting and scenario modeling
        - **Regulatory Compliance**: Automated reporting for CDP, TCFD, GRI, SASB, and more
        - **Carbon Marketplace**: Offset procurement and internal carbon pricing
        - **Supply Chain Intelligence**: Scope 3 emissions tracking and supplier engagement
        """,
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )

    # Add middleware
    app.add_middleware(GZipMiddleware, minimum_size=1000)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include API router
    app.include_router(api_router, prefix=settings.api_v1_prefix)

    @app.get("/health")
    async def health_check():
        """Health check endpoint."""
        return {
            "status": "healthy",
            "service": "CarbonIQ",
            "version": "1.0.0"
        }

    return app


app = create_application()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "carboniq.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
    )
