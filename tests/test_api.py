"""
Tests for API endpoints.
"""

import pytest
from fastapi.testclient import TestClient
from carboniq.main import app


client = TestClient(app)


class TestHealthEndpoint:
    """Test health check endpoint."""

    def test_health_check(self):
        """Test health check returns healthy status."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "CarbonIQ"


class TestEmissionsEndpoint:
    """Test emissions calculation endpoints."""

    def test_calculate_stationary_combustion(self):
        """Test stationary combustion calculation endpoint."""
        response = client.post(
            "/api/v1/emissions/calculate",
            json={
                "calculation_type": "stationary_combustion",
                "parameters": {
                    "fuel_type": "natural_gas",
                    "fuel_quantity": 1000,
                    "fuel_unit": "therm",
                    "country": "US",
                }
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert "co2e_kg" in data
        assert "co2e_tonnes" in data
        assert data["scope"] == "scope_1"

    def test_calculate_electricity_location(self):
        """Test location-based electricity calculation."""
        response = client.post(
            "/api/v1/emissions/calculate",
            json={
                "calculation_type": "purchased_electricity_location",
                "parameters": {
                    "electricity_kwh": 100000,
                    "grid_region": "CAMX",
                    "country": "US",
                }
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["scope"] == "scope_2_location"

    def test_calculate_business_travel(self):
        """Test business travel flight calculation."""
        response = client.post(
            "/api/v1/emissions/calculate",
            json={
                "calculation_type": "business_travel_flight",
                "parameters": {
                    "distance_km": 5000,
                    "travel_class": "economy",
                    "is_round_trip": True,
                }
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["scope"] == "scope_3"
        assert data["scope_3_category"] == "6_business_travel"

    def test_calculate_invalid_type(self):
        """Test invalid calculation type returns error."""
        response = client.post(
            "/api/v1/emissions/calculate",
            json={
                "calculation_type": "invalid_type",
                "parameters": {}
            }
        )
        assert response.status_code == 400

    def test_get_emissions_summary(self):
        """Test emissions summary endpoint."""
        response = client.get(
            "/api/v1/emissions/summary",
            params={"organization_id": "org-123", "year": 2023}
        )
        assert response.status_code == 200
        data = response.json()
        assert "scope_1_total" in data
        assert "scope_2_location_total" in data
        assert "scope_3_total" in data


class TestOrganizationsEndpoint:
    """Test organization endpoints."""

    def test_create_organization(self):
        """Test organization creation."""
        response = client.post(
            "/api/v1/organizations",
            json={
                "name": "Test Corp",
                "industry": "technology",
                "country": "US",
            }
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Test Corp"

    def test_get_organization_emissions_summary(self):
        """Test organization emissions summary."""
        response = client.get(
            "/api/v1/organizations/org-123/emissions-summary",
            params={"year": 2023}
        )
        assert response.status_code == 200


class TestAnalyticsEndpoint:
    """Test analytics endpoints."""

    def test_forecast_emissions(self):
        """Test emissions forecast endpoint."""
        response = client.post(
            "/api/v1/analytics/forecast",
            params={"organization_id": "org-123", "periods": 12}
        )
        assert response.status_code == 200

    def test_get_trends(self):
        """Test trends endpoint."""
        response = client.get(
            "/api/v1/analytics/trends",
            params={"organization_id": "org-123"}
        )
        assert response.status_code == 200

    def test_get_benchmarking(self):
        """Test benchmarking endpoint."""
        response = client.get(
            "/api/v1/analytics/benchmarking",
            params={"organization_id": "org-123"}
        )
        assert response.status_code == 200


class TestDashboardEndpoint:
    """Test dashboard endpoints."""

    def test_get_dashboard_summary(self):
        """Test dashboard summary endpoint."""
        response = client.get(
            "/api/v1/dashboard/summary",
            params={"organization_id": "org-123"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "total_emissions_tco2e" in data
        assert "scope_breakdown" in data

    def test_get_kpis(self):
        """Test KPIs endpoint."""
        response = client.get(
            "/api/v1/dashboard/kpis",
            params={"organization_id": "org-123", "year": 2023}
        )
        assert response.status_code == 200


class TestReportsEndpoint:
    """Test reporting endpoints."""

    def test_list_frameworks(self):
        """Test list compliance frameworks."""
        response = client.get("/api/v1/reports/frameworks")
        assert response.status_code == 200
        data = response.json()
        assert "frameworks" in data

    def test_generate_ghg_inventory(self):
        """Test GHG inventory generation."""
        response = client.post(
            "/api/v1/reports/ghg-inventory",
            params={"organization_id": "org-123", "year": 2023}
        )
        assert response.status_code == 200


class TestTargetsEndpoint:
    """Test targets endpoints."""

    def test_get_sbti_trajectory(self):
        """Test SBTi trajectory endpoint."""
        response = client.get(
            "/api/v1/targets/sbti-trajectory",
            params={"organization_id": "org-123", "target_type": "1.5C"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "trajectory" in data
        assert data["target_type"] == "1.5C"
