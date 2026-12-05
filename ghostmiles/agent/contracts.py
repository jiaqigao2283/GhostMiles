"""Versioned contracts and validation for the offline research service."""
from dataclasses import dataclass
from enum import StrEnum
from math import isfinite
from typing import Protocol

POLICIES = ("stay", "reposition", "dedicated", "offpeak", "greedy", "opportunity", "ive1", "ive2")
CASES = ("base", "surge", "forecast_failure", "parcel_surge", "charger_failure", "slow_roads",
         "handoff_tail", "small_fleet", "weak_margin", "compound")
METRICS = {
    "completed_trips": ("party requests", "Completed passenger parties"),
    "passenger_miles": ("vehicle mi", "Distance driven with a passenger"),
    "empty_miles": ("vehicle mi", "Filed pre-acceptance and pickup VMT"),
    "empty_share": ("fraction", "Empty VMT divided by total filed VMT"),
    "total_miles": ("vehicle mi", "Fleet distance across all leg purposes"),
    "completely_empty_miles": ("vehicle mi", "Distance with no passenger or cargo"),
    "served_rate": ("fraction", "Completed passenger parties divided by offered passenger parties"),
    "unserved": ("party requests", "Passenger requests that reached pickup expiry"),
    "wait_mean_served_s": ("seconds", "Average pickup time among served requests only"),
    "wait_p95_served_s": ("seconds", "Daily P95 pickup time among served requests only"),
    "resolution_mean_s": ("seconds", "Mean time to passenger pickup or expiry across all offers"),
    "parcels_delivered": ("orders", "Parcels completed by the modeled fleet"),
    "contribution": ("assumed USD", "Modeled completed revenue less fleet and handling costs"),
    "traction_kwh": ("kWh", "Battery traction energy, excluding upstream electricity losses"),
    "service_violation": ("fraction of days", "Days above one-pp completion loss or 30-s resolution increase"),
    "break_even_external_fee": ("assumed USD/order", "Fixed-policy fee threshold for external fulfillment"),
    "break_even_outside_miles": ("vehicle mi/order", "Fixed-policy distance threshold for outside fulfillment"),
}
SIM_METRICS = tuple(k for k in METRICS if k not in (
    "empty_miles", "empty_share", "service_violation", "break_even_external_fee", "break_even_outside_miles"
))
PRIMARY_METRICS = ("served_rate", "total_miles", "contribution", "parcels_delivered", "resolution_mean_s",
                   "completely_empty_miles", "traction_kwh", "wait_p95_served_s")


class ResearchError(ValueError):
    """A structured research boundary or invalid input."""


class DataUnavailable(ResearchError):
    """A required pinned local dependency is missing."""


class Canceled(ResearchError):
    """A cooperative stop was requested."""


class Intent(StrEnum):
    HISTORY = "history"
    SINGLE = "single"
    FLEET = "fleet"
    ECONOMICS = "economics"
    SERVICE = "service"
    SHOCK = "shock"
    VERSIONS = "versions"
    ADMISSION = "admission"
    UNSUPPORTED = "unsupported"
    AMBIGUOUS = "ambiguous"


@dataclass(frozen=True)
class Interpretation:
    intent: Intent
    confirmatory: bool = False


@dataclass(frozen=True)
class Plan:
    question: str
    intent: str
    objective: str
    required_data: tuple[str, ...]
    policies: tuple[str, ...]
    cases: tuple[str, ...]
    independent_variables: tuple[str, ...]
    metrics: tuple[str, ...]
    seeds: tuple[int, ...]
    followup_seeds: tuple[int, ...]
    max_runs: int
    max_steps: int
    stopping_rule: str
    validation: tuple[str, ...]
    assumptions: tuple[str, ...]
    history: "HistoricalInput | None" = None


@dataclass(frozen=True)
class SimulationInput:
    case: str
    policies: tuple[str, ...]
    seeds: tuple[int, ...]
    vehicles: int | None = None
    passenger_scale: float = 1.0
    delivery_scale: float = 1.0

    def __post_init__(self):
        if self.case not in CASES:
            raise ResearchError("Unsupported scenario case")
        if not 1 <= len(self.policies) <= 4 or len(set(self.policies)) != len(self.policies) or any(
            p not in POLICIES for p in self.policies
        ):
            raise ResearchError("Supply one to four distinct policies from the registry")
        if (not 1 <= len(self.seeds) <= 32 or len(set(self.seeds)) != len(self.seeds)
                or any(type(s) is not int or not 65000 <= s <= 99999 for s in self.seeds)):
            raise ResearchError("Use one to 32 unique integer seeds in the agent range 65000–99999")
        if self.vehicles is not None and (type(self.vehicles) is not int or not 6 <= self.vehicles <= 24):
            raise ResearchError("Fleet size must be an integer between 6 and 24")
        if any(type(v) not in (int,float) or not isfinite(v) or not 0.40 <= v <= 1.8
               for v in (self.passenger_scale,self.delivery_scale)):
            raise ResearchError("Demand multipliers must be finite and between 0.40 and 1.80")


@dataclass(frozen=True)
class HistoricalInput:
    grain: str = "month"
    start: str = "2025-01"
    end: str = "2026-09"

    def __post_init__(self):
        import re
        if self.grain not in {"month","quarter"} or any(
            not re.fullmatch(r"20\d{2}-(0[1-9]|1[0-2])", x) for x in (self.start,self.end)
        ) or self.start > self.end:
            raise ResearchError("Specify month or quarter and an ordered YYYY-MM range")
        if self.grain=="quarter" and (self.start[-2:] not in {"01","04","07","10"}
                                     or self.end[-2:] not in {"03","06","09","12"}):
            raise ResearchError("Quarter summaries require whole-quarter date boundaries")


class Interpreter(Protocol):
    provider_id: str

    def interpret(self, question: str) -> Interpretation: ...
