"""Load strictly validated, versioned experiment configurations."""

import json
import math
from dataclasses import dataclass
from pathlib import Path

from .model import Network, Zone


@dataclass(frozen=True)
class Fleet:
    vehicles: int
    seats: int
    start_zone: str
    max_wait_seconds: int
    pickup_seconds: int
    dropoff_seconds: int


@dataclass(frozen=True)
class Energy:
    capacity_kwh: float
    initial_fraction: float
    kwh_per_mile: float
    reserve_kwh: float
    charge_below_kwh: float
    target_kwh: float
    charger_kw: float
    chargers: int
    depot: str


@dataclass(frozen=True)
class Costs:
    vehicle_hour: float
    nonenergy_mile: float
    electricity_kwh: float


@dataclass(frozen=True)
class DemandWindow:
    start: int
    end: int
    requests_per_hour: float
    od_weights: tuple[tuple[str, str, float], ...]


@dataclass(frozen=True)
class Scenario:
    name: str
    seed: int
    horizon_seconds: int
    network: Network
    fleet: Fleet
    energy: Energy | None
    costs: Costs
    windows: tuple[DemandWindow, ...]
    party_weights: tuple[float, ...]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def positive_int(x: int) -> bool:
    return type(x) is int and x > 0


def nonnegative(x: float) -> bool:
    return type(x) in (int, float) and math.isfinite(x) and x >= 0


def parse_scenario(raw: dict) -> Scenario:
    require(set(raw) == {"version", "name", "seed", "horizon_seconds", "zones",
                         "network", "fleet", "energy", "costs", "demand"}, "Unknown or missing scenario keys")
    require(raw["version"] == 1 and type(raw["seed"]) is int and positive_int(raw["horizon_seconds"]),
            "Expected scenario version 1, integer seed and positive integer horizon")
    require(isinstance(raw["name"], str) and bool(raw["name"].strip()), "Scenario name is required")
    zones = [Zone(**zone) for zone in raw["zones"]]
    by_id = {zone.id: zone for zone in zones}
    require(bool(zones) and len(zones) == len(by_id), "Zone IDs must be unique")
    for zone in zones:
        require(isinstance(zone.id, str) and bool(zone.id) and isinstance(zone.name, str) and bool(zone.name)
                and type(zone.parking_slots) is int and zone.parking_slots >= 0
                and type(zone.latitude) in (int, float) and abs(zone.latitude) <= 90
                and type(zone.longitude) in (int, float) and abs(zone.longitude) <= 180,
                f"Invalid zone: {zone}")
    net = Network(by_id, **{**raw["network"], "mph_by_hour": tuple(raw["network"]["mph_by_hour"])})
    require(nonnegative(net.circuity) and net.circuity >= 1
            and nonnegative(net.intrazonal_miles) and net.intrazonal_miles > 0
            and len(net.mph_by_hour) == 24 and all(nonnegative(v) and v > 0 for v in net.mph_by_hour),
            "Invalid distance or hourly speed assumptions")
    fleet = Fleet(**raw["fleet"])
    require(all(positive_int(x) for x in (fleet.vehicles, fleet.seats, fleet.max_wait_seconds,
                                         fleet.pickup_seconds, fleet.dropoff_seconds))
            and fleet.start_zone in by_id and sum(z.parking_slots for z in zones) >= fleet.vehicles,
            "Invalid fleet, service times or insufficient total parking")
    energy = Energy(**raw["energy"]) if raw["energy"] is not None else None
    if energy:
        require(energy.depot in by_id and positive_int(energy.chargers) and all(nonnegative(v) for v in (
                energy.capacity_kwh, energy.initial_fraction, energy.kwh_per_mile, energy.reserve_kwh,
                energy.charge_below_kwh, energy.target_kwh, energy.charger_kw
                )), "Invalid energy parameters or depot")
        require(0 < energy.initial_fraction <= 1 and energy.kwh_per_mile > 0 and energy.charger_kw > 0
                and energy.reserve_kwh < energy.charge_below_kwh < energy.target_kwh <= energy.capacity_kwh,
                "Invalid charge thresholds, rate or battery capacity")
        max_return = max(net.distance(z, energy.depot, same_zone_zero=True) for z in by_id) * energy.kwh_per_mile
        require(energy.target_kwh >= energy.reserve_kwh + 2 * max_return,
                "Charging target must allow a round trip between the depot and any parking zone")
        require(energy.initial_fraction * energy.capacity_kwh >= energy.reserve_kwh + max_return,
                "Starting SOC must permit a reserve-preserving depot return from every zone")
    costs = Costs(**raw["costs"])
    require(all(nonnegative(x) for x in vars(costs).values()), "Unit costs must be finite and nonnegative")
    demand = raw["demand"]
    require(set(demand) == {"windows", "party_weights"}, "Unknown demand keys")
    windows = tuple(DemandWindow(item["start"], item["end"], item["requests_per_hour"],
                                 tuple(tuple(row) for row in item["od_weights"])) for item in demand["windows"])
    previous_end = 0
    for window in windows:
        require(type(window.start) is int and type(window.end) is int
                and previous_end <= window.start < window.end <= raw["horizon_seconds"]
                and nonnegative(window.requests_per_hour), "Demand windows must be ordered and nonoverlapping")
        require(bool(window.od_weights) and all(a in by_id and b in by_id and nonnegative(w)
                                                for a, b, w in window.od_weights)
                and 0 < sum(w for _, _, w in window.od_weights) < math.inf, "Invalid OD weights")
        previous_end = window.end
    party = tuple(demand["party_weights"])
    require(all(nonnegative(w) for w in party) and 0 < sum(party) < math.inf, "Invalid party weights")
    return Scenario(raw["name"], raw["seed"], raw["horizon_seconds"], net, fleet, energy, costs, windows, party)


def load_scenario(path: Path) -> Scenario:
    return parse_scenario(json.loads(path.read_text(encoding="utf-8")))
