"""Domain objects, unit conventions and the spatial distance proxy."""

from dataclasses import dataclass, field
from enum import Enum
from math import asin, ceil, cos, radians, sin, sqrt


class State(str, Enum):
    PARKED = "parked"
    TO_PICKUP = "to_pickup"
    PICKUP = "pickup_service"
    OCCUPIED = "occupied"
    DROPOFF = "dropoff_service"
    TO_MERCHANT = "to_merchant"
    LOADING = "parcel_loading"
    TO_RECIPIENT = "to_recipient"
    UNLOADING = "parcel_unloading"
    TO_RETURN = "parcel_return"
    RETURNING = "return_handoff"
    PARCEL_DONE = "parcel_done"
    TO_PARK = "to_parking"
    TO_REPOSITION = "to_reposition"
    TO_CHARGE = "to_charger"
    CHARGE_QUEUE = "charger_queue"
    CHARGING = "charging"


class Outcome(str, Enum):
    PENDING = "pending"
    ASSIGNED = "assigned"
    ONBOARD = "onboard"
    COMPLETED = "completed"
    EXPIRED = "expired"


class Purpose(str, Enum):
    PICKUP = "pickup"
    PARCEL_PICKUP = "parcel_pickup"
    CARGO = "cargo"
    CARGO_RETURN = "cargo_return"
    PASSENGER = "passenger"
    PARKING = "parking"
    REPOSITION = "reposition"
    CHARGER = "charger"


@dataclass(frozen=True)
class Zone:
    id: str
    name: str
    latitude: float
    longitude: float
    parking_slots: int


@dataclass(frozen=True)
class Request:
    id: int
    arrival: int
    origin: str
    destination: str
    party: int
    deadline: int


@dataclass
class Job:
    request: Request
    outcome: Outcome = Outcome.PENDING
    assigned: int | None = None
    picked_up: int | None = None
    dropped_off: int | None = None
    vehicle: int | None = None


@dataclass
class Vehicle:
    id: int
    zone: str
    energy_kwh: float
    state: State = State.PARKED
    state_since: int = 0
    job: int | None = None
    passengers: int = 0


@dataclass(frozen=True)
class Leg:
    vehicle: int
    origin: str
    destination: str
    purpose: Purpose
    depart: int
    arrive: int
    miles: float
    energy_kwh: float


@dataclass
class Ledger:
    legs: list[Leg] = field(default_factory=list)
    trace: list[tuple[int, int, str, str]] = field(default_factory=list)
    charge_sessions: int = 0
    supplied_kwh: float = 0.0
    charge_queue_seconds: list[int] = field(default_factory=list)
    parked_seconds: int = 0


@dataclass(frozen=True)
class Network:
    """Centroid distances in miles with synthetic circuity and hourly speeds."""

    zones: dict[str, Zone]
    circuity: float
    intrazonal_miles: float
    mph_by_hour: tuple[float, ...]

    def distance(self, origin: str, destination: str, *, same_zone_zero: bool = False) -> float:
        if origin == destination:
            return 0.0 if same_zone_zero else self.intrazonal_miles
        a, b = self.zones[origin], self.zones[destination]
        lat_a, lat_b, delta_lon = map(radians, (a.latitude, b.latitude, b.longitude - a.longitude))
        h = sin((lat_b - lat_a) / 2)**2 + cos(lat_a) * cos(lat_b) * sin(delta_lon / 2)**2
        return self.circuity * 3958.76 * 2 * asin(sqrt(min(1.0, h)))

    def travel_seconds(self, miles: float, departure: int) -> int:
        """Integrate changing speeds at integer hour boundaries."""
        seconds = departure
        remaining = miles
        while remaining > 0:
            hour = seconds // 3600
            speed = self.mph_by_hour[hour % 24] / 3600
            until_next_hour = (hour + 1) * 3600 - seconds
            if remaining <= speed * until_next_hour:
                return max(1, seconds - departure + ceil(remaining / speed))
            remaining -= speed * until_next_hour
            seconds += until_next_hour
        # Zero-mile centroid legs get a one-second scheduling quantum.
        return max(1, seconds - departure)
