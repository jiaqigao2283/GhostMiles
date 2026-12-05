"""Empirical right-censored availability curves from passenger-only traces."""
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from math import fsum

from ghostmiles.simulation.engine import Result


@dataclass(frozen=True)
class Spell:
    zone: str
    start: int
    duration: int
    ended: bool


def spells(result: Result) -> list[Spell]:
    close = result.scenario.horizon_seconds
    first_zone = {}
    arrivals = defaultdict(list)
    for leg in result.ledger.legs:
        first_zone.setdefault(leg.vehicle, leg.origin)
        arrivals[leg.vehicle].append((leg.arrive,leg.destination))
    open_spells = {v.id: (0, first_zone.get(v.id, v.zone)) for v in result.vehicles.values()}
    found = []
    for when, vid, old, new in result.ledger.trace:
        if when >= close:
            break
        if old == "parked":
            start, zone = open_spells.pop(vid)
            if start >= 7200 and when > start:
                found.append(Spell(zone, start, when-start, True))
        if new == "parked":
            # A local parking transition follows service at the last completed leg location.
            legs = arrivals[vid]
            index = bisect_right(legs,(when,chr(0x10FFFF)))-1
            open_spells[vid] = (when,legs[index][1] if index>=0 else result.vehicles[vid].zone)
    found.extend(Spell(zone,start,close-start,False) for start,zone in open_spells.values() if start >= 7200)
    return found


@dataclass(frozen=True)
class Curve:
    points: tuple[tuple[int, float], ...]
    n: int
    max_time: int

    def at(self, time: int) -> float:
        index = bisect_right(self.points, (time, 1.0)) - 1
        return self.points[index][1] if index >= 0 else 1.0

    def remaining(self, age: int, duration: int) -> float:
        if age+duration > self.max_time or self.at(age) <= 0:
            return 0.0
        return self.at(age+duration)/self.at(age)


def fit_curve(data: list[Spell]) -> Curve:
    if not data:
        raise ValueError("Availability fitting requires observed or censored spells")
    exits = Counter((e.duration,e.ended) for e in data)
    at_risk, survival, points = len(data), 1.0, []
    for time in sorted({e.duration for e in data}):
        ended = exits[time, True]
        if ended:
            survival *= 1-ended/at_risk
            points.append((time,survival))
        at_risk -= ended + exits[time,False]
    return Curve(tuple(points),len(data),max(s.duration for s in data))


@dataclass
class Availability:
    pooled: Curve
    local: dict[tuple[str,int], Curve]

    @classmethod
    def fit(cls, data: list[Spell]) -> "Availability":
        groups = defaultdict(list)
        for s in data:
            groups[s.zone,s.start//21600].append(s)
        return cls(fit_curve(data), {key:fit_curve(group) for key,group in groups.items() if len(group)>=30})

    def probability(self, zone: str, start: int, now: int, duration: int) -> float:
        age = now-start
        local = self.local.get((zone,start//21600))
        pooled = self.pooled.remaining(age,duration)
        if not local or age+duration > local.max_time:
            return pooled
        weight = local.n/(local.n+60)
        return weight*local.remaining(age,duration)+(1-weight)*pooled


def validate(model: Availability, days: list[list[Spell]], horizon: int = 1200) -> dict:
    """Evaluate spell-onset predictions only where outcomes are observed at horizon."""
    samples = []
    errors_by_day = []
    censored = 0
    for day in days:
        errors = []
        for s in day:
            if not s.ended and s.duration <= horizon:
                censored += 1
                continue
            prediction = model.probability(s.zone,s.start,s.start,horizon)
            label = int(s.duration > horizon)
            samples.append((prediction,label))
            errors.append((prediction-label)**2)
        if errors:
            errors_by_day.append(fsum(errors)/len(errors))
    bins = []
    for i in range(5):
        cell = [(p,y) for p,y in samples if min(4,int(p*5))==i]
        if cell:
            bins.append({"bin":i,"n":len(cell),"predicted":fsum(p for p,_ in cell)/len(cell),
                         "observed":fsum(y for _,y in cell)/len(cell)})
    return {"horizon_s":horizon,"days":len(days),"spell_count":len(samples),"unresolved_censored_excluded":censored,
            "mean_daily_brier":fsum(errors_by_day)/len(errors_by_day),"reliability":bins}
