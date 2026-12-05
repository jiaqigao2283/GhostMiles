# GhostMiles · Phase 1 and Phase 2 development session

**Date:** December 5, 2026.
**Project:** The existing GhostMiles directory was found at `/Users/jackgao/Desktop/GhostMiles`. The original `Documents/ChatGPT/GhostMiles` path was absent. Work proceeded on the intact desktop copy with the original data and research preserved.

## Accomplishments

- Established local Git history from the original Phase 0 files (`9260c52`). Preserved the source files in place and kept the raw archive and personal editor history outside version control.
- Rebuilt the data products from pinned releases with an independent parser. Implemented and verified SQLite, reusable Python modules, documented SQL, and longitudinal analysis. Committed Phase 1 locally (`11c234c`) before starting simulation development.
- Built the Phase 2 passenger simulator and validation suite. The engine supports time-dependent OD demand, individual vehicle state, queueing, dispatch, pickups and drop-offs, empty legs, finite parking and charging, electricity and operating costs, and deterministic replay. Phase 2 is a dedicated local Git commit.
- Kept execution local with public sources. No paid API, remote publishing, or Phase 3 implementation.

## Research findings

The second parser recovered 21 months, 23,872,536 trip rows, 22,686,943 completed trips, and 49,422 tract-months across 18 counties. The full-period empty share is 44.60%. In 2026 Q3, empty share increased to 47.87% as declared ODD coverage expanded. The observed inverse association between trip volume and empty share largely disappeared in adjacent-month differences, so the series does not establish a causal efficiency effect of scale.

The validation suite includes 60 synthetic runs. In the baseline, completion averaged 78.9%. The modeled afternoon peak completed 46.2% of its requests. The 18-vehicle variant improved overall completion by 9.8 percentage points while adding miles and cost. Single-charger and high-demand runs exposed long charging queues. A variant calibrated to 3.50 offered miles per trip achieved 3.24 miles per completed trip after service selection. The simulator also produced higher pickup mileage and lower P1-like mileage than the observed aggregate references. These gaps remain visible.

## Architecture and file inventory

| Files | Role |
| --- | --- |
| `ghostmiles/ingest.py`, `sql/schema.sql`, `sql/research.sql`, `data/derived/ghostmiles.sqlite` | Validated data pipeline, analytical schema, queries and generated database |
| `ghostmiles/analysis.py`, `requirements-viz.txt`, `reports/phase1/` | Longitudinal statistics, pinned plotting dependencies, figures and tables |
| `ghostmiles/simulation/` | Typed domain, validated scenario parsing, seeded demand, dispatch protocol, event calendar, metrics, CLI and experiment runner |
| `configs/west-la.json`, `configs/validation.json`, `reports/phase2/` | Baseline, validation suite and separately labeled observed references and simulated results |
| `tests/test_data.py`, `tests/test_simulation.py` | Data and simulation automated tests |
| `docs/ANALYTICAL_DATABASE.md`, `docs/SIMULATION_ARCHITECTURE.md`, `docs/SIMULATION_ASSUMPTIONS.md` | Provenance, schema, architecture and assumptions |
| `reports/PHASE1_FINDINGS.md`, `reports/PHASE2_FINDINGS.md`, `SESSION_SUMMARY.md` | Research narratives and delivery record |
| `README.md`, `ROADMAP.md`, `PROGRESS.md`, `DECISIONS.md`, `.gitignore` | Project documentation and local data exclusions |

## Tests and reproducibility

- **Phase 1:** Seven parser and integration tests passed. Full rebuilds with four and two workers yielded byte-identical SQLite files. Two separate analysis runs yielded byte-identical tables and figures. Both rendered figures were visually inspected.
- **Phase 2:** Fifteen additional tests passed, covering event ordering, queue behavior, battery and plug capacity, parking constraints, cost and mileage, and same-seed trace replay in separate processes. Five seeded variants across 12 days passed all runtime conservation checks. A second full run reproduced the reference and validation outputs byte-for-byte.
- Test command: `.venv/bin/python -m unittest discover -s tests -v`. See the README for clean reproduction.

## Limitations and unresolved questions

The regulator publishes useful monthly fleet totals and reported ODD coverage, while withholding timestamps, OD, VINs and trip-stage mileage. The baseline is California-wide. The model has no observed UCLA passenger requests, actual road network, fleet geofences, individual charger activity, inventory, or commercial cost data. Quantiles depend on a synthetic deadline, and one-day runs depend on fleet initialization. Validation is internal and comparative rather than field validation. The simulation implements passenger operations. Parcel logistics, advanced repositioning, profitability and AI policies remain out of scope.

## Recommended Phase 3 scope

Replace the geometric travel proxy with a reproducible public road network and estimate the implications of a fixed, transparent repositioning policy. Use controlled demand and explicit quality safeguards, paired comparisons, and sensitivity to charging, staging and demand. Reserve empirical and commercial claims until matching observed inputs can support them.
