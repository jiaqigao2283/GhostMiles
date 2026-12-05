"""Run a configured passenger-service experiment and export a reproducibility receipt."""

import argparse
import hashlib
import json
import sys
from dataclasses import asdict
from pathlib import Path

from .config import parse_scenario
from .demand import generate
from .engine import Simulation
from .metrics import summarize


def run(raw: dict, trace: bool = False) -> dict:
    scenario = parse_scenario(raw)
    requests = generate(scenario)
    result = Simulation(scenario).run(requests)
    config_bytes = json.dumps(raw, sort_keys=True, separators=(",", ":")).encode()
    demand_bytes = json.dumps([asdict(request) for request in requests], sort_keys=True,
                              separators=(",", ":")).encode()
    payload = {
        "schema_version": 1,
        "python": ".".join(map(str, sys.version_info[:3])),
        "dispatch_policy": "nearest_pickup_eta",
        "scenario_sha256": hashlib.sha256(config_bytes).hexdigest(),
        "demand_sha256": hashlib.sha256(demand_bytes).hexdigest(),
        "metrics": summarize(result), "scenario": raw,
    }
    if trace:
        payload["legs"] = [asdict(leg) for leg in result.ledger.legs]
        payload["jobs"] = [asdict(job) for job in result.jobs.values()]
        payload["state_trace"] = result.ledger.trace
    return payload


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scenario", type=Path)
    parser.add_argument("--seed", type=int, help="Override the scenario seed")
    parser.add_argument("--trace", action="store_true", help="Include synthetic legs, jobs and transitions")
    parser.add_argument("--output", type=Path, help="Write JSON to this path instead of stdout")
    args = parser.parse_args()
    raw = json.loads(args.scenario.read_text(encoding="utf-8"))
    if args.seed is not None:
        raw["seed"] = args.seed
    output = json.dumps(run(raw, args.trace), indent=2, allow_nan=False) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(output, encoding="utf-8")
    else:
        print(output, end="")


if __name__ == "__main__":
    main()
