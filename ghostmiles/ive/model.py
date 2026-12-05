"""Immutable parcel offers and independent, hidden service realizations."""
from dataclasses import dataclass
from enum import StrEnum


class ParcelOutcome(StrEnum):
    WAITING = "waiting"
    ACTIVE = "active"
    COMPLETED = "completed"
    EXPIRED = "expired"
    CANCELED = "canceled"
    MERCHANT_FAILED = "merchant_failed"
    RECIPIENT_FAILED = "recipient_failed"
    LATE_RETURN = "late_return"


@dataclass(frozen=True)
class Offer:
    id: int
    arrival: int
    merchant: str
    recipient: str
    ready: int
    pickup_by: int
    recipient_ready: int
    deliver_by: int
    liters: int
    revenue: float
    handling_scale: float = 1.0


@dataclass(frozen=True)
class ServiceDraw:
    load_s: int
    unload_s: int
    return_s: int
    merchant_failure: bool
    recipient_failure: bool
    cancel_at: int | None


@dataclass
class Parcel:
    offer: Offer
    outcome: ParcelOutcome = ParcelOutcome.WAITING
    vehicle: int | None = None
    started: int | None = None
    loaded: int | None = None
    finished: int | None = None
    handling_seconds: int = 0
    failure: ParcelOutcome | None = None


@dataclass(frozen=True)
class Economic:
    fare: float = 14.0
    parcel_handling_per_hour: float = 24.0
    switch_cost: float = 0.65
    failure_cost: float = 2.0
    outsourcing_cost: float = 0.0
    peak_reserve: int = 2
    max_risk: float = 0.68
    charging_shadow_per_kwh: float = 0.10
    positioning_per_staged_vehicle: float = 0.15
    failure_probability: float = 0.08
