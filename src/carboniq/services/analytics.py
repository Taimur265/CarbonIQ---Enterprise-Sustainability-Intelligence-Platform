"""
Analytics and Intelligence Service - Predictive modeling and insights.

Provides:
- Emissions forecasting
- Trend analysis
- Anomaly detection
- Reduction opportunity identification
- Benchmarking
"""

from datetime import date, datetime
from typing import List, Dict, Optional, Tuple
import numpy as np
from scipy import stats


class AnalyticsService:
    """
    Analytics service for emissions intelligence and insights.
    """

    def forecast_emissions(
        self,
        historical_data: List[Dict],
        periods: int = 12,
        method: str = "linear",
        include_confidence: bool = True,
    ) -> Dict:
        """
        Forecast future emissions based on historical data.

        Args:
            historical_data: List of {date, value} records
            periods: Number of periods to forecast
            method: Forecasting method (linear, exponential, prophet)
            include_confidence: Include confidence intervals

        Returns:
            Forecast results with predictions and confidence intervals
        """
        if len(historical_data) < 3:
            return {"error": "Insufficient data for forecasting"}

        # Extract values
        values = [d["value"] for d in historical_data]
        n = len(values)

        if method == "linear":
            # Linear regression forecast
            x = np.arange(n)
            slope, intercept, r_value, p_value, std_err = stats.linregress(x, values)

            # Generate forecasts
            future_x = np.arange(n, n + periods)
            forecasts = slope * future_x + intercept

            # Calculate confidence intervals
            if include_confidence:
                residuals = values - (slope * x + intercept)
                mse = np.sum(residuals**2) / (n - 2)
                se = np.sqrt(mse)

                lower = forecasts - 1.96 * se
                upper = forecasts + 1.96 * se
            else:
                lower = upper = forecasts

            return {
                "forecasts": [round(f, 2) for f in forecasts.tolist()],
                "lower_bound": [round(l, 2) for l in lower.tolist()],
                "upper_bound": [round(u, 2) for u in upper.tolist()],
                "trend": "increasing" if slope > 0 else "decreasing",
                "trend_slope": round(slope, 4),
                "r_squared": round(r_value**2, 4),
                "method": method,
            }

        elif method == "exponential":
            # Simple exponential smoothing
            alpha = 0.3
            smoothed = [values[0]]
            for i in range(1, n):
                smoothed.append(alpha * values[i] + (1 - alpha) * smoothed[-1])

            # Forecast using last smoothed value
            last_value = smoothed[-1]
            forecasts = [last_value] * periods

            return {
                "forecasts": [round(f, 2) for f in forecasts],
                "method": method,
                "alpha": alpha,
            }

        return {"error": f"Unknown method: {method}"}

    def calculate_trend(
        self,
        data: List[float],
        period_type: str = "monthly",
    ) -> Dict:
        """
        Calculate trend statistics for a data series.

        Args:
            data: List of values
            period_type: Type of periods (monthly, quarterly, annual)

        Returns:
            Trend analysis results
        """
        if len(data) < 2:
            return {"error": "Insufficient data"}

        n = len(data)
        x = np.arange(n)

        # Linear regression
        slope, intercept, r_value, p_value, std_err = stats.linregress(x, data)

        # Calculate changes
        total_change = data[-1] - data[0]
        percent_change = (total_change / data[0] * 100) if data[0] != 0 else 0

        # Period-over-period changes
        changes = [data[i] - data[i-1] for i in range(1, n)]
        avg_change = np.mean(changes)

        # Volatility
        volatility = np.std(data) / np.mean(data) * 100 if np.mean(data) != 0 else 0

        return {
            "total_change": round(total_change, 2),
            "percent_change": round(percent_change, 2),
            "average_period_change": round(avg_change, 2),
            "trend_direction": "increasing" if slope > 0 else "decreasing",
            "trend_strength": abs(round(r_value, 4)),
            "volatility_percent": round(volatility, 2),
            "min_value": round(min(data), 2),
            "max_value": round(max(data), 2),
            "mean_value": round(np.mean(data), 2),
        }

    def detect_anomalies(
        self,
        data: List[float],
        method: str = "zscore",
        threshold: float = 2.5,
    ) -> Dict:
        """
        Detect anomalies in emissions data.

        Args:
            data: List of values
            method: Detection method (zscore, iqr)
            threshold: Threshold for anomaly detection

        Returns:
            List of anomaly indices and values
        """
        if len(data) < 5:
            return {"anomalies": [], "error": "Insufficient data"}

        anomalies = []

        if method == "zscore":
            mean = np.mean(data)
            std = np.std(data)
            if std == 0:
                return {"anomalies": [], "message": "No variation in data"}

            for i, value in enumerate(data):
                zscore = abs((value - mean) / std)
                if zscore > threshold:
                    anomalies.append({
                        "index": i,
                        "value": round(value, 2),
                        "zscore": round(zscore, 2),
                        "type": "high" if value > mean else "low",
                    })

        elif method == "iqr":
            q1 = np.percentile(data, 25)
            q3 = np.percentile(data, 75)
            iqr = q3 - q1
            lower_bound = q1 - threshold * iqr
            upper_bound = q3 + threshold * iqr

            for i, value in enumerate(data):
                if value < lower_bound or value > upper_bound:
                    anomalies.append({
                        "index": i,
                        "value": round(value, 2),
                        "type": "high" if value > upper_bound else "low",
                    })

        return {
            "anomalies": anomalies,
            "total_anomalies": len(anomalies),
            "method": method,
            "threshold": threshold,
        }

    def identify_reduction_opportunities(
        self,
        emissions_by_source: Dict[str, float],
        benchmarks: Dict[str, float],
        cost_factors: Optional[Dict[str, float]] = None,
    ) -> List[Dict]:
        """
        Identify emission reduction opportunities based on benchmarks.

        Args:
            emissions_by_source: Current emissions by source
            benchmarks: Industry benchmark values
            cost_factors: Cost per tCO2e reduction by source

        Returns:
            List of opportunities with potential and priority
        """
        opportunities = []

        for source, current in emissions_by_source.items():
            if source in benchmarks:
                benchmark = benchmarks[source]
                gap = current - benchmark

                if gap > 0:
                    reduction_potential = gap
                    percent_improvement = (gap / current * 100) if current > 0 else 0

                    opportunity = {
                        "source": source,
                        "current_emissions": round(current, 2),
                        "benchmark": round(benchmark, 2),
                        "reduction_potential_tco2e": round(reduction_potential, 2),
                        "improvement_percent": round(percent_improvement, 2),
                    }

                    # Add cost analysis if available
                    if cost_factors and source in cost_factors:
                        cost = reduction_potential * cost_factors[source]
                        opportunity["estimated_cost"] = round(cost, 2)
                        opportunity["cost_per_tco2e"] = round(cost_factors[source], 2)

                    opportunities.append(opportunity)

        # Sort by reduction potential
        opportunities.sort(key=lambda x: x["reduction_potential_tco2e"], reverse=True)

        return opportunities

    def calculate_marginal_abatement_cost(
        self,
        initiatives: List[Dict],
    ) -> Dict:
        """
        Calculate marginal abatement cost curve (MACC).

        Args:
            initiatives: List of reduction initiatives with cost and reduction

        Returns:
            MACC data for visualization
        """
        # Sort initiatives by cost per tonne
        sorted_initiatives = sorted(
            initiatives,
            key=lambda x: x.get("cost_per_tco2e", 0)
        )

        macc_data = []
        cumulative_reduction = 0

        for initiative in sorted_initiatives:
            reduction = initiative.get("reduction_tco2e", 0)
            cost_per_tonne = initiative.get("cost_per_tco2e", 0)

            macc_data.append({
                "name": initiative.get("name", "Unknown"),
                "reduction_tco2e": round(reduction, 2),
                "cost_per_tco2e": round(cost_per_tonne, 2),
                "cumulative_reduction": round(cumulative_reduction + reduction, 2),
                "total_cost": round(reduction * cost_per_tonne, 2),
                "is_negative_cost": cost_per_tonne < 0,
            })

            cumulative_reduction += reduction

        # Calculate summary statistics
        total_reduction = sum(i.get("reduction_tco2e", 0) for i in sorted_initiatives)
        total_cost = sum(
            i.get("reduction_tco2e", 0) * i.get("cost_per_tco2e", 0)
            for i in sorted_initiatives
        )
        avg_cost = total_cost / total_reduction if total_reduction > 0 else 0

        return {
            "macc_curve": macc_data,
            "total_reduction_tco2e": round(total_reduction, 2),
            "total_cost": round(total_cost, 2),
            "average_cost_per_tco2e": round(avg_cost, 2),
            "negative_cost_options": len([i for i in macc_data if i["is_negative_cost"]]),
        }

    def benchmark_performance(
        self,
        organization_metrics: Dict,
        industry_benchmarks: Dict,
        peer_data: Optional[List[Dict]] = None,
    ) -> Dict:
        """
        Benchmark organization performance against industry and peers.

        Args:
            organization_metrics: Organization's emission metrics
            industry_benchmarks: Industry average benchmarks
            peer_data: Optional peer organization data

        Returns:
            Benchmarking analysis results
        """
        results = {
            "metrics": {},
            "overall_score": 0,
            "areas_of_strength": [],
            "areas_for_improvement": [],
        }

        total_score = 0
        metric_count = 0

        for metric, value in organization_metrics.items():
            if metric in industry_benchmarks:
                benchmark = industry_benchmarks[metric]
                gap = value - benchmark
                percent_gap = (gap / benchmark * 100) if benchmark != 0 else 0

                # Score: 100 = at benchmark, higher = better performance
                if gap <= 0:  # Better than benchmark
                    score = 100 + abs(percent_gap)
                else:  # Worse than benchmark
                    score = max(0, 100 - percent_gap)

                metric_result = {
                    "value": round(value, 4),
                    "benchmark": round(benchmark, 4),
                    "gap": round(gap, 4),
                    "gap_percent": round(percent_gap, 2),
                    "score": round(score, 2),
                    "performance": "above_average" if gap <= 0 else "below_average",
                }

                results["metrics"][metric] = metric_result
                total_score += score
                metric_count += 1

                if gap <= 0:
                    results["areas_of_strength"].append(metric)
                else:
                    results["areas_for_improvement"].append(metric)

        # Calculate overall score
        if metric_count > 0:
            results["overall_score"] = round(total_score / metric_count, 2)

        # Add peer percentile if peer data available
        if peer_data:
            results["peer_comparison"] = self._calculate_peer_percentiles(
                organization_metrics, peer_data
            )

        return results

    def _calculate_peer_percentiles(
        self,
        organization_metrics: Dict,
        peer_data: List[Dict],
    ) -> Dict:
        """Calculate percentile rankings against peers."""
        percentiles = {}

        for metric in organization_metrics:
            org_value = organization_metrics[metric]
            peer_values = [p.get(metric, 0) for p in peer_data if metric in p]

            if peer_values:
                # For emissions, lower is better
                better_count = sum(1 for v in peer_values if v >= org_value)
                percentile = (better_count / len(peer_values)) * 100
                percentiles[metric] = round(percentile, 1)

        return percentiles

    def scenario_analysis(
        self,
        baseline_emissions: float,
        scenarios: List[Dict],
        target_year: int,
        base_year: int,
    ) -> Dict:
        """
        Analyze different emission reduction scenarios.

        Args:
            baseline_emissions: Current emissions (tCO2e)
            scenarios: List of scenario definitions
            target_year: Target year for analysis
            base_year: Base year

        Returns:
            Scenario comparison results
        """
        years = target_year - base_year
        results = []

        for scenario in scenarios:
            name = scenario.get("name", "Unnamed")
            annual_reduction_rate = scenario.get("annual_reduction_rate", 0) / 100
            initiatives = scenario.get("initiatives", [])

            # Calculate emissions trajectory
            emissions = baseline_emissions
            trajectory = [{"year": base_year, "emissions": round(emissions, 2)}]

            for year in range(1, years + 1):
                # Apply annual reduction
                emissions *= (1 - annual_reduction_rate)

                # Apply one-time initiative reductions
                for initiative in initiatives:
                    if initiative.get("implementation_year") == base_year + year:
                        emissions -= initiative.get("reduction", 0)

                trajectory.append({
                    "year": base_year + year,
                    "emissions": round(max(0, emissions), 2)
                })

            final_emissions = trajectory[-1]["emissions"]
            total_reduction = baseline_emissions - final_emissions
            percent_reduction = (total_reduction / baseline_emissions * 100)

            results.append({
                "name": name,
                "trajectory": trajectory,
                "final_emissions": round(final_emissions, 2),
                "total_reduction": round(total_reduction, 2),
                "percent_reduction": round(percent_reduction, 2),
                "investment_required": sum(
                    i.get("cost", 0) for i in initiatives
                ),
            })

        return {
            "baseline_emissions": round(baseline_emissions, 2),
            "base_year": base_year,
            "target_year": target_year,
            "scenarios": results,
        }

    def calculate_sbti_trajectory(
        self,
        base_year: int,
        base_year_emissions: float,
        target_year: int,
        target_type: str = "1.5C",
        scope: str = "1_2",
    ) -> Dict:
        """
        Calculate Science Based Target trajectory.

        Args:
            base_year: Base year
            base_year_emissions: Base year emissions (tCO2e)
            target_year: Target year
            target_type: Target alignment (1.5C, well_below_2C, 2C)
            scope: Scope coverage (1_2, 1_2_3)

        Returns:
            SBTi trajectory data
        """
        # Annual reduction rates by target type
        reduction_rates = {
            "1.5C": 0.042,  # 4.2% annual reduction
            "well_below_2C": 0.025,  # 2.5% annual reduction
            "2C": 0.012,  # 1.2% annual reduction
        }

        annual_rate = reduction_rates.get(target_type, 0.042)
        years = target_year - base_year

        trajectory = []
        emissions = base_year_emissions

        for year in range(years + 1):
            trajectory.append({
                "year": base_year + year,
                "target_emissions": round(emissions, 2),
            })
            emissions *= (1 - annual_rate)

        target_emissions = trajectory[-1]["target_emissions"]
        total_reduction = base_year_emissions - target_emissions
        percent_reduction = (total_reduction / base_year_emissions * 100)

        return {
            "target_type": target_type,
            "scope": scope,
            "base_year": base_year,
            "base_year_emissions": round(base_year_emissions, 2),
            "target_year": target_year,
            "target_emissions": round(target_emissions, 2),
            "required_reduction_percent": round(percent_reduction, 2),
            "annual_reduction_rate": round(annual_rate * 100, 2),
            "trajectory": trajectory,
        }
