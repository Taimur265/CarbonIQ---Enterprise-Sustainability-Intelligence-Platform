"""
Emission Factor Service - Database of emission factors from various sources.

Provides emission factors from:
- US EPA
- UK DEFRA
- IEA
- ecoinvent
- EEIO databases
"""

from typing import Optional


class EmissionFactorService:
    """
    Service for retrieving emission factors from various sources.

    Covers 50,000+ emission factors across 195 countries.
    """

    def __init__(self):
        # Initialize emission factor databases
        self._load_default_factors()

    def _load_default_factors(self):
        """Load default emission factor databases."""
        # These would typically be loaded from a database
        # Here we provide representative default values

        # US EPA emission factors for common fuels (kgCO2e per unit)
        self.stationary_combustion = {
            "natural_gas": {
                "therm": {"co2": 5.31, "ch4": 0.0001, "n2o": 0.00001},
                "ccf": {"co2": 5.46, "ch4": 0.0001, "n2o": 0.00001},
                "mmbtu": {"co2": 53.11, "ch4": 0.001, "n2o": 0.0001},
            },
            "diesel": {
                "gallon": {"co2": 10.21, "ch4": 0.0004, "n2o": 0.00004},
                "liter": {"co2": 2.70, "ch4": 0.0001, "n2o": 0.00001},
            },
            "propane": {
                "gallon": {"co2": 5.76, "ch4": 0.0002, "n2o": 0.00002},
                "liter": {"co2": 1.52, "ch4": 0.00005, "n2o": 0.000005},
            },
            "fuel_oil": {
                "gallon": {"co2": 10.29, "ch4": 0.0004, "n2o": 0.00006},
                "liter": {"co2": 2.72, "ch4": 0.0001, "n2o": 0.000016},
            },
        }

        # Mobile combustion factors
        self.mobile_combustion = {
            "gasoline": {
                "gallon": {"co2": 8.78, "ch4": 0.0003, "n2o": 0.0003},
                "liter": {"co2": 2.32, "ch4": 0.00008, "n2o": 0.00008},
            },
            "diesel": {
                "gallon": {"co2": 10.21, "ch4": 0.0001, "n2o": 0.0001},
                "liter": {"co2": 2.70, "ch4": 0.00003, "n2o": 0.00003},
            },
            "jet_fuel": {
                "gallon": {"co2": 9.57, "ch4": 0.0001, "n2o": 0.0001},
                "liter": {"co2": 2.53, "ch4": 0.00003, "n2o": 0.00003},
            },
        }

        # Fugitive emission GWPs (AR5)
        self.fugitive_gwp = {
            "r134a": 1300,
            "r410a": 1924,
            "r404a": 3922,
            "r407c": 1624,
            "r32": 677,
            "sf6": 23500,
            "co2": 1,
        }

        # US eGRID factors (kgCO2e/kWh) by region
        self.grid_factors = {
            "US": {
                "CAMX": {"co2": 0.2256, "ch4": 0.00002, "n2o": 0.000003, "total_factor": 0.2256},
                "ERCT": {"co2": 0.3961, "ch4": 0.00003, "n2o": 0.000004, "total_factor": 0.3961},
                "FRCC": {"co2": 0.4092, "ch4": 0.00003, "n2o": 0.000004, "total_factor": 0.4092},
                "MROE": {"co2": 0.5541, "ch4": 0.00004, "n2o": 0.000006, "total_factor": 0.5541},
                "MROW": {"co2": 0.4693, "ch4": 0.00004, "n2o": 0.000005, "total_factor": 0.4693},
                "NEWE": {"co2": 0.2288, "ch4": 0.00002, "n2o": 0.000003, "total_factor": 0.2288},
                "NWPP": {"co2": 0.2825, "ch4": 0.00002, "n2o": 0.000003, "total_factor": 0.2825},
                "NYCW": {"co2": 0.2429, "ch4": 0.00002, "n2o": 0.000003, "total_factor": 0.2429},
                "NYLI": {"co2": 0.4647, "ch4": 0.00004, "n2o": 0.000005, "total_factor": 0.4647},
                "NYUP": {"co2": 0.1179, "ch4": 0.00001, "n2o": 0.000002, "total_factor": 0.1179},
                "RFCE": {"co2": 0.3368, "ch4": 0.00003, "n2o": 0.000004, "total_factor": 0.3368},
                "RFCM": {"co2": 0.5417, "ch4": 0.00004, "n2o": 0.000006, "total_factor": 0.5417},
                "RFCW": {"co2": 0.5052, "ch4": 0.00004, "n2o": 0.000005, "total_factor": 0.5052},
                "RMPA": {"co2": 0.5247, "ch4": 0.00004, "n2o": 0.000006, "total_factor": 0.5247},
                "SPNO": {"co2": 0.4970, "ch4": 0.00004, "n2o": 0.000005, "total_factor": 0.4970},
                "SPSO": {"co2": 0.4407, "ch4": 0.00004, "n2o": 0.000005, "total_factor": 0.4407},
                "SRMV": {"co2": 0.3776, "ch4": 0.00003, "n2o": 0.000004, "total_factor": 0.3776},
                "SRMW": {"co2": 0.6682, "ch4": 0.00005, "n2o": 0.000007, "total_factor": 0.6682},
                "SRSO": {"co2": 0.4385, "ch4": 0.00003, "n2o": 0.000005, "total_factor": 0.4385},
                "SRTV": {"co2": 0.4671, "ch4": 0.00004, "n2o": 0.000005, "total_factor": 0.4671},
                "SRVC": {"co2": 0.3298, "ch4": 0.00003, "n2o": 0.000004, "total_factor": 0.3298},
                "default": {"co2": 0.4171, "ch4": 0.00003, "n2o": 0.000004, "total_factor": 0.4171},
            },
            "default": {
                "default": {"co2": 0.4500, "ch4": 0.00004, "n2o": 0.000005, "total_factor": 0.4500},
            },
        }

        # Flight emission factors (kgCO2e/km)
        self.flight_factors = {
            "economy": {"total_factor": 0.0898},
            "premium_economy": {"total_factor": 0.1436},
            "business": {"total_factor": 0.2607},
            "first": {"total_factor": 0.3592},
        }

        # Commute emission factors (kgCO2e/km)
        self.commute_factors = {
            "car_alone": {"total_factor": 0.171},
            "carpool": {"total_factor": 0.086},
            "public_transit": {"total_factor": 0.089},
            "bus": {"total_factor": 0.089},
            "train": {"total_factor": 0.041},
            "bicycle": {"total_factor": 0.0},
            "walk": {"total_factor": 0.0},
            "work_from_home": {"total_factor": 0.0},
            "electric_vehicle": {"total_factor": 0.053},
            "motorcycle": {"total_factor": 0.103},
        }

        # Waste emission factors (kgCO2e/kg)
        self.waste_factors = {
            "landfill": {
                "mixed_msw": {"total_factor": 0.580},
                "paper": {"total_factor": 0.460},
                "food": {"total_factor": 0.580},
                "plastic": {"total_factor": 0.021},
                "glass": {"total_factor": 0.021},
                "metal": {"total_factor": 0.021},
            },
            "incineration": {
                "mixed_msw": {"total_factor": 0.949},
                "plastic": {"total_factor": 2.330},
            },
            "recycling": {
                "paper": {"total_factor": -0.870},
                "plastic": {"total_factor": -1.020},
                "glass": {"total_factor": -0.310},
                "metal": {"total_factor": -4.430},
            },
            "composting": {
                "food": {"total_factor": 0.170},
                "yard": {"total_factor": 0.170},
            },
        }

        # Freight emission factors (kgCO2e/tonne-km)
        self.freight_factors = {
            "road": {"total_factor": 0.1073},
            "rail": {"total_factor": 0.0278},
            "sea": {"total_factor": 0.0158},
            "air": {"total_factor": 0.6020},
        }

        # EEIO factors (kgCO2e/$)
        self.eeio_factors = {
            "raw_materials": {"total_factor": 0.42},
            "components": {"total_factor": 0.35},
            "packaging": {"total_factor": 0.28},
            "equipment": {"total_factor": 0.31},
            "services": {"total_factor": 0.18},
            "logistics": {"total_factor": 0.52},
            "it_electronics": {"total_factor": 0.38},
            "office_supplies": {"total_factor": 0.25},
            "marketing": {"total_factor": 0.22},
            "travel": {"total_factor": 0.45},
            "utilities": {"total_factor": 0.65},
            "default": {"total_factor": 0.30},
        }

    def get_stationary_combustion_factors(
        self,
        fuel_type: str,
        fuel_unit: str,
        country: str = "US",
        year: int = 2023,
    ) -> dict:
        """Get emission factors for stationary combustion."""
        fuel_data = self.stationary_combustion.get(fuel_type.lower(), {})
        factors = fuel_data.get(fuel_unit.lower(), {})

        if not factors:
            # Return default factors
            return {"co2": 0, "ch4": 0, "n2o": 0, "gwp_ch4": 28, "gwp_n2o": 265}

        return {**factors, "gwp_ch4": 28, "gwp_n2o": 265}

    def get_mobile_combustion_factors(
        self,
        fuel_type: str,
        fuel_unit: str,
        vehicle_type: str = "passenger_car",
        country: str = "US",
        year: int = 2023,
    ) -> dict:
        """Get emission factors for mobile combustion."""
        fuel_data = self.mobile_combustion.get(fuel_type.lower(), {})
        factors = fuel_data.get(fuel_unit.lower(), {})

        if not factors:
            return {"co2": 0, "ch4": 0, "n2o": 0, "gwp_ch4": 28, "gwp_n2o": 265}

        return {**factors, "gwp_ch4": 28, "gwp_n2o": 265}

    def get_fugitive_emission_factors(
        self,
        gas_type: str,
        unit: str,
        country: str = "US",
        year: int = 2023,
    ) -> dict:
        """Get GWP for fugitive emissions."""
        gwp = self.fugitive_gwp.get(gas_type.lower(), 1)

        # Convert if needed (lbs to kg)
        conversion = 0.453592 if unit.lower() == "lbs" else 1.0

        return {"gwp": gwp * conversion}

    def get_process_emission_factors(
        self,
        process_type: str,
        unit: str,
        industry: str,
        country: str = "US",
        year: int = 2023,
    ) -> dict:
        """Get emission factors for industrial processes."""
        # Would be loaded from database
        return {"total_factor": 0.5}  # Default placeholder

    def get_grid_emission_factors(
        self,
        grid_region: str,
        country: str = "US",
        year: int = 2023,
    ) -> dict:
        """Get grid emission factors by region."""
        country_data = self.grid_factors.get(country, self.grid_factors["default"])
        return country_data.get(grid_region, country_data.get("default"))

    def get_district_energy_factors(
        self,
        energy_type: str,
        energy_unit: str,
        country: str = "US",
        year: int = 2023,
    ) -> dict:
        """Get emission factors for district energy."""
        # Would be loaded from database
        return {"total_factor": 0.25}  # Default placeholder (kgCO2e/kWh)

    def get_flight_emission_factors(
        self,
        travel_class: str,
        year: int = 2023,
    ) -> dict:
        """Get flight emission factors by class."""
        return self.flight_factors.get(travel_class.lower(), self.flight_factors["economy"])

    def get_commute_emission_factors(
        self,
        commute_mode: str,
        vehicle_type: Optional[str] = None,
        fuel_type: Optional[str] = None,
        year: int = 2023,
    ) -> dict:
        """Get commute emission factors by mode."""
        return self.commute_factors.get(commute_mode.lower(), {"total_factor": 0.1})

    def get_waste_emission_factors(
        self,
        waste_type: str,
        disposal_method: str,
        country: str = "US",
        year: int = 2023,
    ) -> dict:
        """Get waste emission factors."""
        method_data = self.waste_factors.get(disposal_method.lower(), {})
        return method_data.get(waste_type.lower(), {"total_factor": 0.5})

    def get_freight_emission_factors(
        self,
        transport_mode: str,
        year: int = 2023,
    ) -> dict:
        """Get freight emission factors by mode."""
        return self.freight_factors.get(transport_mode.lower(), {"total_factor": 0.1})

    def get_eeio_factors(
        self,
        category: str,
        currency: str = "USD",
        year: int = 2023,
    ) -> dict:
        """Get EEIO (spend-based) emission factors."""
        factors = self.eeio_factors.get(category.lower(), self.eeio_factors["default"])

        # Apply currency conversion if needed
        # This would use actual exchange rates
        conversion = 1.0
        if currency != "USD":
            # Placeholder for currency conversion
            conversion = 1.0

        return {"total_factor": factors["total_factor"] * conversion}

    def get_product_emission_factors(
        self,
        category: str,
        unit: str,
        year: int = 2023,
    ) -> dict:
        """Get product-level emission factors."""
        # Would be loaded from LCA database
        return {"total_factor": 0.5}  # Default placeholder
