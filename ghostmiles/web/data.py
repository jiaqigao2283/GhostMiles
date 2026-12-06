"""Read-only views over approved GhostMiles analytical and research artifacts."""
import csv
from dataclasses import asdict
from functools import lru_cache
import gzip
import json
from pathlib import Path
import sqlite3
from statistics import mean

from ghostmiles.agent.contracts import HistoricalInput, ResearchError
from ghostmiles.agent.tools import Budget, ResearchTools
from ghostmiles.ingest import ROOT
from time import monotonic

LIBRARY = {
    **{f"phase{p}": (f"Phase {'4.5' if p == '45' else p} findings", f"reports/PHASE{p}_FINDINGS.md")
       for p in ("0", "1", "2", "3", "4", "45", "5")},
    "data": ("Data dictionary", "docs/DATA_DICTIONARY.md"),
    "provenance": ("Analytical database", "docs/ANALYTICAL_DATABASE.md"),
    "sim": ("Simulation assumptions", "docs/SIMULATION_ASSUMPTIONS.md"),
    "routing": ("West LA routing proxy", "docs/PHASE3_GEOGRAPHY.md"),
    "optimization": ("Minimum-cost flow formulation", "docs/PHASE3_OPTIMIZATION.md"),
    "ive1": ("IVE 1.0 formulation", "docs/IVE_FORMULATION.md"),
    "ive2": ("IVE 2.0 formulation", "docs/IVE_V2_FORMULATION.md"),
    "audit45": ("Phase 4.5 scientific audit", "reports/PHASE45_AUDIT.md"),
    "literature": ("Related work", "docs/PHASE4_RELATED_WORK.md"),
    "validation": ("Validation and limitations", "docs/VALIDATION_AND_LIMITATIONS.md"),
    "agent": ("Research agent architecture", "docs/AGENT_ARCHITECTURE.md"),
    "evaluate": ("Agent evaluation", "docs/AGENT_EVALUATION.md"),
    "reproduce": ("Agent reproduction", "docs/AGENT_REPRODUCTION.md"),
    "learn": ("Phase 6 developer learning guide", "docs/LEARNING_GUIDE_PHASE6.md"),
    "learn45": ("Phase 4.5 developer learning guide", "docs/LEARNING_GUIDE_PHASE45.md"),
    "learn5": ("Phase 5 developer learning guide", "docs/LEARNING_GUIDE_PHASE5.md"),
    "audit3": ("Phase 3 simulation audit", "reports/PHASE3_AUDIT.md"),
    "ive1arch": ("IVE 1.0 architecture", "docs/IVE_ARCHITECTURE.md"),
    "ive2arch": ("IVE 2.0 architecture", "docs/IVE_V2_ARCHITECTURE.md"),
    "phase6": ("Phase 6 findings", "reports/PHASE6_FINDINGS.md"),
    "webreproduce": ("Local application reproduction", "docs/WEB_REPRODUCTION.md"),
}
POLICY_LABELS = {
    "stay":"Stay and Wait","cruise":"Random Cruising","demand":"Demand Repositioning",
    "balance":"Supply–Demand Balance","flow":"Minimum-cost Flow",
    "flow_alternate":"Flow · Low Penalty","reposition":"Passenger Flow Repositioning",
    "dedicated":"Dedicated Fleet","offpeak":"Fixed Off-peak","greedy":"Greedy Delivery",
    "opportunity":"Opportunity Cost","ive1":"IVE 1.0","ive2":"IVE 2.0",
    "no_idle":"Ablation · Idle Window","no_multi":"Ablation · Action Choice",
    "no_protect":"Ablation · Protection","no_uncertainty":"Ablation · Uncertainty",
    "no_position":"Ablation · Positioning","no_charge":"Ablation · Charging",
}


