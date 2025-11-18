"""
Tests for the Carbon Calculation Engine.
"""

import pytest
from carboniq.services.calculation import CalculationService
from carboniq.services.emission_factors import EmissionFactorService


class TestCalculationService:
    """Tests for CalculationService."""

    def setup_method(self):
        """Set up test fixtures."""
        self.calc_service = CalculationService()

    def test_stationary_combustion_natural_gas(self):
        """Test natural gas stationary combustion calculation."""
        result = self.calc_service.calculate_stationary_combustion(
            fuel_type="natural_gas",
            fuel_quantity=1000,  # therms
            fuel_unit="therm",
            country="US",
        )

        assert "co2_kg" in result
        assert "co2e_kg" in result
        assert "co2e_tonnes" in result
        assert result["scope"] == "scope_1"
        assert result["method"] == "emission_factor"
        assert result["co2e_kg"] > 0

    def test_stationary_combustion_diesel(self):
        """Test diesel stationary combustion calculation."""
        result = self.calc_service.calculate_stationary_combustion(
            fuel_type="diesel",
            fuel_quantity=500,  # gallons
            fuel_unit="gallon",
        )

        assert result["co2e_kg"] > 0
        assert result["scope"] == "scope_1"

    def test_mobile_combustion_gasoline(self):
        """Test gasoline mobile combustion calculation."""
        result = self.calc_service.calculate_mobile_combustion(
            fuel_type="gasoline",
            fuel_quantity=1000,  # gallons
            fuel_unit="gallon",
            vehicle_type="passenger_car",
        )

        assert result["co2e_kg"] > 0
        assert result["scope"] == "scope_1"

    def test_fugitive_emissions_r410a(self):
        """Test fugitive emissions calculation for R-410A."""
        result = self.calc_service.calculate_fugitive_emissions(
            gas_type="r410a",
            quantity=10,  # kg
            unit="kg",
        )

        assert result["co2e_kg"] > 0
        # R-410A has GWP of 1924
        assert result["co2e_kg"] == 10 * 1924

    def test_purchased_electricity_location_based(self):
        """Test location-based electricity calculation."""
        result = self.calc_service.calculate_purchased_electricity_location(
            electricity_kwh=100000,
            grid_region="CAMX",
            country="US",
        )

        assert result["co2e_kg"] > 0
        assert result["scope"] == "scope_2_location"
        assert "grid_region" in result

    def test_purchased_electricity_market_based(self):
        """Test market-based electricity calculation."""
        result = self.calc_service.calculate_purchased_electricity_market(
            electricity_kwh=100000,
            supplier_factor=0.1,  # Low-carbon supplier
            rec_percentage=50,
        )

        assert result["co2e_kg"] >= 0
        assert result["scope"] == "scope_2_market"
        assert result["rec_percentage"] == 50

    def test_business_travel_flight_economy(self):
        """Test flight emissions calculation for economy class."""
        result = self.calc_service.calculate_business_travel_flight(
            distance_km=5000,
            travel_class="economy",
            is_round_trip=True,
            include_rfi=True,
        )

        assert result["co2e_kg"] > 0
        assert result["scope"] == "scope_3"
        assert result["scope_3_category"] == "6_business_travel"
        assert result["distance_km"] == 10000  # Round trip

    def test_business_travel_flight_business_class(self):
        """Test flight emissions for business class are higher than economy."""
        economy = self.calc_service.calculate_business_travel_flight(
            distance_km=5000,
            travel_class="economy",
        )
        business = self.calc_service.calculate_business_travel_flight(
            distance_km=5000,
            travel_class="business",
        )

        assert business["co2e_kg"] > economy["co2e_kg"]

    def test_employee_commuting_car(self):
        """Test employee commuting calculation."""
        result = self.calc_service.calculate_employee_commuting(
            distance_km=20,  # One way
            commute_mode="car_alone",
            days_per_week=5,
            weeks_per_year=48,
        )

        assert result["co2e_kg"] > 0
        assert result["scope"] == "scope_3"
        assert result["scope_3_category"] == "7_employee_commuting"
        assert result["annual_distance_km"] == 20 * 2 * 5 * 48

    def test_employee_commuting_public_transit(self):
        """Test public transit has lower emissions than car."""
        car = self.calc_service.calculate_employee_commuting(
            distance_km=20,
            commute_mode="car_alone",
            days_per_week=5,
        )
        transit = self.calc_service.calculate_employee_commuting(
            distance_km=20,
            commute_mode="public_transit",
            days_per_week=5,
        )

        assert transit["co2e_kg"] < car["co2e_kg"]

    def test_waste_disposal_landfill(self):
        """Test waste disposal emissions calculation."""
        result = self.calc_service.calculate_waste_disposal(
            waste_kg=1000,
            waste_type="mixed_msw",
            disposal_method="landfill",
        )

        assert result["co2e_kg"] > 0
        assert result["scope"] == "scope_3"
        assert result["scope_3_category"] == "5_waste_operations"

    def test_upstream_transportation(self):
        """Test upstream transportation calculation."""
        result = self.calc_service.calculate_upstream_transportation(
            weight_tonnes=100,
            distance_km=500,
            transport_mode="road",
        )

        assert result["co2e_kg"] > 0
        assert result["scope"] == "scope_3"
        assert result["tonne_km"] == 50000

    def test_total_emissions_calculation(self):
        """Test total emissions aggregation."""
        result = self.calc_service.calculate_total_emissions(
            scope_1=1000,
            scope_2_location=2000,
            scope_2_market=1500,
            scope_3=5000,
            use_market_based=True,
        )

        assert result["scope_1"] == 1000
        assert result["scope_2_used"] == 1500
        assert result["total_emissions"] == 7500
        assert result["unit"] == "tCO2e"

    def test_intensity_metrics(self):
        """Test intensity metrics calculation."""
        result = self.calc_service.calculate_intensity_metrics(
            total_emissions=10000,
            revenue=100_000_000,
            employees=1000,
            floor_area=50000,
        )

        assert "per_million_revenue" in result
        assert "per_employee" in result
        assert "per_sqm" in result
        assert result["per_employee"] == 10.0


class TestEmissionFactorService:
    """Tests for EmissionFactorService."""

    def setup_method(self):
        """Set up test fixtures."""
        self.ef_service = EmissionFactorService()

    def test_grid_factor_retrieval(self):
        """Test grid emission factor retrieval."""
        factor = self.ef_service.get_grid_emission_factors(
            grid_region="CAMX",
            country="US",
        )

        assert "total_factor" in factor
        assert factor["total_factor"] > 0

    def test_grid_factor_default(self):
        """Test default grid factor for unknown region."""
        factor = self.ef_service.get_grid_emission_factors(
            grid_region="UNKNOWN",
            country="US",
        )

        assert "total_factor" in factor

    def test_flight_factors(self):
        """Test flight emission factor retrieval."""
        economy = self.ef_service.get_flight_emission_factors("economy")
        business = self.ef_service.get_flight_emission_factors("business")

        assert economy["total_factor"] < business["total_factor"]

    def test_commute_factors(self):
        """Test commute emission factors."""
        car = self.ef_service.get_commute_emission_factors("car_alone")
        bike = self.ef_service.get_commute_emission_factors("bicycle")

        assert car["total_factor"] > 0
        assert bike["total_factor"] == 0

    def test_freight_factors(self):
        """Test freight emission factors."""
        road = self.ef_service.get_freight_emission_factors("road")
        rail = self.ef_service.get_freight_emission_factors("rail")

        assert road["total_factor"] > rail["total_factor"]
