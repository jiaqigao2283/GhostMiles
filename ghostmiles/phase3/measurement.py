"""Cohort-based service outcomes and explicitly bounded exposure accounting."""

from math import fsum
from statistics import mean, median, quantiles

from ghostmiles.simulation.engine import Result
from ghostmiles.simulation.model import Outcome, Purpose


def quantile(values: list[int], percentile: int) -> float | None:
    if not values:
        return None
    if len(values) == 1:
        return float(values[0])
    return quantiles(values, n=100, method="inclusive")[percentile - 1]


def measure(result: Result, start: int = 0) -> dict[str, int | float | None]:
    """Report all arrivals in [start, close) and legs departing at or after start.

    Both supports drain to their terminal outcomes. Legs crossing start are assigned
    to their departure window, not fractionally attributed or silently truncated.
    """
    if not 0 <= start < result.scenario.horizon_seconds:
        raise ValueError("Observation start must precede demand close")
    jobs = [job for job in result.jobs.values() if job.request.arrival >= start]
    completed = [job for job in jobs if job.outcome is Outcome.COMPLETED]
    expired = [job for job in jobs if job.outcome is Outcome.EXPIRED]
    if len(completed) + len(expired) != len(jobs):
        raise ValueError("The cohort contains nonterminal requests")
    served = [job.picked_up - job.request.arrival for job in completed]
    resolution = served + [job.request.deadline - job.request.arrival for job in expired]
    legs = [leg for leg in result.ledger.legs if leg.depart >= start]
    passenger = fsum(leg.miles for leg in legs if leg.purpose is Purpose.PASSENGER)
    empty = fsum(leg.miles for leg in legs if leg.purpose is not Purpose.PASSENGER)
    total = fsum(leg.miles for leg in legs)
    energy = fsum(leg.energy_kwh for leg in legs)
    vehicle_hours = (result.end - start) * result.scenario.fleet.vehicles / 3600
    occupied_hours = fsum(max(0, leg.arrive - max(leg.depart, start))
                          for leg in result.ledger.legs if leg.purpose is Purpose.PASSENGER) / 3600
    costs = result.scenario.costs
    expenditure = vehicle_hours * costs.vehicle_hour + total * costs.nonenergy_mile + energy * costs.electricity_kwh
    return {
        "requests": len(jobs), "completed_trips": len(completed), "unserved": len(expired),
        "people_requested": sum(job.request.party for job in jobs),
        "people_unserved": sum(job.request.party for job in expired),
        "morning_requested": sum(21600 <= j.request.arrival < 36000 for j in jobs),
        "morning_completed": sum(21600 <= j.request.arrival < 36000 for j in completed),
        "afternoon_requested": sum(54000 <= j.request.arrival < 68400 for j in jobs),
        "afternoon_completed": sum(54000 <= j.request.arrival < 68400 for j in completed),
        "served_rate": len(completed)/len(jobs) if jobs else None,
        "expiration_rate": len(expired)/len(jobs) if jobs else None,
        "wait_mean_served_s": mean(served) if served else None,
        "wait_median_served_s": median(served) if served else None,
        "wait_p90_served_s": quantile(served, 90), "wait_p95_served_s": quantile(served, 95),
        "resolution_mean_s": mean(resolution) if resolution else None,
        "passenger_miles": passenger, "total_miles": total, "empty_miles": empty,
        "empty_ratio": empty/total if total else None,
        "empty_per_completion": empty/len(completed) if completed else None,
        "pickup_miles": fsum(leg.miles for leg in legs if leg.purpose.value == "pickup"),
        "parking_miles": fsum(leg.miles for leg in legs if leg.purpose.value == "parking"),
        "charging_miles": fsum(leg.miles for leg in legs if leg.purpose.value == "charger"),
        "reposition_miles": fsum(leg.miles for leg in legs if leg.purpose.value == "reposition"),
        "passenger_travel_utilization": occupied_hours/vehicle_hours,
        "traction_kwh": energy, "estimated_cost": expenditure,
        "cost_per_completion": expenditure/len(completed) if completed else None,
        "fleet_hours": vehicle_hours, "drain_seconds": result.end - result.scenario.horizon_seconds,
    }
