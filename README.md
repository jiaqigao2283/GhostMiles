# GhostMiles · Autonomous Mobility Intelligence

GhostMiles investigates autonomous vehicle efficiency, fleet optimization, and passenger-first logistics. Use observed California operating data to measure empty mileage, simulate fleet behavior in West Los Angeles, and test whether idle capacity can serve other demand while maintaining passenger service. Filed empty mileage includes driving required to serve riders.

| Page | Research workflow |
| --- | --- |
| Command Center | Review filed trips, mileage and coverage, the West LA context, and the headline paired research findings. |
| Data Intelligence | Explore monthly and quarterly filings, mileage composition, interactive regression, and period comparisons. |
| Fleet Simulation | Run bounded scenarios on a real street basemap and replay modeled vehicle states and movements. |
| Idle Value Lab | Explore the geographic opportunity map, break-even economics, passenger protection, and strategy comparisons. |

From an initialized checkout, run `.venv/bin/python -m ghostmiles.web` and open [the local application](http://127.0.0.1:8766/). The default experience has four pages. Observed CPUC aggregates and synthetic experiments are labeled separately. [Release notes](docs/V12_RELEASE_NOTES.md) · [Advanced routes and scope](docs/V12_PRODUCT_SCOPE.md) · [Acceptance results](reports/V12_ACCEPTANCE.md)

| Phase | Research and artifacts |
| --- | --- |
| 0 · Data feasibility | [Original feasibility findings](reports/PHASE0_FINDINGS.md), [data dictionary](docs/DATA_DICTIONARY.md), [raw source manifest](data/real/sources.json) |
| 1 · Observed operations | [Findings](reports/PHASE1_FINDINGS.md), [database schema documentation](docs/ANALYTICAL_DATABASE.md), [SQL examples](sql/research.sql), [figures and statistics](reports/phase1/) |
| 2 · Passenger simulation | [Findings](reports/PHASE2_FINDINGS.md), [architecture](docs/SIMULATION_ARCHITECTURE.md), [data and assumptions](docs/SIMULATION_ASSUMPTIONS.md), [validation experiments](reports/phase2/) |

## Reproduce locally

Use Python 3.12. Database and simulation commands use the standard library. The plotting dependencies are optional for data-only reproduction.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-viz.txt
.venv/bin/python scripts/audit_cpuc.py --download
.venv/bin/python -m ghostmiles.ingest
.venv/bin/python -m ghostmiles.analysis
.venv/bin/python -m ghostmiles.simulation configs/west-la.json --output data/derived/baseline.json
.venv/bin/python -m ghostmiles.simulation.experiments
.venv/bin/python -m unittest discover -s tests -v
```

Step 3 restores missing pinned public files and reruns the Phase 0 audit. Downloads total 303,889,058 bytes. Core report CSVs are streamed from their original ZIPs. With sources already installed, `ghostmiles.ingest` can build the database independently of the Phase 0 audit outputs. Use `--workers 1` for lower concurrency or `ghostmiles.analysis --skip-figures` when using only the standard library.

The default database is `data/derived/ghostmiles.sqlite`. Run `sqlite3 data/derived/ghostmiles.sqlite < sql/research.sql` for examples. Raw and generated database files are held locally outside Git. Provenance and reproducible report artifacts are tracked. Simulation requests and traces are synthetic and tagged `simulated`. Real derived tables and the reference JSON use `observed_regulatory_filing`.

[Roadmap](ROADMAP.md) · [Progress](PROGRESS.md) · [Decisions](DECISIONS.md) · [Session report](SESSION_SUMMARY.md)

## Phase 3 · Fleet optimization

The [Phase 3 research report](reports/PHASE3_FINDINGS.md) compares parking, cruising, demand-seeking, greedy balancing and exact min-cost flow against common synthetic demand. See the [scientific audit](reports/PHASE3_AUDIT.md), [road-network documentation](docs/PHASE3_GEOGRAPHY.md), [forecast methodology](docs/PHASE3_DEMAND.md), [flow formulation](docs/PHASE3_OPTIMIZATION.md), and [reproduction instructions](docs/PHASE3_EXPERIMENTS.md). The local road snapshot and cache live under `data/derived/phase3/`. Scientific results are tracked, while elapsed timings are host dependent. [Phase 3 session report](SESSION_SUMMARY_PHASE3.md)

## Phase 4 · Idle Value Engine

IVE integrates sequential parcel custody, probabilistic availability, economic quotes and passenger-first admission into the existing event engine. The paired benchmark measures actual modeled fleet miles and contribution under common synthetic demand, including where delivery adds both. See the [research report](reports/PHASE4_FINDINGS.md), [architecture](docs/IVE_ARCHITECTURE.md), [formulation](docs/IVE_FORMULATION.md), [Idle Value Map](reports/phase4/idle_value_map.csv), [reproduction instructions](docs/PHASE4_REPRODUCTION.md) and [session summary](SESSION_SUMMARY_PHASE4.md).

## Phase 4.5 · IVE 2.0 research hardening

IVE 2.0 adds landmark availability prediction, a bounded six-action controller, explainable decision traces and an external fulfillment sensitivity. The frozen evaluation shows passenger improvements in some conditions alongside higher miles and adverse-condition failures. See the [audit](reports/PHASE45_AUDIT.md), [findings](reports/PHASE45_FINDINGS.md), [reproduction](docs/PHASE45_EXPERIMENTS.md), [validation limits](docs/VALIDATION_AND_LIMITATIONS.md), [learning guide](docs/LEARNING_GUIDE_PHASE45.md) and [session summary](SESSION_SUMMARY_PHASE45.md).

## Phase 5 · Offline research agent

Run `.venv/bin/python -m ghostmiles.agent run 'Compare IVE 1 and IVE 2 under a demand shock'`. The agent plans bounded research, runs existing tools, checks evidence and emits Markdown or JSON. See [findings](reports/PHASE5_FINDINGS.md), [architecture](docs/AGENT_ARCHITECTURE.md), [tool registry](docs/AGENT_TOOL_REGISTRY.md), [reproduction](docs/AGENT_REPRODUCTION.md), [evaluation](docs/AGENT_EVALUATION.md), [learning guide](docs/LEARNING_GUIDE_PHASE5.md), and the [session record](SESSION_SUMMARY_PHASE5.md).

## Phase 6 · Local research terminal

From the GhostMiles directory, run `.venv/bin/python -m ghostmiles.web` and open [127.0.0.1:8766](http://127.0.0.1:8766/). The terminal includes CPUC history, event-ledger fleet playback, Idle Value Lab, Strategy Benchmark, the offline Research Agent, Experiment Studio, and the Research Library. See the [local setup](docs/WEB_REPRODUCTION.md), [API contracts](docs/API_CONTRACTS.md), [Phase 6 findings](reports/PHASE6_FINDINGS.md), and [session summary](SESSION_SUMMARY_PHASE6.md).

## Phase 7 · V1.0 release candidate

The supported release target is the existing local research workspace. Run `.venv/bin/python -m ghostmiles.web` and open [http://127.0.0.1:8766/](http://127.0.0.1:8766/). See the [runbook and release gates](docs/RELEASE_V1.md) and [verification report](reports/PHASE7_FINDINGS.md).
