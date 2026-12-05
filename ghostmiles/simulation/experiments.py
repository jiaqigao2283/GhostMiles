"""Run paired-seed stress experiments and a documented aggregate calibration."""

import argparse
import csv
import json
import sqlite3
from collections import Counter, defaultdict
from copy import deepcopy
from pathlib import Path
from statistics import mean, stdev

from ..ingest import ROOT
from .__main__ import run
from .config import parse_scenario

METRICS = (
    "requests", "served_fraction", "wait_p95_seconds_served", "occupied_miles_per_completed",
    "pickup_miles_per_completed", "empty_miles_per_completed", "empty_share", "total_miles",
    "charge_sessions", "charge_queue_max_seconds", "estimated_cost_usd", "expired_mean_offered_miles",
)


def references(path: Path) -> dict:
    """Build mile-weighted reference metrics without using synthetic rows."""
    query = """
    SELECT sum(completed_trips), sum(p3_centimiles), sum(p2_centimiles),
           sum(empty_centimiles), sum(total_centimiles)
    FROM monthly_metrics WHERE month BETWEEN ? AND ?
    """
    result = {"data_class": "observed_regulatory_filing"}
    with sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True) as db:
        for name, bounds in (("calibration_2025", ("2025-01", "2025-12")),
                             ("comparison_2026_h1", ("2026-01", "2026-06"))):
            trips, occupied, pickup, empty, total = db.execute(query, bounds).fetchone()
            result[name] = {
                "start_month": bounds[0], "end_month": bounds[1], "completed_trips": trips,
                "occupied_miles_per_completed": occupied / 100 / trips,
                "pickup_miles_per_completed": pickup / 100 / trips,
                "empty_miles_per_completed": empty / 100 / trips, "empty_share": empty / total,
            }
    return result


def expectation(raw: dict) -> float:
    """Mean occupied length of offered requests before service selection."""
    scenario = parse_scenario(raw)
    numerator = denominator = 0.0
    for window in scenario.windows:
        count = window.requests_per_hour * (window.end - window.start) / 3600
        total_weights = sum(weight for _, _, weight in window.od_weights)
        numerator += count * sum(scenario.network.distance(a, b) * weight
                                 for a, b, weight in window.od_weights) / total_weights
        denominator += count
    if not denominator:
        raise ValueError("Calibration requires positive expected demand")
    return numerator / denominator


def scale_to_reference(raw: dict, target: float) -> float:
    """Solve only for interzonal circuity under a fixed synthetic OD and intrazonal distance."""
    trial = deepcopy(raw)
    trial["network"]["circuity"] = 1.0
    left = expectation(trial)
    trial["network"]["circuity"] = 2.0
    slope = expectation(trial) - left
    if slope <= 0 or target < left:
        raise ValueError("Distance target cannot be reached using circuity of at least one")
    return 1 + (target-left)/slope


def descriptive(values: list[float | None]) -> dict:
    usable = [value for value in values if value is not None]
    return {
        "n": len(usable), "mean": mean(usable) if usable else None,
        "sd_across_days": stdev(usable) if len(usable) > 1 else None,
        "min": min(usable, default=None), "max": max(usable, default=None),
    }


def paired_difference(row: dict, reference: dict, field: str) -> float | None:
    left, right = row[field], reference[field]
    return None if left is None or right is None else left - right


def execute(spec: dict, base: dict, reference: dict) -> tuple[list[dict], dict]:
    if len(spec["seeds"]) < 2 or len(set(spec["seeds"])) != len(spec["seeds"]):
        raise ValueError("Supply at least two distinct seeds")
    variants = spec["variants"]
    if len({v["name"] for v in variants}) != len(variants) or not any(v["name"] == "baseline" for v in variants):
        raise ValueError("Supply unique scenario names including baseline")
    rows, meta = [], {}
    hourly = defaultdict(lambda: defaultdict(Counter))
    target = reference["calibration_2025"]["occupied_miles_per_completed"]
    for change in variants:
        if set(change) - {"name", "vehicles", "chargers", "demand_multiplier", "match_observed_trip_length"}:
            raise ValueError("Unknown scenario override")
        raw = deepcopy(base)
        name = raw["name"] = change["name"]
        raw["fleet"]["vehicles"] = change.get("vehicles", raw["fleet"]["vehicles"])
        if "chargers" in change:
            raw["energy"]["chargers"] = change["chargers"]
        for window in raw["demand"]["windows"]:
            window["requests_per_hour"] *= change.get("demand_multiplier", 1)
        if change.get("match_observed_trip_length"):
            raw["network"]["circuity"] = scale_to_reference(raw, target)
        meta[name] = {"circuity": raw["network"]["circuity"], "expected_offered_trip_miles": expectation(raw)}
        for seed in spec["seeds"]:
            raw["seed"] = seed
            report = run(raw)
            for hour in report["metrics"]["request_hour_counts"]:
                hourly[name][hour["hour"]].update(offered=hour["offered"], completed=hour["completed"])
            rows.append({k: v for k, v in report["metrics"].items() if not isinstance(v, (dict, list))} |
                        {key: report[key] for key in ("scenario_sha256", "demand_sha256")})
    baseline = {row["seed"]: row for row in rows if row["scenario"] == "baseline"}
    summary = {"data_class": "simulated", "seeds": spec["seeds"], "scenario_parameters": meta,
               "scenarios": {}}
    for variant in variants:
        name = variant["name"]
        selected = [row for row in rows if row["scenario"] == name]
        if variant.get("demand_multiplier", 1) == 1:
            if any(row["demand_sha256"] != baseline[row["seed"]]["demand_sha256"] for row in selected):
                raise RuntimeError(f"Paired demand mismatch for {name}")
        summary["scenarios"][name] = {
            "by_arrival_hour": [{"hour": hour, **counts} for hour, counts in sorted(hourly[name].items())],
            "metrics": {field: descriptive([row[field] for row in selected]) for field in METRICS},
            "paired_difference_vs_baseline": {
                field: descriptive([paired_difference(row, baseline[row["seed"]], field) for row in selected])
                for field in METRICS
            },
        }
    return rows, summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", type=Path, default=ROOT / "configs/validation.json")
    parser.add_argument("--db", type=Path, default=ROOT / "data/derived/ghostmiles.sqlite")
    parser.add_argument("--output", type=Path, default=ROOT / "reports/phase2")
    args = parser.parse_args()
    spec = json.loads(args.spec.read_text(encoding="utf-8"))
    base = json.loads((args.spec.parent / spec["base"]).read_text(encoding="utf-8"))
    reference = references(args.db)
    rows, summary = execute(spec, base, reference)
    args.output.mkdir(parents=True, exist_ok=True)
    for filename, value in (("observed_references.json", reference), ("validation_summary.json", summary)):
        (args.output / filename).write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    with (args.output / "validation_runs.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Validated {len(rows)} simulated runs")


if __name__ == "__main__":
    main()
