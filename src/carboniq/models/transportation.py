"""
Transportation and fleet management models.
"""

from datetime import date, datetime
from typing import Optional

from sqlalchemy import String, Text, Float, Integer, ForeignKey, Enum as SQLEnum, Boolean, Date
from sqlalchemy.orm import Mapped, mapped_column
import enum

from carboniq.models.base import BaseModel


class VehicleType(str, enum.Enum):
    """Types of vehicles."""
    PASSENGER_CAR = "passenger_car"
    LIGHT_TRUCK = "light_truck"
    HEAVY_TRUCK = "heavy_truck"
    VAN = "van"
    MOTORCYCLE = "motorcycle"
    BUS = "bus"
    TRAIN = "train"
    AIRCRAFT = "aircraft"
    VESSEL = "vessel"
    OTHER = "other"


class FuelType(str, enum.Enum):
    """Types of fuel."""
    GASOLINE = "gasoline"
    DIESEL = "diesel"
    BIODIESEL = "biodiesel"
    ETHANOL = "ethanol"
    CNG = "cng"
    LNG = "lng"
    LPG = "lpg"
    ELECTRIC = "electric"
    HYBRID = "hybrid"
    HYDROGEN = "hydrogen"
    JET_FUEL = "jet_fuel"
    MARINE_FUEL = "marine_fuel"
    OTHER = "other"


