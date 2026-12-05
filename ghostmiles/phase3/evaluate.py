"""Bounded common-random-number benchmark with frozen synthetic evaluation seeds."""
import argparse
import csv
import hashlib
import json
from collections import defaultdict
from dataclasses import replace
from math import isfinite
from pathlib import Path
from random import Random
from statistics import mean, stdev
from time import perf_counter_ns

from ghostmiles.ingest import ROOT
from ghostmiles.simulation.config import load_scenario
from ghostmiles.simulation.metrics import summarize

from .demand import split_models, synthetic_day
from .flow import Optimized, allocate
from .measurement import measure
from .policy import Balancing, DemandSeeking, Move, RandomCruise, Snapshot, Stay
from .reposition import FleetSimulation
from .routing import RoadNetwork

TARGETS = ("empty_miles", "served_rate", "resolution_mean_s", "total_miles", "cost_per_completion")


def digest(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def variants(base, options):
    speed = tuple(s * options.get("speed_multiplier", 1) for s in base.network.mph_by_hour)
    miles = options.get("nonenergy_mile", base.costs.nonenergy_mile)
    windows = tuple(replace(w, od_weights=tuple(
        (a,b,n * options.get("campus_origin_weight", 1) if a == "campus" else n)
        for a,b,n in w.od_weights
    )) for w in base.windows)
    return replace(base, windows=windows, network=replace(base.network, mph_by_hour=speed),
                   fleet=replace(base.fleet, vehicles=options.get("vehicles", base.fleet.vehicles)),
                   costs=replace(base.costs, nonenergy_mile=miles),
                   energy=replace(base.energy, **{k: options[k] for k in ("chargers", "capacity_kwh", "target_kwh")
                                                 if k in options}))


def controller(name, model, seed, penalty):
    if name == "stay":
        return Stay()
    if name == "cruise":
        return RandomCruise(seed ^ 0x963144A7)
    if name == "demand":
        return DemandSeeking(model)
    if name == "balance":
        return Balancing(model, penalty)
    if name == "flow":
        return Optimized(model, penalty)
    raise ValueError(f"Unknown controller {name}")


def one_run(scenario, day, policy, spec, options):
    started = perf_counter_ns()
    simulation = FleetSimulation(
        scenario, policy, weekend=day.weekend, interval=options.get("interval_seconds", spec["interval_seconds"]),
        horizon=spec["forecast_horizon_seconds"], max_miles=spec["max_reposition_miles"], budget=spec["move_budget"],
    )
    result = simulation.run(list(day.requests))
    elapsed_ms = (perf_counter_ns() - started) / 1e6
    summarize(result)  # Full event and energy ledger conservation, including warm-up.
    outcome = measure(result, options.get("warmup_seconds", spec["warmup_seconds"]))
    timing = simulation.telemetry
    return outcome | {"policy_calls": timing.ticks, "flow_objective_sum": timing.objective_sum,
                      "status_counts": dict(sorted(timing.statuses.items()))}, {
        "simulation_ms": elapsed_ms, "policy_ms": timing.runtime_ns/1e6, "max_tick_ms": timing.max_ns/1e6,
    }


def seeds(spec, key):
    selected = spec[key]
    return range(selected["first"], selected["first"] + selected["replications"])


def development(base, model, spec):
    options = {"id": "medium"}
    paired = defaultdict(list)
    for seed in seeds(spec, "development_seeds"):
        day = synthetic_day(base, seed, weekend=False)
        reference, _ = one_run(base, day, Stay(), spec, options)
        for penalty in spec["flow_penalties"]:
            observed, _ = one_run(base, day, Optimized(model, penalty), spec, options)
            paired[penalty].append({key: observed[key] - reference[key]
                                    for key in ("empty_miles", "served_rate", "resolution_mean_s")})
    rules = {}
    for penalty, rows in paired.items():
        avg = {key: mean(x[key] for x in rows) for key in rows[0]}
        qualifies = (avg["served_rate"] >= -spec["service_guard_pp"]/100
                     and avg["resolution_mean_s"] <= spec["resolution_guard_seconds"])
        rules[penalty] = {"effects_vs_stay": avg, "passes_service_screen": qualifies}
    eligible = [p for p in rules if rules[p]["passes_service_screen"]]
    if eligible:
        selected = min(eligible, key=lambda p: (rules[p]["effects_vs_stay"]["empty_miles"], -p))
        reason = "minimize empty miles among candidates passing the development service screen"
    else:
        selected = max(rules)
        reason = "no candidate passed; retain conservative high-penalty variant for evaluation only"
    return selected, {"decision": reason, "selected_penalty": selected, "candidate_results": rules}


def interval(values: list[float], seed: int) -> dict:
    """Paired-day bootstrap percentile interval; do not resample individual trips."""
    rng = Random(seed)
    n = len(values)
    bootstrap = sorted(mean(rng.choices(values, k=n)) for _ in range(1500))
    return {"n": n, "mean": mean(values), "sd": stdev(values),
            "min": min(values), "max": max(values),
            "ci95_low": bootstrap[37], "ci95_high": bootstrap[1462]}


def compare(rows):
    groups = defaultdict(dict)
    for row in rows:
        groups[(row["scenario"], row["policy"])][row["seed"]] = row
    estimates = []
    for (name, policy), trials in groups.items():
        if policy == "stay":
            continue
        paired = groups[name, "stay"]
        for key in TARGETS:
            if set(paired) != set(trials) or any(paired[s]["demand_sha256"] != trials[s]["demand_sha256"]
                                                for s in trials):
                raise RuntimeError("The policies did not share a complete demand cohort")
            delta = [trial[key] - paired[seed][key] for seed, trial in trials.items()
                     if trial[key] is not None and paired[seed][key] is not None]
            if len(delta) < 2:
                continue
            estimates.append({"scenario": name, "policy": policy, "metric": key, **interval(delta, 87001)})
    return estimates


def pareto(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[row["scenario"], row["policy"]].append(row)
    points = [
        {"scenario": s, "policy": p, "completion": mean(r["served_rate"] for r in trials),
         "empty_miles": mean(r["empty_miles"] for r in trials),
         "mean_cost": mean(r["estimated_cost"] for r in trials),
         "resolution_s": mean(r["resolution_mean_s"] for r in trials)}
        for (s,p), trials in groups.items()
    ]
    for x in points:
        x["pareto_service_empty"] = not any(
            y["scenario"] == x["scenario"] and y["completion"] >= x["completion"]
            and y["empty_miles"] <= x["empty_miles"]
            and (y["completion"] > x["completion"] or y["empty_miles"] < x["empty_miles"]) for y in points
        )
    return points


def scale_profile():
    rows = []
    for fleet in (12, 48, 150, 500, 800):
        zones = tuple("abcdefghij")
        moves = tuple(Move(v, zones[v % 5], z, 0.6+((11*v+ord(z)) % 27)/10, 210)
                      for v in range(fleet) for z in zones[5:])
        snap = Snapshot(1800, 1800, False, (), tuple((z, fleet//5) for z in zones[:5]),
                        tuple((z, fleet) for z in zones[5:]), moves, min(40, max(3, fleet//5)))
        gaps = {z: (-fleet/10 if z in zones[:5] else fleet/10) for z in zones}
        durations = []
        for _ in range(7):
            start = perf_counter_ns()
            solution = allocate(snap, gaps, 0.55, arc_cap=3000)
            durations.append((perf_counter_ns()-start)/1e6)
        rows.append({"idle_vehicles": fleet, "candidate_moves": len(moves), "move_budget": snap.budget,
                     "status": solution.status, "chosen": len(solution.moves), "mean_ms": mean(durations),
                     "max_ms": max(durations)})
    return rows


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def execute(base, network, spec):
    if set(seeds(spec, "development_seeds")) & set(seeds(spec, "test_seeds")):
        raise ValueError("Development and test seeds overlap")
    forecast, diagnostics = split_models(base)
    base = replace(base, network=network)
    penalty, tuning = development(base, forecast["adaptive"], spec)
    alternative = max(spec["flow_penalties"], key=lambda value: abs(value - penalty))
    tuning["alternate_penalty"] = alternative
    evaluations, timings = [], []
    for options in spec["scenarios"]:
        scenario = variants(base, options)
        for seed in seeds(spec, "test_seeds"):
            day = synthetic_day(scenario, seed, weekend=options.get("weekend", False),
                                scale=options.get("scale", 1), event=options.get("event", False),
                                dispersion=options.get("dispersion", 10))
            stream = digest([vars(r) for r in day.requests])
            model = forecast[options.get("forecast", "adaptive")]
            for label in ("stay", "cruise", "demand", "balance", "flow", "flow_alternate"):
                algorithm = "flow" if label.startswith("flow") else label
                weight = alternative if label == "flow_alternate" else (
                    penalty if label == "flow" else spec["balance_penalty"]
                )
                policy = controller(algorithm, model, seed, weight)
                metrics, timing = one_run(scenario, day, policy, spec, options)
                identifiers = {"scenario": options["id"], "seed": seed, "policy": label}
                metrics["status_counts"] = json.dumps(metrics["status_counts"], sort_keys=True)
                evaluations.append({"data_class": "simulated", **identifiers, "demand_sha256": stream, **metrics})
                timings.append(identifiers | timing)
        print(f"Completed {options['id']}", flush=True)
    return evaluations, timings, diagnostics, tuning


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario", type=Path, default=ROOT / "configs/phase3/west-la.json")
    parser.add_argument("--spec", type=Path, default=ROOT / "configs/phase3/benchmark.json")
    parser.add_argument("--roads", type=Path, default=ROOT / "data/derived/phase3/od-miles.json")
    parser.add_argument("--output", type=Path, default=ROOT / "reports/phase3")
    args = parser.parse_args()
    base = load_scenario(args.scenario)
    spec = json.loads(args.spec.read_text())
    roads = json.loads(args.roads.read_text())
    matrix = roads["miles"]
    if set(matrix) != set(base.network.zones) or any(
        set(row) != set(matrix) or any(not isfinite(v) or (v < 0 if a == b else v <= 0)
                                        for b,v in row.items()) for a,row in matrix.items()
    ):
        raise ValueError("Incomplete or invalid OD matrix")
    network = RoadNetwork(**vars(base.network), matrix=matrix)
    rows, timings, diagnostics, tuning = execute(base, network, spec)
    args.output.mkdir(parents=True, exist_ok=True)
    for name, items in (("runs", rows), ("paired_effects", compare(rows)), ("pareto", pareto(rows)),
                        ("timings", timings), ("scaling", scale_profile())):
        write_csv(args.output / (name+".csv"), items)
    receipt = {"data_class": "simulated", "road_source_sha256": roads["source_sha256"],
               "scenario_sha256": digest(json.loads(args.scenario.read_text())),
               "matrix_sha256": digest(matrix), "spec_sha256": digest(spec),
               "runs": len(rows), "tuning": tuning, "forecast": diagnostics}
    (args.output/"benchmark.json").write_text(json.dumps(receipt, indent=2, allow_nan=False)+"\n")


if __name__ == "__main__":
    main()
