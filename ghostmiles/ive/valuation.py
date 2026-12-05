"""Explicit admission score with separate decision-time risk and realized payoffs."""
from dataclasses import dataclass
from math import exp

from .model import Economic


@dataclass(frozen=True)
class Quote:
    vehicle: int
    zone: str
    idle_count: int
    duration_s: int
    survival: float
    risk: float
    break_even: float
    value: float
    route_miles: float


def poisson_tail(mean: float, available: int) -> float:
    """Probability that arrivals exceed parked capacity if no vehicles replenish."""
    if mean > 100:
        return 1.0  # Conservative bound used outside the intended small-fleet regime.
    term = exp(-mean)
    probability = term
    for k in range(1, max(0, available)+1):
        term *= mean/k
        probability += term
    return min(1.0,max(0.0,1-probability))


def book_quote(*, vehicle: int, zone: str, idle: int, duration: int, mileage: float,
               return_miles: float, load_s: int, revenue: float, failure: float, survival: float,
               risk: float, per_mile: float, energy: float, positioning: float,
               econ: Economic, opportunity: bool) -> Quote:
    """Marginal proxy versus staying available at the present location."""
    succeed = 1-failure
    handling = load_s/3600*econ.parcel_handling_per_hour
    traction = mileage + failure*return_miles
    lost = (1-survival)*max(0,econ.fare-5*per_mile) if opportunity else 0
    cost = (traction*per_mile + handling + econ.switch_cost + failure*econ.failure_cost
            + lost + energy*econ.charging_shadow_per_kwh - succeed*positioning)
    return Quote(vehicle,zone,idle,duration,survival,risk,cost/succeed,succeed*revenue-cost,mileage)
