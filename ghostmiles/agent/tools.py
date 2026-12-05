"""Typed research tools with fixed permissions and explicit scientific definitions."""
import csv
from dataclasses import asdict, dataclass, replace
import hashlib
import json
from pathlib import Path
import sqlite3
import platform
from statistics import mean, stdev
from time import monotonic
from typing import Callable, Generic, TypeVar

from ghostmiles.ingest import ROOT
from ghostmiles.ive.engine import DualFleet
from ghostmiles.ive.experiment import parcel_stream, paired_account, variants
from ghostmiles.ive.model import Economic
from ghostmiles.ive_v2.benchmark import fit, wilson
from ghostmiles.ive_v2.engine import Engine
from ghostmiles.ive_v2.policy import PolicyConfig
from ghostmiles.phase3.demand import synthetic_day
from ghostmiles.phase3.evaluate import interval
from ghostmiles.phase3.flow import Optimized
from ghostmiles.phase3.routing import RoadNetwork
from ghostmiles.simulation.config import load_scenario
from ghostmiles.simulation.metrics import summarize

from .contracts import (Canceled, DataUnavailable, HistoricalInput, METRICS, ResearchError,
                        SIM_METRICS, SimulationInput)

T = TypeVar("T")


def canonical(value) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(value) -> str:
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def file_hash(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


@dataclass
class Budget:
    runs: int
    steps: int
    stop_at: float
    canceled: Callable[[], bool] = lambda: False
    progress: Callable[[int,int],None] = lambda completed, total: None

    def check(self) -> None:
        if self.canceled():
            raise Canceled("Canceled before the next work unit")
        if monotonic() >= self.stop_at:
            raise Canceled("Time budget exhausted before the next work unit")

    def step(self) -> None:
        self.check()
        if self.steps<=0:
            raise ResearchError("Tool step budget exhausted")
        self.steps-=1

    def cohort(self, size: int) -> None:
        self.check()
        if size>self.runs:
            raise ResearchError("Simulation budget exhausted")
        self.runs-=size


@dataclass(frozen=True)
class Tool(Generic[T]):
    name: str
    schema: type[T]
    execute: Callable[[T,Budget],dict]

    def run(self, raw: dict, budget: Budget) -> dict:
        budget.step()
        try:
            args=self.schema(**raw)
        except (TypeError,AttributeError) as exc:
            raise ResearchError("Input does not satisfy the tool schema") from exc
        result=self.execute(args,budget)
        if not isinstance(result,dict) or "data_class" not in result:
            raise ResearchError("Tool output is missing its evidence class")
        canonical(result)  # Reject nonfinite values before report or cache publication.
        return result


@dataclass(frozen=True)
class ReferenceInput:
    identifier: str

    def __post_init__(self):
        if self.identifier not in {"provenance","phase4","phase45","idle_map"}:
            raise ResearchError("Unknown local reference identifier")


class ResearchTools:
    """Bound dependencies fixed by the operator, not the question or model."""

    def __init__(self, root: Path = ROOT):
        self.root=root
        self.db=root/"data/derived/ghostmiles.sqlite"
        self.roads=root/"data/derived/phase3/od-miles.json"
        self.settings=root/"configs/phase45/design.json"
        self.phase4=root/"configs/phase4/benchmark.json"
        self.scenario=root/"configs/phase3/west-la.json"
        self._models=None
        self.tools={
            "historical":Tool("historical",HistoricalInput,self.historical),
            "simulate":Tool("simulate",SimulationInput,self.simulate),
            "reference":Tool("reference",ReferenceInput,self.reference),
        }

    def provenance(self, tool: str, raw: dict) -> dict:
        targets={
            "historical":[self.db,self.root/"data/real/sources.json"],
            "simulate":[self.roads,self.settings,self.phase4,self.scenario],
            "reference":[self.reference_path(raw.get("identifier"))] if tool=="reference" else [],
        }
        if tool not in targets:
            raise ResearchError("Unknown local tool")
        if any(not p.is_file() for p in targets[tool]):
            raise DataUnavailable("Pinned local data are missing. Rebuild the database or road cache as documented.")
        # Source hashes are computed from the installed code, catching dirty and committed changes.
        modules=sorted((self.root/"ghostmiles").rglob("*.py"))
        return {"tool":tool,"inputs":{str(p.relative_to(self.root)):file_hash(p) for p in targets[tool]},
                "runtime":{"python":platform.python_version(),"sqlite":sqlite3.sqlite_version},
                "implementation":digest([(str(p.relative_to(self.root)),file_hash(p)) for p in modules])}

    def historical(self, req: HistoricalInput, budget: Budget) -> dict:
        if not self.db.is_file():
            raise DataUnavailable("Analytical SQLite is absent")
        totals_sql="""SELECT count(*), sum(completed_trips), sum(empty_centimiles), sum(total_centimiles)
                      FROM monthly_metrics WHERE month BETWEEN ? AND ?"""
        grouping="month" if req.grain=="month" else "quarter"  # Fixed identifiers only.
        query=f"""SELECT {grouping},sum(completed_trips),sum(empty_centimiles),sum(total_centimiles)
                  FROM monthly_metrics WHERE month BETWEEN ? AND ? GROUP BY {grouping} ORDER BY {grouping}"""
        with sqlite3.connect(self.db.resolve().as_uri()+"?mode=ro",uri=True) as conn:
            conn.execute("PRAGMA query_only=ON")
            bounds=(req.start,req.end)
            n,count,empty,total=conn.execute(totals_sql,bounds).fetchone()
            if not n:
                raise DataUnavailable("The requested range has no filed monthly observations")
            def row(values):
                completed,e,t=values
                return {"completed_trips":completed,"empty_miles":e/100,
                        "total_miles":t/100,"empty_share":e/t if t else None}
            items=[{"period":period,**row(values)} for period,*values in conn.execute(query,bounds)]
        return {"data_class":"observed_regulatory_filing","summary":row((count,empty,total)),
                "series":items,"month_count":n,"coverage":"California filed deployment months within requested bounds",
                "method":"Sum integer centimiles before computing mileage-weighted ratios."}

    def reference_path(self, identifier) -> Path:
        paths={"provenance":"data/real/sources.json","phase4":"reports/PHASE4_FINDINGS.md",
               "phase45":"reports/PHASE45_FINDINGS.md","idle_map":"reports/phase45/idle_value_map.csv"}
        if identifier not in paths:
            raise ResearchError("Unknown local reference identifier")
        return self.root/paths[identifier]

    def reference(self, req: ReferenceInput, budget: Budget) -> dict:
        path=self.reference_path(req.identifier)
        if not path.is_file():
            raise DataUnavailable("Pinned reference is missing")
        if req.identifier=="idle_map":
            with path.open(newline="",encoding="utf-8") as stream:
                records=list(csv.DictReader(stream))
            return {"data_class":"synthetic","identifier":req.identifier,"schema_version":2,"rows":records}
        return {"data_class":"untrusted_reference","identifier":req.identifier,
                "text":path.read_text(encoding="utf-8")[:24000]}

    def models(self, budget: Budget):
        paths=(self.roads,self.settings,self.phase4,self.scenario)
        key=tuple(file_hash(p) for p in paths)
        if self._models is not None and self._models[0]==key:
            return self._models[1]
        budget.check()
        geo=json.loads(self.roads.read_text())
        phase4=json.loads(self.phase4.read_text())
        design=json.loads(self.settings.read_text())
        base=load_scenario(self.scenario)
        matrix=geo["miles"]
        from math import isfinite
        if set(matrix)!=set(base.network.zones) or any(
            set(row)!=set(matrix) or any(type(x) not in (float,int) or not isfinite(x) or (x<=0 if a!=b else x!=0)
                                        for b,x in row.items()) for a,row in matrix.items()
        ):
            raise ResearchError("Pinned matrix failed connectivity and unit checks")
        base=replace(base,network=RoadNetwork(**vars(base.network),matrix=matrix))
        forecast,v1,landmark,_,_=fit(base,phase4,design)
        self._models=(key,(base,phase4,design,forecast,v1,landmark))
        return self._models[1]

    def simulate(self, req: SimulationInput, budget: Budget) -> dict:
        if len(req.seeds)*len(req.policies)>budget.runs:
            raise ResearchError("Requested cohorts exceed the remaining run budget")
        base,phase4,design,forecasts,v1,landmark=self.models(budget)
        options=dict(next(c for c in design["cases"] if c["id"]==req.case))
        options["passenger_scale"]=options.get("passenger_scale",1)*req.passenger_scale
        options["delivery_scale"]=options.get("delivery_scale",1)*req.delivery_scale
        if req.vehicles is not None:
            options["vehicles"]=req.vehicles
        econ=Economic(**phase4["economics"])
        scenario=variants(base,options)
        config=PolicyConfig(design["lookahead_seconds"],design["minimum_idle"],design["max_incremental_risk"],
                            future_delivery_value=design["opportunity_fee"],
                            minimum_nonparcel_gain=design["minimum_nonparcel_gain"])
        forecast=forecasts[options.get("forecast","adaptive")]
        rows=[]
        for completed,seed in enumerate(req.seeds,start=1):
            budget.cohort(len(req.policies))
            day=synthetic_day(scenario,seed,weekend=False,event=options.get("surprise",False),
                              scale=options["passenger_scale"])
            parcels=parcel_stream(scenario,seed,options,phase4)
            cohort=digest({"passengers":[asdict(r) for r in day.requests],
                           "parcels":[(asdict(o),asdict(d)) for o,d in parcels]})
            for policy in req.policies:
                kwargs=dict(weekend=False,forecast=forecast,availability=v1,economics=econ)
                if policy=="ive2":
                    sim=Engine(replace(scenario,seed=seed),"v2",**kwargs,config=config,landmark=landmark,
                               settings=design|{"parcel_rate":phase4["parcel_hourly"]})
                else:
                    mode={"stay":"baseline","reposition":"baseline","ive1":"ive"}.get(policy,policy)
                    sim=DualFleet(scenario,mode,**kwargs,reposition=Optimized(forecast,2.0) if policy=="reposition" else None)
                outcome=sim.run_dual(list(day.requests),parcels)
                summarize(outcome)
                row=paired_account(outcome,sim,econ)
                validate_run(row)
                rows.append({"seed":seed,"policy":policy,"cohort_sha256":cohort,**row})
            budget.progress(completed,len(req.seeds))
        budget.check()
        result=analyze(rows,req.policies)
        return {"data_class":"synthetic_simulation","case":req.case,"effective_options":options,
                "rows":rows,"analysis":result}


def validate_run(row: dict) -> None:
    from math import isclose
    if (row["requests"]!=row["completed_trips"]+row["unserved"]
        or row["parcels_offered"]!=sum(row[k] for k in ("parcels_delivered","parcels_failed","parcels_canceled","parcels_expired"))
        or not isclose(row["total_miles"],row["passenger_miles"]+row["cargo_miles"]+row["completely_empty_miles"])
        or not isclose(row["contribution"],row["passenger_revenue"]+row["parcel_revenue"]-row["estimated_cost"]
                       -row["additional_parcel_cost"]-row["outside_service_penalty"],abs_tol=1e-7)):
        raise ResearchError("Simulation evidence violates a conservation check")


def analyze(rows: list[dict], policies: tuple[str,...]) -> dict:
    groups={p:{} for p in policies}
    for r in rows:
        if r["seed"] in groups[r["policy"]]:
            raise ResearchError("Duplicate policy-day result")
        groups[r["policy"]][r["seed"]]=r
    baseline=policies[0]
    reference=groups[baseline]
    means={}
    effects={}
    risk={}
    outside={}
    for p,group in groups.items():
        if set(group)!=set(reference) or any(r["cohort_sha256"]!=reference[s]["cohort_sha256"] for s,r in group.items()):
            raise ResearchError("Unpaired day or different exogenous cohort fingerprint")
        means[p]={metric: {"mean":mean(values),"n":len(values),"sd":stdev(values) if len(values)>1 else None}
                  for metric in SIM_METRICS if (values:=[r[metric] for r in group.values() if r[metric] is not None])}
        if p==baseline:
            continue
        pairs=[(r,reference[s]) for s,r in sorted(group.items())]
        effects[p]={metric:interval(delta,75618) for metric in SIM_METRICS
                    if len(delta:=[a[metric]-b[metric] for a,b in pairs
                                   if a[metric] is not None and b[metric] is not None])>=2}
        assessable=[(a,b) for a,b in pairs if a["served_rate"] is not None and b["served_rate"] is not None]
        if assessable:
            breaches=sum(100*(b["served_rate"]-a["served_rate"])>1 or
                         a["resolution_mean_s"]-b["resolution_mean_s"]>30 for a,b in assessable)
            n=len(assessable)
            lo,hi=wilson(breaches,n)
            risk[p]={"rate":breaches/n,"events":breaches,"n":n,"ci95_low":lo,"ci95_high":hi}
        count=sum(a["parcels_delivered"]-b["parcels_delivered"] for a,b in pairs)
        if baseline=="stay" and count>0:
            outside[p]={
                "break_even_external_fee":sum(a["parcel_revenue"]-b["parcel_revenue"]-
                                               (a["contribution"]-b["contribution"]) for a,b in pairs)/count,
                "break_even_outside_miles":sum(a["total_miles"]-b["total_miles"] for a,b in pairs)/count,
            }
    maximize=("contribution","served_rate","parcels_delivered")
    minimize=("total_miles","traction_kwh")
    axes=maximize+minimize
    points={p:{m:v[m]["mean"] for m in axes} for p,v in means.items() if all(m in v for m in axes)}
    front=[p for p,a in points.items() if not any(
        all(b[m]>=a[m] for m in maximize) and all(b[m]<=a[m] for m in minimize)
        and any(b[m]!=a[m] for m in axes) for b in points.values())]
    direct={}
    if "ive1" in groups and "ive2" in groups and baseline!="ive1":
        pairs=[(r,groups["ive1"][s]) for s,r in sorted(groups["ive2"].items())]
        direct={metric:interval(delta,75618) for metric in SIM_METRICS
                if len(delta:=[a[metric]-b[metric] for a,b in pairs
                               if a[metric] is not None and b[metric] is not None])>=2}
    return {"baseline":baseline,"means":means,"paired_effects":effects,
            "ive2_minus_ive1":direct,"service_risk":risk,
            "outside_thresholds":outside,"pareto":front,
            "inference":"Paired day-level percentile bootstrap; daily violation probability uses Wilson intervals."}
