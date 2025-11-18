"""
Tests for the Analytics Service.
"""

import pytest
from carboniq.services.analytics import AnalyticsService


class TestAnalyticsService:
    """Tests for AnalyticsService."""

    def setup_method(self):
        """Set up test fixtures."""
        self.analytics = AnalyticsService()

    def test_forecast_emissions_linear(self):
        """Test linear emissions forecasting."""
        historical_data = [
            {"date": "2023-01", "value": 1500},
            {"date": "2023-02", "value": 1480},
            {"date": "2023-03", "value": 1460},
            {"date": "2023-04", "value": 1440},
            {"date": "2023-05", "value": 1420},
        ]

        result = self.analytics.forecast_emissions(
            historical_data=historical_data,
            periods=6,
            method="linear",
        )

        assert "forecasts" in result
        assert len(result["forecasts"]) == 6
        assert result["trend"] == "decreasing"
        assert "r_squared" in result

    def test_forecast_insufficient_data(self):
        """Test forecast with insufficient data."""
        result = self.analytics.forecast_emissions(
            historical_data=[{"date": "2023-01", "value": 100}],
            periods=6,
        )

        assert "error" in result

    def test_calculate_trend(self):
        """Test trend calculation."""
        data = [100, 110, 120, 130, 140]

        result = self.analytics.calculate_trend(data)

        assert result["trend_direction"] == "increasing"
        assert result["total_change"] == 40
        assert result["percent_change"] == 40.0

    def test_detect_anomalies_zscore(self):
        """Test anomaly detection with z-score method."""
        data = [100, 102, 98, 105, 250, 103, 99, 101]  # 250 is anomaly

        result = self.analytics.detect_anomalies(
            data=data,
            method="zscore",
            threshold=2.0,
        )

        assert result["total_anomalies"] >= 1
        anomaly_values = [a["value"] for a in result["anomalies"]]
        assert 250 in anomaly_values

    def test_detect_anomalies_iqr(self):
        """Test anomaly detection with IQR method."""
        data = [100, 102, 98, 105, 250, 103, 99, 101]

        result = self.analytics.detect_anomalies(
            data=data,
            method="iqr",
            threshold=1.5,
        )

        assert result["total_anomalies"] >= 1

    def test_identify_reduction_opportunities(self):
        """Test reduction opportunity identification."""
        emissions = {
            "electricity": 3500,
            "natural_gas": 1200,
            "fleet": 800,
        }
        benchmarks = {
            "electricity": 2800,
            "natural_gas": 1000,
            "fleet": 600,
        }

        result = self.analytics.identify_reduction_opportunities(
            emissions_by_source=emissions,
            benchmarks=benchmarks,
        )

        assert len(result) == 3
        assert result[0]["source"] == "electricity"  # Highest reduction potential

    def test_marginal_abatement_cost(self):
        """Test MACC calculation."""
        initiatives = [
            {"name": "LED Lighting", "reduction_tco2e": 100, "cost_per_tco2e": -20},
            {"name": "Solar PV", "reduction_tco2e": 500, "cost_per_tco2e": 50},
            {"name": "EV Fleet", "reduction_tco2e": 200, "cost_per_tco2e": 100},
        ]

        result = self.analytics.calculate_marginal_abatement_cost(initiatives)

        assert result["total_reduction_tco2e"] == 800
        assert result["negative_cost_options"] == 1
        # Should be sorted by cost
        assert result["macc_curve"][0]["name"] == "LED Lighting"

    def test_benchmark_performance(self):
        """Test benchmarking analysis."""
        org_metrics = {
            "emissions_per_employee": 5.0,
            "emissions_per_revenue": 150,
        }
        industry_benchmarks = {
            "emissions_per_employee": 4.0,
            "emissions_per_revenue": 120,
        }

        result = self.analytics.benchmark_performance(
            organization_metrics=org_metrics,
            industry_benchmarks=industry_benchmarks,
        )

        assert "overall_score" in result
        assert len(result["areas_for_improvement"]) == 2

    def test_scenario_analysis(self):
        """Test scenario analysis."""
        scenarios = [
            {
                "name": "Business as Usual",
                "annual_reduction_rate": 2,
                "initiatives": [],
            },
            {
                "name": "Aggressive",
                "annual_reduction_rate": 5,
                "initiatives": [
                    {"implementation_year": 2025, "reduction": 500, "cost": 100000},
                ],
            },
        ]

        result = self.analytics.scenario_analysis(
            baseline_emissions=10000,
            scenarios=scenarios,
            target_year=2030,
            base_year=2020,
        )

        assert len(result["scenarios"]) == 2
        # Aggressive scenario should have lower final emissions
        bau = next(s for s in result["scenarios"] if s["name"] == "Business as Usual")
        aggressive = next(s for s in result["scenarios"] if s["name"] == "Aggressive")
        assert aggressive["final_emissions"] < bau["final_emissions"]

    def test_sbti_trajectory(self):
        """Test SBTi trajectory calculation."""
        result = self.analytics.calculate_sbti_trajectory(
            base_year=2020,
            base_year_emissions=10000,
            target_year=2030,
            target_type="1.5C",
        )

        assert result["target_type"] == "1.5C"
        assert result["annual_reduction_rate"] == 4.2
        assert len(result["trajectory"]) == 11  # 2020-2030
        assert result["trajectory"][-1]["target_emissions"] < 10000
