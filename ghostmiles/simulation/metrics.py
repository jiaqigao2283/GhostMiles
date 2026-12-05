"""Conserved mileage, service, capacity and cost outputs for one run."""

import math
from collections import Counter
from statistics import mean, quantiles

from .engine import Result, TRANSITIONS
from .model import Outcome, Purpose, State


def average(values: list[int | float]) -> float | None:
    return mean(values) if values else None


def percentile95(values: list[int]) -> float | None:
    if len(values) < 2:
        return float(values[0]) if values else None
    return quantiles(values, n=20, method="inclusive")[18]


def summarize(result: Result) -> dict:
    scenario, legs = result.scenario, result.ledger.legs
    finished = [j for j in result.jobs.values() if j.outcome is Outcome.COMPLETED]
    expired = [j for j in result.jobs.values() if j.outcome is Outcome.EXPIRED]
    occupied = sum(leg.miles for leg in legs if leg.purpose is Purpose.PASSENGER)
    pickup = sum(leg.miles for leg in legs if leg.purpose is Purpose.PICKUP)
    parking = sum(leg.miles for leg in legs if leg.purpose is Purpose.PARKING)
    charging = sum(leg.miles for leg in legs if leg.purpose is Purpose.CHARGER)
    reposition = sum(leg.miles for leg in legs if leg.purpose is Purpose.REPOSITION)
    parcel = sum(leg.miles for leg in legs if leg.purpose in {
        Purpose.PARCEL_PICKUP, Purpose.CARGO, Purpose.CARGO_RETURN,
    })
    empty = pickup + parking + charging + reposition + parcel
    total = empty + occupied
    draw = sum(leg.energy_kwh for leg in legs)
    residual = result.initial_kwh + result.ledger.supplied_kwh - draw - sum(
        v.energy_kwh for v in result.vehicles.values()
    )
    if not math.isclose(residual, 0.0, abs_tol=1e-7):
        raise RuntimeError(f"Energy ledger is out of balance by {residual} kWh")
    if not math.isclose(total, sum(leg.miles for leg in legs), abs_tol=1e-9):
        raise RuntimeError("Mileage ledger is out of balance")
    if len(result.jobs) != len(finished) + len(expired) or any(
            sum(leg.purpose == purpose for leg in legs) != len(finished)
            for purpose in (Purpose.PASSENGER, Purpose.PICKUP)):
        raise RuntimeError("Passenger mileage or request conservation failure")

    waiting = [j.picked_up - j.request.arrival for j in finished]
    if any(not j.request.arrival <= j.assigned <= j.picked_up <= j.request.deadline
           or j.dropped_off <= j.picked_up or j.request.party > scenario.fleet.seats for j in finished):
        raise RuntimeError("Completed job violated capacity or service order")
    for time, vid, previous, target in result.ledger.trace:
        if not 0 <= time <= result.end or vid not in result.vehicles or State(target) not in TRANSITIONS[State(previous)]:
            raise RuntimeError("State trace validation failed")

    request_count = len(result.jobs)
    hours = result.end / 3600
    unit = scenario.costs
    cost = {
        "vehicle_hours": hours * scenario.fleet.vehicles * unit.vehicle_hour,
        "nonenergy_distance": total * unit.nonenergy_mile,
        "traction_electricity": draw * unit.electricity_kwh,
    }
    offered_by_hour = Counter(j.request.arrival // 3600 for j in result.jobs.values())
    finished_by_hour = Counter(j.request.arrival // 3600 for j in finished)
    return {
        "data_class": "simulated", "scenario": scenario.name, "seed": scenario.seed,
        "vehicles": scenario.fleet.vehicles, "demand_window_seconds": scenario.horizon_seconds,
        "operational_end_seconds": result.end, "requests": request_count,
        "completed": len(finished), "expired": len(expired),
        "expired_mean_offered_miles": average([
            scenario.network.distance(j.request.origin, j.request.destination) for j in expired
        ]),
        "request_hour_counts": [
            {
                "hour": hour, "offered": offered_by_hour[hour], "completed": finished_by_hour[hour],
            }
            for hour in range((scenario.horizon_seconds + 3599) // 3600)
        ],
        "served_fraction": len(finished) / request_count if request_count else None,
        "wait_mean_seconds_served": average(waiting), "wait_p95_seconds_served": percentile95(waiting),
        "occupied_miles": occupied, "pickup_miles": pickup, "parking_miles": parking,
        "charger_miles": charging, "empty_miles": empty, "total_miles": total,
        "empty_share": empty / total if total else None,
        "empty_miles_per_completed": empty / len(finished) if finished else None,
        "occupied_miles_per_completed": occupied / len(finished) if finished else None,
        "pickup_miles_per_completed": pickup / len(finished) if finished else None,
        "parked_vehicle_seconds": result.ledger.parked_seconds,
        "traction_kwh": draw, "charged_kwh": result.ledger.supplied_kwh,
        "charge_sessions": result.ledger.charge_sessions,
        "charge_queue_max_seconds": max(result.ledger.charge_queue_seconds, default=0),
        "estimated_cost_usd": sum(cost.values()), "estimated_cost_breakdown_usd": cost,
    }
