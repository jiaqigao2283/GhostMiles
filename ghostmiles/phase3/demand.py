"""Synthetic demand regimes and chronological, online-safe count forecasts."""
from collections import Counter
from dataclasses import dataclass, replace
from math import fsum
from random import Random
from typing import Protocol

from ghostmiles.simulation.config import DemandWindow, Scenario
from ghostmiles.simulation.demand import generate
from ghostmiles.simulation.model import Request

BLOCK = 1800
BLOCKS = 48


@dataclass(frozen=True)
class Arrival:
    """Information available to a policy after a request arrives."""
    time: int
    origin: str


@dataclass(frozen=True)
class SyntheticDay:
    weekend: bool
    requests: tuple[Request, ...]


def synthetic_day(base: Scenario, seed: int, *, weekend: bool, scale: float = 1.0,
                  dispersion: float = 10.0, event: bool = False) -> SyntheticDay:
    """Use gamma-Poisson window rates and a separate, unforeseen event stream."""
    if scale < 0 or dispersion <= 0:
        raise ValueError("Expected nonnegative scale and positive dispersion")
    intensity = Random(seed ^ 0x0D25BC76)
    windows = tuple(replace(
        w, requests_per_hour=w.requests_per_hour * scale * intensity.gammavariate(dispersion, 1/dispersion)
        * ((0.58 if w.start in (21600, 54000) else 0.90) if weekend else 1)
    ) for w in base.windows)
    requests = generate(replace(base, seed=seed, windows=windows))
    if event:
        # A synthetic event at UCLA, absent from forecast training.
        weights = (("campus", "santa_monica", 2), ("campus", "culver_city", 2),
                   ("campus", "century", 2), ("campus", "brentwood", 1))
        overlay = DemandWindow(63000, 64800, 95, weights)
        requests += generate(replace(base, seed=seed ^ 0xB1AA871B, windows=(overlay,)))
    ordered = sorted(requests, key=lambda request: request.arrival)
    return SyntheticDay(weekend, tuple(replace(request, id=i) for i, request in enumerate(ordered)))


class Forecast(Protocol):
    def predict(self, now: int, horizon: int, weekend: bool,
                arrivals: tuple[Arrival, ...]) -> dict[str, float]:
        """Expected arrivals by origin over [now, now+horizon)."""


@dataclass
class HistoricalForecast:
    """Global mean or shrunken weekday/weekend half-hour profile."""
    zones: tuple[str, ...]
    baseline: dict[str, float]
    profile: dict[tuple[bool, int, str], float] | None

    def period(self, now: int, horizon: int, weekend: bool) -> dict[str, float]:
        result = dict.fromkeys(self.zones, 0.0)
        end = now + horizon
        while now < end:
            block = now // BLOCK
            segment_end = min(end, (block + 1) * BLOCK)
            fraction = (segment_end - now) / BLOCK
            for zone in self.zones:
                expected = self.profile[weekend, block % BLOCKS, zone] if self.profile else self.baseline[zone]
                result[zone] += fraction * expected
            now = segment_end
        return result

    def predict(self, now: int, horizon: int, weekend: bool,
                arrivals: tuple[Arrival, ...]) -> dict[str, float]:
        return self.period(now, horizon, weekend)


@dataclass
class AdaptiveForecast:
    """Adjust seasonal counts by a bounded causal, pooled recent-demand multiplier."""
    seasonal: HistoricalForecast
    gain: float

    def predict(self, now: int, horizon: int, weekend: bool,
                arrivals: tuple[Arrival, ...]) -> dict[str, float]:
        prior = self.seasonal.period(now, horizon, weekend)
        start = max(0, now - 3600)
        expected = sum(self.seasonal.period(start, now - start, weekend).values())
        actual = sum(start <= obs.time < now for obs in arrivals)
        multiplier = (4 + actual) / (4 + expected)
        adjustment = 1 + self.gain * (max(0.45, min(2.5, multiplier)) - 1)
        return {zone: value * adjustment for zone, value in prior.items()}


def fit(days: list[SyntheticDay], zones: tuple[str, ...], *, seasonal: bool) -> HistoricalForecast:
    """Fit on complete historical days with all zero cells represented."""
    if not days:
        raise ValueError("Historical forecast requires training days")
    total = Counter(request.origin for day in days for request in day.requests)
    baseline = {zone: (total[zone] + 0.1) / (len(days) * BLOCKS) for zone in zones}
    if not seasonal:
        return HistoricalForecast(zones, baseline, None)
    by_type = Counter(day.weekend for day in days)
    counts = Counter((day.weekend, request.arrival // BLOCK, request.origin)
                     for day in days for request in day.requests)
    prior_days = 2
    profile = {
        (weekend, block, zone):
        (counts[weekend, block, zone] + prior_days * baseline[zone]) / (by_type[weekend] + prior_days)
        for weekend in (False, True) for block in range(BLOCKS) for zone in zones
    }
    return HistoricalForecast(zones, baseline, profile)


def scores(forecast: Forecast, days: list[SyntheticDay], zones: tuple[str, ...]) -> dict:
    """Score only information available before each half-hour target opens."""
    errors, squared = [], []
    for day in days:
        counts = Counter((request.arrival // BLOCK, request.origin) for request in day.requests)
        cursor = 0
        history: list[Arrival] = []
        for block in range(BLOCKS):
            now = block * BLOCK
            while cursor < len(day.requests) and day.requests[cursor].arrival < now:
                request = day.requests[cursor]
                history.append(Arrival(request.arrival, request.origin))
                cursor += 1
            prediction = forecast.predict(now, BLOCK, day.weekend, tuple(history))
            for zone in zones:
                error = prediction[zone] - counts[block, zone]
                errors.append(abs(error))
                squared.append(error**2)
    return {"days": len(days), "zone_blocks": len(errors),
            "mae": fsum(errors)/len(errors), "rmse": (fsum(squared)/len(squared))**0.5}


def split_models(base: Scenario) -> tuple[dict[str, Forecast], dict]:
    """Fit with 40 days, select one adaptive gain on 12 days, test on 16 days."""
    zones = tuple(base.network.zones)
    def days(start, count, shocks):
        return [
            synthetic_day(base, start+i, weekend=i % 7 in (5, 6), event=shocks and i % 5 == 0)
            for i in range(count)
        ]
    train, tune, test = days(30000, 40, False), days(31000, 12, True), days(32000, 16, True)
    naive, seasonal = fit(train, zones, seasonal=False), fit(train, zones, seasonal=True)
    tuning = {gain: scores(AdaptiveForecast(seasonal, gain), tune, zones)["rmse"]
              for gain in (0.0, 0.35, 0.7, 1.0)}
    selected = min(tuning, key=tuning.get)
    models = {"naive": naive, "seasonal": seasonal, "adaptive": AdaptiveForecast(seasonal, selected)}
    return models, {
        "data_class": "synthetic", "training_seeds": [30000, 30039], "tuning_seeds": [31000, 31011],
        "test_seeds": [32000, 32015], "selected_adaptation_gain": selected,
        "tuning_rmse_by_gain": tuning,
        "test_scores": {name: scores(model, test, zones) for name, model in models.items()},
    }
