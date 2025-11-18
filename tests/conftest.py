"""
Pytest configuration and fixtures.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

from carboniq.main import app
from carboniq.database import Base, get_db


# Test database URL (use SQLite for testing)
TEST_DATABASE_URL = "sqlite+aiosqlite:///./test.db"

engine = create_async_engine(TEST_DATABASE_URL, echo=True)
TestingSessionLocal = async_sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)


@pytest.fixture(scope="function")
async def db_session():
    """Create a fresh database session for each test."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with TestingSessionLocal() as session:
        yield session

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture(scope="function")
def client(db_session):
    """Create a test client."""
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def sample_organization():
    """Sample organization data for testing."""
    return {
        "name": "Test Corporation",
        "legal_name": "Test Corporation Inc.",
        "industry": "technology",
        "country": "US",
        "annual_revenue": 100000000,
        "total_employees": 1000,
        "boundary_approach": "operational_control",
        "base_year": 2019,
        "base_year_emissions": 20000,
    }


@pytest.fixture
def sample_emission_data():
    """Sample emission calculation data."""
    return {
        "scope_1": 1250.5,
        "scope_2_location": 3420.8,
        "scope_2_market": 2890.3,
        "scope_3": 12450.2,
    }
