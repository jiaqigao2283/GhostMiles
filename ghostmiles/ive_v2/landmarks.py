"""Landmark residual idle distributions and independent calibration diagnostics."""
from collections import defaultdict
from dataclasses import dataclass
from math import fsum
from statistics import mean

from ghostmiles.ive.survival import Spell

CAP = 2400
HORIZONS = (600,1200,2400)


@dataclass(frozen=True)
class Landmark:
    zone: str
    now: int
    age: int
    residual: int


def landmarks(spells: list[Spell], close: int, step: int = 600) -> list[Landmark]:
    """Observe eligible parked vehicles by clock, only with known 40-minute follow-up."""
    out = []
    for spell in spells:
        end = spell.start+spell.duration
        last = min(end-1,close-CAP)
        for now in range(((spell.start+step-1)//step)*step,last+1,step):
            out.append(Landmark(spell.zone,now,now-spell.start,min(CAP,end-now)))
    return out


def age_bin(age: int) -> int:
    return min(2,age//600)


@dataclass
class LandmarkModel:
    """Shrink zone/time/age empirical CDFs toward a pooled residual distribution."""
    pooled: tuple[int,...]
    groups: dict[tuple[str,int,int], tuple[int,...]]
    prior: int = 40

    @classmethod
    def fit(cls, data: list[Landmark]) -> "LandmarkModel":
        if not data:
            raise ValueError("No observed landmarks")
        groups = defaultdict(list)
        for row in data:
            groups[row.zone,row.now//21600,age_bin(row.age)].append(row.residual)
        return cls(tuple(sorted(row.residual for row in data)),
                   {k:tuple(sorted(v)) for k,v in groups.items()})

    def sample(self, zone: str, now: int, age: int) -> tuple[int,...]:
        return self.groups.get((zone,now//21600,age_bin(age)),())

    def cdf(self, duration: int, zone: str, now: int, age: int) -> float:
        from bisect import bisect_right
        local = self.sample(zone,now,age)
        pooled = bisect_right(self.pooled,duration)/len(self.pooled)
        return (bisect_right(local,duration)+self.prior*pooled)/(len(local)+self.prior)

    def probability(self, zone: str, now: int, age: int, duration: int) -> float:
        """P(residual >= duration), conservatively zero beyond the top code."""
        return 0.0 if duration>CAP else 1-self.cdf(duration-1,zone,now,age)

    def quantile(self, p: float, zone: str, now: int, age: int) -> int:
        lo,hi=0,CAP
        while lo<hi:
            mid=(lo+hi)//2
            if self.cdf(mid,zone,now,age)>=p:
                hi=mid
            else:
                lo=mid+1
        return lo


def calibration(model: LandmarkModel, groups: list[list[Landmark]]) -> dict:
    from bisect import bisect_left
    diagnostics = []
    for h in HORIZONS:
        bins = defaultdict(list)
        pooled = 1-bisect_left(model.pooled,h)/len(model.pooled)
        daily, flat = [],[]
        for day in groups:
            if not day:
                continue
            values, errors=[],[]
            for row in day:
                p=model.probability(row.zone,row.now,row.age,h)
                y=int(row.residual>=h)
                values.append((p-y)**2)
                errors.append((pooled-y)**2)
                bins[min(4,int(p*5))].append((p,y))
            daily.append(mean(values))
            flat.append(mean(errors))
        diagnostics.append({"horizon_s":h,"brier_mean_day":mean(daily),"pooled_brier_mean_day":mean(flat),
                            "bins":[{"bin":b,"n":len(v),"mean_prediction":mean(x for x,_ in v),
                                     "frequency":mean(y for _,y in v)} for b,v in sorted(bins.items())]})
    coverage, length, mae = [],[],[]
    for day in groups:
        values=[]
        for x in day:
            args=x.zone,x.now,x.age
            lo,mid,hi=(model.quantile(p,*args) for p in (0.1,0.5,0.9))
            values.append((int(lo<=x.residual<=hi),hi-lo,abs(mid-x.residual)))
        if values:
            coverage.append(mean(x[0] for x in values))
            length.append(mean(x[1] for x in values))
            mae.append(mean(x[2] for x in values))
    return {"days":len(groups),"landmarks":fsum(map(len,groups)),"horizons":diagnostics,
            "central_80pct_coverage_mean_day":mean(coverage),"interval_width_s":mean(length),
            "median_prediction_mae_s":mean(mae)}
