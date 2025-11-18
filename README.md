# CarbonIQ - Enterprise Sustainability Intelligence Platform

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

CarbonIQ is a comprehensive, AI-powered carbon accounting and ESG (Environmental, Social, Governance) management platform that provides real-time carbon footprint tracking, predictive emissions modeling, regulatory compliance automation, and actionable sustainability insights for organizations across all industries.

## Features

### Core Capabilities

- **Multi-Scope Emissions Tracking**: Full GHG Protocol support for Scope 1, 2, and 3 emissions
- **50,000+ Emission Factors**: Comprehensive database from EPA, DEFRA, IEA, and more
- **Real-time Calculations**: Sub-second emission calculations with multiple methodologies
- **Predictive Analytics**: AI-powered forecasting and trend analysis
- **Regulatory Compliance**: Automated reporting for CDP, TCFD, GRI, SASB, EU CSRD, and more

### Key Modules

| Module | Description |
|--------|-------------|
| **Calculation Engine** | GHG Protocol-compliant emission calculations |
| **Data Acquisition** | Integration with utility bills, IoT sensors, fleet telematics |
| **Analytics** | Forecasting, anomaly detection, benchmarking |
| **Reporting** | Multi-framework report generation |
| **Carbon Credits** | Offset portfolio management |
| **Dashboard** | Executive and operational visualizations |

## Quick Start

### Prerequisites

- Python 3.10+
- PostgreSQL 14+
- Redis 6+

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/your-org/carboniq.git
   cd carboniq
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Run the application**
   ```bash
   uvicorn carboniq.main:app --reload
   ```

6. **Access the API**
   - API Documentation: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc
   - Health Check: http://localhost:8000/health

## API Usage Examples

### Calculate Emissions

#### Stationary Combustion (Scope 1)
```python
import httpx

response = httpx.post(
    "http://localhost:8000/api/v1/emissions/calculate",
    json={
        "calculation_type": "stationary_combustion",
        "parameters": {
            "fuel_type": "natural_gas",
            "fuel_quantity": 10000,
            "fuel_unit": "therm",
            "country": "US"
        }
    }
)
print(response.json())
# {'co2e_kg': 53107.36, 'co2e_tonnes': 53.11, 'scope': 'scope_1', ...}
```

#### Purchased Electricity (Scope 2)
```python
response = httpx.post(
    "http://localhost:8000/api/v1/emissions/calculate",
    json={
        "calculation_type": "purchased_electricity_location",
        "parameters": {
            "electricity_kwh": 1000000,
            "grid_region": "CAMX",
            "country": "US"
        }
    }
)
```

#### Business Travel (Scope 3)
```python
response = httpx.post(
    "http://localhost:8000/api/v1/emissions/calculate",
    json={
        "calculation_type": "business_travel_flight",
        "parameters": {
            "distance_km": 8000,
            "travel_class": "business",
            "is_round_trip": True,
            "include_rfi": True
        }
    }
)
```

### Get Emissions Summary

```python
response = httpx.get(
    "http://localhost:8000/api/v1/emissions/summary",
    params={"organization_id": "org-123", "year": 2023}
)
```

### Generate GHG Inventory Report

```python
response = httpx.post(
    "http://localhost:8000/api/v1/reports/ghg-inventory",
    params={"organization_id": "org-123", "year": 2023}
)
```

### Get SBTi Target Trajectory

```python
response = httpx.get(
    "http://localhost:8000/api/v1/targets/sbti-trajectory",
    params={
        "organization_id": "org-123",
        "target_type": "1.5C"
    }
)
```

## Project Structure

```
carboniq/
├── src/
│   └── carboniq/
│       ├── api/
│       │   └── v1/
│       │       ├── endpoints/      # API route handlers
│       │       └── schemas/        # Pydantic models
│       ├── models/                 # SQLAlchemy database models
│       ├── services/               # Business logic
│       │   ├── calculation.py      # Emission calculations
│       │   ├── emission_factors.py # Factor database
│       │   ├── analytics.py        # Analytics & ML
│       │   └── reporting.py        # Report generation
│       ├── config.py               # Configuration
│       ├── database.py             # Database setup
│       └── main.py                 # FastAPI application
├── tests/                          # Test suite
├── requirements.txt
└── pyproject.toml
```

## Supported Calculation Types

### Scope 1 - Direct Emissions
- Stationary combustion (natural gas, diesel, propane, fuel oil)
- Mobile combustion (fleet vehicles, aircraft)
- Fugitive emissions (refrigerants, SF6)
- Process emissions

### Scope 2 - Indirect Energy Emissions
- Purchased electricity (location-based)
- Purchased electricity (market-based with RECs)
- Purchased heat/steam/cooling

### Scope 3 - Value Chain Emissions
- Purchased goods and services (spend-based, supplier-specific)
- Business travel (air, rail, car)
- Employee commuting
- Upstream transportation
- Waste disposal

## Compliance Frameworks

CarbonIQ supports automated reporting for:

- **CDP** Climate Change
- **TCFD** Recommendations
- **GRI** Standards (300 series)
- **SASB** Industry Standards
- **EU CSRD/ESRS**
- **SEC** Climate Rules
- **ISO 14064**
- **UK SECR**
- **SBTi** Target Setting

## Testing

Run the test suite:

```bash
pytest tests/ -v --cov=src/carboniq
```

Run specific tests:

```bash
pytest tests/test_calculation.py -v
pytest tests/test_analytics.py -v
pytest tests/test_api.py -v
```

## Configuration

Key environment variables:

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | Required |
| `REDIS_URL` | Redis connection string | `redis://localhost:6379/0` |
| `JWT_SECRET_KEY` | JWT signing key | Required |
| `API_V1_PREFIX` | API version prefix | `/api/v1` |

## Docker Deployment

```bash
# Build and run with Docker Compose
docker-compose up -d

# View logs
docker-compose logs -f api
```

## Development

### Code Style

```bash
# Format code
black src/ tests/

# Lint
ruff src/ tests/

# Type check
mypy src/
```

### Database Migrations

```bash
# Create migration
alembic revision --autogenerate -m "Description"

# Apply migrations
alembic upgrade head
```

## Performance

- **Calculation Speed**: <100ms for standard calculations
- **API Response Time**: <200ms (95th percentile)
- **Concurrent Users**: 10,000+ supported
- **Data Processing**: 10M+ records/hour

## License

This project is licensed under the MIT License.
