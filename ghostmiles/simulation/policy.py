"""Transparent dispatch decision interface for implementable alternatives."""

from dataclasses import dataclass
from typing import Protocol

from .model import Request


@dataclass(frozen=True)
class Candidate:
    vehicle_id: int
    zone: str
    pickup_seconds: int
    pickup_miles: float
    energy_kwh: float


class DispatchPolicy(Protocol):
    def choose(self, request: Request, candidates: tuple[Candidate, ...]) -> int | None:
        """Return an eligible vehicle ID or decline this assignment."""


class NearestPickup:
    """Minimize time to pickup with deterministic vehicle-ID tie-breaking."""

    def choose(self, request: Request, candidates: tuple[Candidate, ...]) -> int | None:
        chosen = min(candidates, key=lambda c: (c.pickup_seconds, c.vehicle_id), default=None)
        return chosen.vehicle_id if chosen else None
