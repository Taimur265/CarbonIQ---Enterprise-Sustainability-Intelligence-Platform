"""
Carbon Calculation Engine - Core emission calculation service.

Implements GHG Protocol, ISO 14064, and SBTi methodologies for
calculating Scope 1, 2, and 3 greenhouse gas emissions.
"""

from datetime import date
from typing import Optional
from decimal import Decimal

from carboniq.models.emissions import (
    EmissionScope,
    Scope3Category,
    CalculationMethod,
)
from carboniq.services.emission_factors import EmissionFactorService


class CalculationService:
    """
    Core emission calculation service implementing multiple methodologies.

    Supports:
    - GHG Protocol Corporate Standard
    - ISO 14064-1
    - Science Based Targets initiative (SBTi)
    """

    def __init__(self, emission_factor_service: Optional[EmissionFactorService] = None):
        self.ef_service = emission_factor_service or EmissionFactorService()

    # ==================== SCOPE 1 CALCULATIONS ====================

    def calculate_stationary_combustion(
        self,
        fuel_type: str,
        fuel_quantity: float,
        fuel_unit: str,
        country: str = "US",
        year: int = 2023,
    ) -> dict:
        """
        Calculate emissions from stationary combustion sources.

        Includes boilers, furnaces, generators, and other stationary equipment.

        Args:
            fuel_type: Type of fuel (natural_gas, diesel, propane, etc.)
            fuel_quantity: Amount of fuel consumed
            fuel_unit: Unit of measurement (therms, gallons, liters, etc.)
            country: Country for emission factors
            year: Year for emission factors

        Returns:
            Dictionary with CO2, CH4, N2O, and total CO2e emissions in kg
        """
        # Get emission factors for the fuel type
        factors = self.ef_service.get_stationary_combustion_factors(
            fuel_type, fuel_unit, country, year
        )

        # Calculate emissions for each GHG
        co2_emissions = fuel_quantity * factors["co2"]
        ch4_emissions = fuel_quantity * factors["ch4"]
        n2o_emissions = fuel_quantity * factors["n2o"]

        # Convert to CO2e using GWP values
        co2e_total = (
            co2_emissions +
            (ch4_emissions * factors.get("gwp_ch4", 28)) +
            (n2o_emissions * factors.get("gwp_n2o", 265))
        )

        return {
            "co2_kg": round(co2_emissions, 4),
            "ch4_kg": round(ch4_emissions, 6),
            "n2o_kg": round(n2o_emissions, 6),
            "co2e_kg": round(co2e_total, 4),
            "co2e_tonnes": round(co2e_total / 1000, 6),
            "scope": EmissionScope.SCOPE_1.value,
            "method": CalculationMethod.EMISSION_FACTOR.value,
        }

    def calculate_mobile_combustion(
        self,
        fuel_type: str,
        fuel_quantity: float,
        fuel_unit: str,
        vehicle_type: str = "passenger_car",
        country: str = "US",
        year: int = 2023,
    ) -> dict:
        """
        Calculate emissions from mobile combustion sources.

        Includes fleet vehicles, aircraft, and marine vessels.

        Args:
            fuel_type: Type of fuel (gasoline, diesel, jet_fuel, etc.)
            fuel_quantity: Amount of fuel consumed
            fuel_unit: Unit of measurement (gallons, liters)
            vehicle_type: Type of vehicle
            country: Country for emission factors
            year: Year for emission factors

        Returns:
            Dictionary with emissions in kg CO2e
        """
        factors = self.ef_service.get_mobile_combustion_factors(
            fuel_type, fuel_unit, vehicle_type, country, year
        )

        co2_emissions = fuel_quantity * factors["co2"]
        ch4_emissions = fuel_quantity * factors["ch4"]
        n2o_emissions = fuel_quantity * factors["n2o"]

        co2e_total = (
            co2_emissions +
            (ch4_emissions * factors.get("gwp_ch4", 28)) +
            (n2o_emissions * factors.get("gwp_n2o", 265))
        )

        return {
            "co2_kg": round(co2_emissions, 4),
            "ch4_kg": round(ch4_emissions, 6),
            "n2o_kg": round(n2o_emissions, 6),
            "co2e_kg": round(co2e_total, 4),
            "co2e_tonnes": round(co2e_total / 1000, 6),
            "scope": EmissionScope.SCOPE_1.value,
            "method": CalculationMethod.EMISSION_FACTOR.value,
        }

    def calculate_fugitive_emissions(
        self,
        gas_type: str,
        quantity: float,
        unit: str,
        country: str = "US",
        year: int = 2023,
    ) -> dict:
        """
        Calculate fugitive emissions from refrigerants, SF6, etc.

        Args:
            gas_type: Type of gas (r134a, r410a, sf6, etc.)
            quantity: Amount of gas leaked/released
            unit: Unit of measurement (kg, lbs)
            country: Country for emission factors
            year: Year for emission factors

        Returns:
            Dictionary with emissions in kg CO2e
        """
        factors = self.ef_service.get_fugitive_emission_factors(
            gas_type, unit, country, year
        )

        # Fugitive emissions are direct GWP * quantity
        co2e_total = quantity * factors["gwp"]

        return {
            "co2e_kg": round(co2e_total, 4),
            "co2e_tonnes": round(co2e_total / 1000, 6),
            "scope": EmissionScope.SCOPE_1.value,
            "method": CalculationMethod.EMISSION_FACTOR.value,
            "gas_type": gas_type,
            "gwp_used": factors["gwp"],
        }

    def calculate_process_emissions(
        self,
        process_type: str,
        production_quantity: float,
        unit: str,
        industry: str,
        country: str = "US",
        year: int = 2023,
    ) -> dict:
        """
        Calculate process emissions from manufacturing.

        Args:
            process_type: Type of industrial process
            production_quantity: Production volume
            unit: Unit of production
            industry: Industry sector
            country: Country for factors
            year: Year for factors

        Returns:
            Dictionary with emissions in kg CO2e
        """
        factors = self.ef_service.get_process_emission_factors(
            process_type, unit, industry, country, year
        )

        co2e_total = production_quantity * factors["total_factor"]

        return {
            "co2e_kg": round(co2e_total, 4),
            "co2e_tonnes": round(co2e_total / 1000, 6),
            "scope": EmissionScope.SCOPE_1.value,
            "method": CalculationMethod.EMISSION_FACTOR.value,
        }

    # ==================== SCOPE 2 CALCULATIONS ====================

    def calculate_purchased_electricity_location(
        self,
        electricity_kwh: float,
        grid_region: str,
        country: str = "US",
        year: int = 2023,
    ) -> dict:
        """
        Calculate Scope 2 emissions using location-based method.

        Uses average grid emission factors for the location.

        Args:
            electricity_kwh: Electricity consumption in kWh
            grid_region: Grid region (e.g., "CAMX", "RFCE" for US)
            country: Country
            year: Year for emission factors

        Returns:
            Dictionary with emissions in kg CO2e
        """
        factors = self.ef_service.get_grid_emission_factors(
            grid_region, country, year
        )

        co2_emissions = electricity_kwh * factors["co2"]
        ch4_emissions = electricity_kwh * factors.get("ch4", 0)
        n2o_emissions = electricity_kwh * factors.get("n2o", 0)

        co2e_total = (
            co2_emissions +
            (ch4_emissions * 28) +
            (n2o_emissions * 265)
        )

        return {
            "co2_kg": round(co2_emissions, 4),
            "ch4_kg": round(ch4_emissions, 6),
            "n2o_kg": round(n2o_emissions, 6),
            "co2e_kg": round(co2e_total, 4),
            "co2e_tonnes": round(co2e_total / 1000, 6),
            "scope": EmissionScope.SCOPE_2_LOCATION.value,
            "method": CalculationMethod.EMISSION_FACTOR.value,
            "grid_region": grid_region,
            "emission_factor_used": factors["total_factor"],
        }

    def calculate_purchased_electricity_market(
        self,
        electricity_kwh: float,
        supplier_factor: Optional[float] = None,
        rec_percentage: float = 0,
        rec_factor: float = 0,
        residual_mix_factor: Optional[float] = None,
        grid_region: str = "US",
        country: str = "US",
        year: int = 2023,
    ) -> dict:
        """
        Calculate Scope 2 emissions using market-based method.

        Uses supplier-specific factors, RECs, or residual mix.

        Args:
            electricity_kwh: Electricity consumption in kWh
            supplier_factor: Supplier-specific emission factor (kgCO2e/kWh)
            rec_percentage: Percentage covered by RECs (0-100)
            rec_factor: Emission factor for REC-covered portion
            residual_mix_factor: Residual mix factor for uncovered portion
            grid_region: Grid region for default factors
            country: Country
            year: Year

        Returns:
            Dictionary with emissions in kg CO2e
        """
        # Determine emission factor to use
        if supplier_factor is not None:
            # Use supplier-specific factor
            factor = supplier_factor
        elif residual_mix_factor is not None:
            # Use residual mix
            factor = residual_mix_factor
        else:
            # Fall back to grid average
            factors = self.ef_service.get_grid_emission_factors(
                grid_region, country, year
            )
            factor = factors["total_factor"]

        # Calculate emissions accounting for RECs
        rec_kwh = electricity_kwh * (rec_percentage / 100)
        non_rec_kwh = electricity_kwh - rec_kwh

        rec_emissions = rec_kwh * rec_factor
        non_rec_emissions = non_rec_kwh * factor

        co2e_total = rec_emissions + non_rec_emissions

        return {
            "co2e_kg": round(co2e_total, 4),
            "co2e_tonnes": round(co2e_total / 1000, 6),
            "scope": EmissionScope.SCOPE_2_MARKET.value,
            "method": CalculationMethod.EMISSION_FACTOR.value,
            "rec_percentage": rec_percentage,
            "emission_factor_used": factor,
        }

    def calculate_purchased_heat_steam(
        self,
        energy_quantity: float,
        energy_unit: str,
        energy_type: str,
        efficiency: float = 0.8,
        country: str = "US",
        year: int = 2023,
    ) -> dict:
        """
        Calculate emissions from purchased heat, steam, or cooling.

        Args:
            energy_quantity: Amount of energy
            energy_unit: Unit (MWh, GJ, therms)
            energy_type: Type (heat, steam, cooling)
            efficiency: Distribution efficiency
            country: Country
            year: Year

        Returns:
            Dictionary with emissions in kg CO2e
        """
        factors = self.ef_service.get_district_energy_factors(
            energy_type, energy_unit, country, year
        )

        # Account for distribution losses
        adjusted_quantity = energy_quantity / efficiency
        co2e_total = adjusted_quantity * factors["total_factor"]

        return {
            "co2e_kg": round(co2e_total, 4),
            "co2e_tonnes": round(co2e_total / 1000, 6),
            "scope": EmissionScope.SCOPE_2_LOCATION.value,
            "method": CalculationMethod.EMISSION_FACTOR.value,
        }

    # ==================== SCOPE 3 CALCULATIONS ====================

    def calculate_purchased_goods_services(
        self,
        spend_amount: float,
        currency: str,
        category: str,
        calculation_method: str = "spend_based",
        weight_kg: Optional[float] = None,
        supplier_factor: Optional[float] = None,
        year: int = 2023,
    ) -> dict:
        """
        Calculate Scope 3 Category 1 - Purchased Goods and Services.

        Supports spend-based, average-data, and supplier-specific methods.

        Args:
            spend_amount: Purchase amount
            currency: Currency code
            category: Purchase category (UNSPSC or custom)
            calculation_method: Method to use
            weight_kg: Weight for average-data method
            supplier_factor: Supplier-specific factor
            year: Year

        Returns:
            Dictionary with emissions in kg CO2e
        """
        if calculation_method == "supplier_specific" and supplier_factor:
            co2e_total = spend_amount * supplier_factor
        elif calculation_method == "average_data" and weight_kg:
            factors = self.ef_service.get_product_emission_factors(
                category, "kg", year
            )
            co2e_total = weight_kg * factors["total_factor"]
        else:
            # Spend-based method (default)
            factors = self.ef_service.get_eeio_factors(
                category, currency, year
            )
            co2e_total = spend_amount * factors["total_factor"]

        return {
            "co2e_kg": round(co2e_total, 4),
            "co2e_tonnes": round(co2e_total / 1000, 6),
            "scope": EmissionScope.SCOPE_3.value,
            "scope_3_category": Scope3Category.PURCHASED_GOODS_SERVICES.value,
            "method": calculation_method,
        }

    def calculate_business_travel_flight(
        self,
        distance_km: float,
        travel_class: str = "economy",
        is_round_trip: bool = False,
        include_rfi: bool = True,
        year: int = 2023,
    ) -> dict:
        """
        Calculate emissions from air travel.

        Args:
            distance_km: Flight distance in km
            travel_class: economy, premium_economy, business, first
            is_round_trip: Whether to double the distance
            include_rfi: Include radiative forcing index (1.9x)
            year: Year

        Returns:
            Dictionary with emissions in kg CO2e
        """
        factors = self.ef_service.get_flight_emission_factors(
            travel_class, year
        )

        total_distance = distance_km * (2 if is_round_trip else 1)
        base_emissions = total_distance * factors["total_factor"]

        # Apply radiative forcing index for high-altitude effects
        rfi_multiplier = 1.9 if include_rfi else 1.0
        co2e_total = base_emissions * rfi_multiplier

        return {
            "co2e_kg": round(co2e_total, 4),
            "co2e_tonnes": round(co2e_total / 1000, 6),
            "scope": EmissionScope.SCOPE_3.value,
            "scope_3_category": Scope3Category.BUSINESS_TRAVEL.value,
            "method": CalculationMethod.EMISSION_FACTOR.value,
            "rfi_applied": include_rfi,
            "distance_km": total_distance,
        }

    def calculate_employee_commuting(
        self,
        distance_km: float,
        commute_mode: str,
        days_per_week: float,
        weeks_per_year: float = 48,
        vehicle_type: Optional[str] = None,
        fuel_type: Optional[str] = None,
        year: int = 2023,
    ) -> dict:
        """
        Calculate emissions from employee commuting.

        Args:
            distance_km: One-way commute distance
            commute_mode: Mode of transport
            days_per_week: Days commuting per week
            weeks_per_year: Weeks commuting per year
            vehicle_type: Vehicle type for car commutes
            fuel_type: Fuel type for car commutes
            year: Year

        Returns:
            Dictionary with emissions in kg CO2e
        """
        factors = self.ef_service.get_commute_emission_factors(
            commute_mode, vehicle_type, fuel_type, year
        )

        # Calculate annual distance (round trip)
        annual_distance = distance_km * 2 * days_per_week * weeks_per_year
        co2e_total = annual_distance * factors["total_factor"]

        return {
            "co2e_kg": round(co2e_total, 4),
            "co2e_tonnes": round(co2e_total / 1000, 6),
            "scope": EmissionScope.SCOPE_3.value,
            "scope_3_category": Scope3Category.EMPLOYEE_COMMUTING.value,
            "method": CalculationMethod.EMISSION_FACTOR.value,
            "annual_distance_km": annual_distance,
        }

    def calculate_waste_disposal(
        self,
        waste_kg: float,
        waste_type: str,
        disposal_method: str,
        country: str = "US",
        year: int = 2023,
    ) -> dict:
        """
        Calculate emissions from waste disposal.

        Args:
            waste_kg: Weight of waste
            waste_type: Type of waste material
            disposal_method: Disposal method (landfill, incineration, recycling)
            country: Country
            year: Year

        Returns:
            Dictionary with emissions in kg CO2e
        """
        factors = self.ef_service.get_waste_emission_factors(
            waste_type, disposal_method, country, year
        )

        co2e_total = waste_kg * factors["total_factor"]

        return {
            "co2e_kg": round(co2e_total, 4),
            "co2e_tonnes": round(co2e_total / 1000, 6),
            "scope": EmissionScope.SCOPE_3.value,
            "scope_3_category": Scope3Category.WASTE_OPERATIONS.value,
            "method": CalculationMethod.EMISSION_FACTOR.value,
        }

    def calculate_upstream_transportation(
        self,
        weight_tonnes: float,
        distance_km: float,
        transport_mode: str,
        year: int = 2023,
    ) -> dict:
        """
        Calculate upstream transportation emissions.

        Args:
            weight_tonnes: Weight of goods transported
            distance_km: Distance transported
            transport_mode: Mode of transport (road, rail, sea, air)
            year: Year

        Returns:
            Dictionary with emissions in kg CO2e
        """
        factors = self.ef_service.get_freight_emission_factors(
            transport_mode, year
        )

        # Calculate tonne-km
        tonne_km = weight_tonnes * distance_km
        co2e_total = tonne_km * factors["total_factor"]

        return {
            "co2e_kg": round(co2e_total, 4),
            "co2e_tonnes": round(co2e_total / 1000, 6),
            "scope": EmissionScope.SCOPE_3.value,
            "scope_3_category": Scope3Category.UPSTREAM_TRANSPORTATION.value,
            "method": CalculationMethod.EMISSION_FACTOR.value,
            "tonne_km": tonne_km,
        }

    # ==================== AGGREGATION & REPORTING ====================

    def calculate_total_emissions(
        self,
        scope_1: float,
        scope_2_location: float,
        scope_2_market: float,
        scope_3: float,
        use_market_based: bool = True,
    ) -> dict:
        """
        Calculate total organizational emissions.

        Args:
            scope_1: Total Scope 1 emissions (tCO2e)
            scope_2_location: Scope 2 location-based (tCO2e)
            scope_2_market: Scope 2 market-based (tCO2e)
            scope_3: Total Scope 3 emissions (tCO2e)
            use_market_based: Use market-based for total

        Returns:
            Summary dictionary
        """
        scope_2 = scope_2_market if use_market_based else scope_2_location
        total = scope_1 + scope_2 + scope_3

        return {
            "scope_1": round(scope_1, 2),
            "scope_2_location": round(scope_2_location, 2),
            "scope_2_market": round(scope_2_market, 2),
            "scope_2_used": round(scope_2, 2),
            "scope_3": round(scope_3, 2),
            "total_emissions": round(total, 2),
            "market_based_used": use_market_based,
            "unit": "tCO2e",
        }

    def calculate_intensity_metrics(
        self,
        total_emissions: float,
        revenue: Optional[float] = None,
        employees: Optional[int] = None,
        floor_area: Optional[float] = None,
        production_units: Optional[float] = None,
    ) -> dict:
        """
        Calculate emission intensity metrics.

        Args:
            total_emissions: Total emissions (tCO2e)
            revenue: Annual revenue
            employees: Number of employees
            floor_area: Total floor area (sqm)
            production_units: Production volume

        Returns:
            Dictionary of intensity metrics
        """
        intensities = {}

        if revenue and revenue > 0:
            intensities["per_million_revenue"] = round(
                total_emissions / (revenue / 1_000_000), 2
            )

        if employees and employees > 0:
            intensities["per_employee"] = round(
                total_emissions / employees, 4
            )

        if floor_area and floor_area > 0:
            intensities["per_sqm"] = round(
                total_emissions / floor_area, 4
            )

        if production_units and production_units > 0:
            intensities["per_unit"] = round(
                total_emissions / production_units, 6
            )

        return intensities