def read_csv(relative: str) -> list[dict]:
    with (ROOT/relative).open(newline="",encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def number(value: str):
    if not value:
        return None
    if value in {"True","False"}:
        return value=="True"
    try:
        return int(value)
    except ValueError:
        try:
            return float(value)
        except ValueError:
            return value


def filed_trip_records(tools: ResearchTools) -> int:
    """Count fulfilled and unfulfilled records from the pinned trip-file summaries."""
    with sqlite3.connect(tools.db.resolve().as_uri() + "?mode=ro", uri=True) as db:
        return db.execute("SELECT COALESCE(SUM(fulfilled + unfulfilled), 0) FROM trip_member_summary").fetchone()[0]


def typed(rows):
    return [{k:number(v) for k,v in row.items()} for row in rows]


@lru_cache(maxsize=1)
def county_reference() -> dict:
    return json.loads((ROOT/"configs/v11/california-counties.json").read_text(encoding="utf-8"))


def history(tools: ResearchTools, req: HistoricalInput) -> dict:
    base=tools.historical(req,Budget(0,1,monotonic()+10))
    q=req.grain
    field="month" if q=="month" else "quarter"
    if not tools.db.is_file():
        raise FileNotFoundError("Analytical database is unavailable")
    with sqlite3.connect(tools.db.resolve().as_uri()+"?mode=ro",uri=True) as conn:
        conn.execute("PRAGMA query_only=ON")
        conn.row_factory=sqlite3.Row
        query=f"""
        SELECT {field} AS period, sum(completed_trips) AS completed_trips,
               sum(total_centimiles)/100.0 AS total_miles,
               sum(p3_centimiles)/100.0 AS occupied_miles,
               sum(p1_centimiles)/100.0 AS pre_request_miles,
               sum(p2_centimiles)/100.0 AS pickup_miles,
               sum(empty_centimiles)/100.0 AS empty_miles,
               1.0*sum(empty_centimiles)/NULLIF(sum(total_centimiles),0) AS empty_share,
               sum(empty_centimiles)/100.0/NULLIF(sum(completed_trips),0) AS empty_per_trip
        FROM monthly_metrics WHERE month BETWEEN ? AND ? GROUP BY {field} ORDER BY {field}"""
        series=[dict(r) for r in conn.execute(query,(req.start,req.end))]
        coverage=[dict(r) for r in conn.execute(
            """SELECT month,county_fips,reported_tracts FROM county_month_coverage
               WHERE month BETWEEN ? AND ? ORDER BY month,county_fips""",(req.start,req.end))]
    reference = county_reference()
    for row in coverage:
        row["county_name"] = reference["counties"].get(row["county_fips"], {}).get("name")
    return base|{"series":series,"coverage_rows":coverage,"query":asdict(req),"county_reference":reference,
                 "source":"CPUC Waymo Driverless Deployment · pinned public releases"}


def catalog() -> list[dict]:
    return [{"id":k,"title":v[0],"path":v[1]} for k,v in LIBRARY.items()]


def document(identifier: str) -> dict:
    if identifier not in LIBRARY:
        raise ResearchError("Unknown library document")
    title,path=LIBRARY[identifier]
    return {"id":identifier,"title":title,"path":path,"markdown":(ROOT/path).read_text(encoding="utf-8")}


@lru_cache(maxsize=1)
def zones() -> list[dict]:
    return json.loads((ROOT/"configs/phase3/west-la.json").read_text())["zones"]


@lru_cache(maxsize=2)
def benchmark(phase: str) -> dict:
    if phase not in {"3","45"}:
        raise ResearchError("Unknown benchmark phase")
    folder=f"reports/phase{phase}"
    summary=typed(read_csv(folder+"/pareto.csv"))
    effects=typed(read_csv(folder+"/paired_effects.csv"))
    runs=typed(read_csv(folder+"/runs.csv"))
    if phase=="3":
        for table in (summary,effects,runs):
            for row in table:
                row["case"]=row.get("scenario")
    if phase == "3":
        for row in effects:
            row["reference"] = "stay"
    groups={}
    for row in runs:
        groups.setdefault((row["case"],row["policy"]),[]).append(row)
    metrics = ("empty_miles","completely_empty_miles","wait_p95_served_s","resolution_mean_s",
               "contribution","estimated_cost","traction_kwh","parcels_delivered","total_miles","served_rate")
    for item in summary:
        bunch=groups.get((item["case"],item["policy"]),[])
        for metric in metrics:
            sample=[x[metric] for x in bunch if isinstance(x.get(metric),(float,int))]
            if sample:
                item[metric]=mean(sample)
        item.setdefault("served_rate",item.get("completion"))
        item.setdefault("total_miles",None)
        item.setdefault("frontier",item.get("pareto_service_empty"))
        item["replications"]=len(bunch)
    risks=typed(read_csv(folder+"/service_risk.csv")) if phase=="45" else []
    return {"phase":phase,"summary":summary,"effects":effects,"risk":risks,
            "policies":POLICY_LABELS,"source":folder,"data_class":"synthetic_simulation"}


@lru_cache(maxsize=1)
def idle() -> dict:
    p45="reports/phase45/"
    return {"zones":zones(),"v1":typed(read_csv("reports/phase4/idle_value_map.csv")),
            "v2":typed(read_csv(p45+"idle_value_map.csv")),
            "outside":typed(read_csv(p45+"outside_boundaries.csv"))}


@lru_cache(maxsize=1)
def trace() -> list[dict]:
    with gzip.open(ROOT/"reports/phase45/decision_trace.jsonl.gz","rt",encoding="utf-8") as stream:
        return [json.loads(line) for line in stream]
