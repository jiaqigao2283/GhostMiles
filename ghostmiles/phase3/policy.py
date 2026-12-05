"""Idle repositioning interfaces and transparent comparison policies."""
from collections import Counter
from dataclasses import dataclass
from math import ceil
from random import Random
from typing import Protocol

from .demand import Arrival, Forecast


@dataclass(frozen=True)
class Move:
    vehicle: int
    origin: str
    destination: str
    miles: float
    seconds: int


@dataclass(frozen=True)
class Snapshot:
    now: int
    horizon: int
    weekend: bool
    arrivals: tuple[Arrival, ...]
    parked_or_inbound: tuple[tuple[str, int], ...]
    free_slots: tuple[tuple[str, int], ...]
    moves: tuple[Move, ...]
    budget: int


@dataclass(frozen=True)
class Decision:
    moves: tuple[Move, ...] = ()
    status: str = "heuristic"
    objective: float | None = None


class Policy(Protocol):
    def choose(self, view: Snapshot) -> Decision:
        """Return feasible, optional idle relocations; no passenger allocation occurs here."""


class Stay:
    def choose(self, view: Snapshot) -> Decision:
        return Decision(status="stay")


class RandomCruise:
    """A seeded random repositioning benchmark with no forecast."""

    def __init__(self, seed: int):
        self.random = Random(seed)

    def choose(self, view: Snapshot) -> Decision:
        ordered = list(view.moves)
        self.random.shuffle(ordered)
        return Decision(greedy(ordered, view, dict(view.free_slots)))


def targets(view: Snapshot, forecast: Forecast) -> tuple[dict[str, float], dict[str, float]]:
    expected = forecast.predict(view.now, view.horizon, view.weekend, view.arrivals)
    supply = dict(view.parked_or_inbound)
    total = sum(expected.values())
    imbalance = {zone: sum(supply.values()) * value / total - supply[zone] if total else 0
                 for zone, value in expected.items()}
    return expected, imbalance


def greedy(ordered: list[Move], view: Snapshot, limits: dict[str, int],
           origin_limits: dict[str, int] | None = None) -> tuple[Move, ...]:
    remaining = limits.copy()
    origin_limit = origin_limits.copy() if origin_limits is not None else None
    selected: list[Move] = []
    vehicles: set[int] = set()
    for move in ordered:
        if len(selected) == view.budget:
            break
        if move.vehicle in vehicles or remaining[move.destination] <= 0:
            continue
        if origin_limit is not None:
            if origin_limit[move.origin] <= 0:
                continue
            origin_limit[move.origin] -= 1
        selected.append(move)
        vehicles.add(move.vehicle)
        remaining[move.destination] -= 1
    return tuple(selected)


class DemandSeeking:
    """Move to zones with more expected requests than current staged supply."""

    def __init__(self, forecast: Forecast):
        self.forecast = forecast

    def choose(self, view: Snapshot) -> Decision:
        expected, _ = targets(view, self.forecast)
        supply = dict(view.parked_or_inbound)
        score = {z: expected[z] - supply[z] for z in expected}
        ordered = sorted((m for m in view.moves if score[m.destination] > max(0, score[m.origin])),
                         key=lambda m: (-score[m.destination], m.miles, m.vehicle, m.destination))
        limits = {zone: min(free, max(0, ceil(score[zone]))) for zone, free in view.free_slots}
        return Decision(greedy(ordered, view, limits))


class Balancing:
    """Greedily trade relative staging deficits against relocation mileage."""

    def __init__(self, forecast: Forecast, mile_penalty: float):
        self.forecast = forecast
        self.mile_penalty = mile_penalty

    def choose(self, view: Snapshot) -> Decision:
        _, gaps = targets(view, self.forecast)
        limits = {z: min(free, max(0, ceil(gaps[z]))) for z, free in view.free_slots}
        surplus = {z: max(0, int(-gap)) for z, gap in gaps.items()}
        def score(move: Move) -> float:
            return gaps[move.destination] - self.mile_penalty * move.miles
        ordered = sorted((m for m in view.moves if surplus[m.origin] and score(m) > 0),
                         key=lambda m: (-score(m), m.vehicle, m.destination))
        return Decision(greedy(ordered, view, limits, surplus))


@dataclass
class MoveTelemetry:
    """Wall-clock time and solver status are recorded apart from scientific outputs."""
    statuses: Counter
    ticks: int = 0
    runtime_ns: int = 0
    max_ns: int = 0
    objective_sum: float = 0.0