class Vehicle(BaseModel):
    """Fleet vehicle record."""

    __tablename__ = "vehicles"

    # Organization relationship
    organization_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Vehicle identification
    vehicle_id: Mapped[str] = mapped_column(String(100), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    vin: Mapped[Optional[str]] = mapped_column(String(50))
    license_plate: Mapped[Optional[str]] = mapped_column(String(20))

    # Vehicle details
    vehicle_type: Mapped[VehicleType] = mapped_column(SQLEnum(VehicleType), nullable=False)
    make: Mapped[Optional[str]] = mapped_column(String(100))
    model: Mapped[Optional[str]] = mapped_column(String(100))
    year: Mapped[Optional[int]] = mapped_column(Integer)

    # Fuel and emissions
    fuel_type: Mapped[FuelType] = mapped_column(SQLEnum(FuelType), nullable=False)
    fuel_efficiency: Mapped[Optional[float]] = mapped_column(Float)  # mpg or km/l
    fuel_efficiency_unit: Mapped[str] = mapped_column(String(20), default="mpg")
    co2_per_km: Mapped[Optional[float]] = mapped_column(Float)  # gCO2/km

    # Usage
    annual_mileage: Mapped[Optional[float]] = mapped_column(Float)
    mileage_unit: Mapped[str] = mapped_column(String(10), default="miles")

    # Assignment
    assigned_facility_id: Mapped[Optional[str]] = mapped_column(String(36))
    assigned_department_id: Mapped[Optional[str]] = mapped_column(String(36))

    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    acquisition_date: Mapped[Optional[date]] = mapped_column(Date)
    disposal_date: Mapped[Optional[date]] = mapped_column(Date)


class FleetData(BaseModel):
    """Fleet operational data."""

    __tablename__ = "fleet_data"

    # Organization relationship
    organization_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Vehicle relationship
    vehicle_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("vehicles.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Time period
    period_start: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    period_end: Mapped[date] = mapped_column(Date, nullable=False)

    # Distance traveled
    distance: Mapped[float] = mapped_column(Float, nullable=False)
    distance_unit: Mapped[str] = mapped_column(String(10), nullable=False)

    # Fuel consumption
    fuel_consumed: Mapped[float] = mapped_column(Float, nullable=False)
    fuel_unit: Mapped[str] = mapped_column(String(20), nullable=False)  # gallons, liters
    fuel_cost: Mapped[Optional[float]] = mapped_column(Float)

    # Operational metrics
    idle_time_hours: Mapped[Optional[float]] = mapped_column(Float)
    trips_count: Mapped[Optional[int]] = mapped_column(Integer)
    average_speed: Mapped[Optional[float]] = mapped_column(Float)

    # Data source
    data_source: Mapped[str] = mapped_column(String(100), default="manual")


class TravelClass(str, enum.Enum):
    """Travel class for flights."""
    ECONOMY = "economy"
    PREMIUM_ECONOMY = "premium_economy"
    BUSINESS = "business"
    FIRST = "first"


class TravelType(str, enum.Enum):
    """Types of business travel."""
    FLIGHT = "flight"
    TRAIN = "train"
    RENTAL_CAR = "rental_car"
    TAXI = "taxi"
    HOTEL = "hotel"
    OTHER = "other"


class BusinessTravel(BaseModel):
    """Business travel record."""

    __tablename__ = "business_travel"

    # Organization relationship
    organization_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Employee
    employee_id: Mapped[Optional[str]] = mapped_column(String(36))
    department_id: Mapped[Optional[str]] = mapped_column(String(36))

    # Travel details
    travel_type: Mapped[TravelType] = mapped_column(SQLEnum(TravelType), nullable=False)
    travel_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)

    # Trip information
    origin: Mapped[str] = mapped_column(String(255), nullable=False)
    destination: Mapped[str] = mapped_column(String(255), nullable=False)
    distance: Mapped[Optional[float]] = mapped_column(Float)
    distance_unit: Mapped[str] = mapped_column(String(10), default="km")
    is_round_trip: Mapped[bool] = mapped_column(Boolean, default=False)

    # Flight-specific
    travel_class: Mapped[Optional[TravelClass]] = mapped_column(SQLEnum(TravelClass))
    airline: Mapped[Optional[str]] = mapped_column(String(100))
    aircraft_type: Mapped[Optional[str]] = mapped_column(String(100))
    flight_number: Mapped[Optional[str]] = mapped_column(String(20))

    # Hotel
    hotel_nights: Mapped[Optional[int]] = mapped_column(Integer)
    hotel_country: Mapped[Optional[str]] = mapped_column(String(100))

    # Cost
    cost: Mapped[Optional[float]] = mapped_column(Float)
    currency: Mapped[str] = mapped_column(String(3), default="USD")

    # Emissions
    calculated_emissions: Mapped[Optional[float]] = mapped_column(Float)  # kgCO2e

    # Data source
    expense_report_id: Mapped[Optional[str]] = mapped_column(String(100))
    booking_reference: Mapped[Optional[str]] = mapped_column(String(100))


class CommuteMode(str, enum.Enum):
    """Commute transportation modes."""
    CAR_ALONE = "car_alone"
    CARPOOL = "carpool"
    PUBLIC_TRANSIT = "public_transit"
    BICYCLE = "bicycle"
    WALK = "walk"
    MOTORCYCLE = "motorcycle"
    WORK_FROM_HOME = "work_from_home"
    ELECTRIC_VEHICLE = "electric_vehicle"
    OTHER = "other"


class CommuteData(BaseModel):
    """Employee commute data."""

    __tablename__ = "commute_data"

    # Organization relationship
    organization_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Employee/Facility
    employee_id: Mapped[Optional[str]] = mapped_column(String(36))
    facility_id: Mapped[Optional[str]] = mapped_column(String(36))

    # Survey period
    survey_year: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    survey_quarter: Mapped[Optional[int]] = mapped_column(Integer)

    # Commute pattern
    commute_mode: Mapped[CommuteMode] = mapped_column(SQLEnum(CommuteMode), nullable=False)
    distance_one_way: Mapped[float] = mapped_column(Float, nullable=False)  # km
    days_per_week: Mapped[float] = mapped_column(Float, nullable=False)
    weeks_per_year: Mapped[float] = mapped_column(Float, default=48)

    # Vehicle details (if applicable)
    vehicle_type: Mapped[Optional[str]] = mapped_column(String(100))
    fuel_type: Mapped[Optional[FuelType]] = mapped_column(SQLEnum(FuelType))
    vehicle_year: Mapped[Optional[int]] = mapped_column(Integer)

    # Calculated
    annual_distance: Mapped[Optional[float]] = mapped_column(Float)  # km
    annual_emissions: Mapped[Optional[float]] = mapped_column(Float)  # kgCO2e
