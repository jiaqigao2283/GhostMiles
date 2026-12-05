# GhostMiles Phase 4 · Idle Value Engine session

**Project:** `/Users/jackgao/Desktop/GhostMiles`.
**Date:** December 5, 2026.

## Delivered scope

| Subphase | Delivered and remaining evidence |
| --- | --- |
| 4.1 Literature | Verified comparison matrix for integrated passenger and freight studies, stochastic electric routing, platform economics, MATSim and real Phoenix handoffs. Framed project-specific research questions without an unsupported novelty claim. |
| 4.2 Data and Phase 0–3 audit | Preserved raw sources and earlier findings. Reviewed candidate freight and land-use datasets, documented licensing and ran directional/speed stress. Real one-way rules, traffic and curb access are not resolved. |
| 4.3 Dual purpose | Integrated sequential custody, two service windows, capacity, failed returns, cancellation before admission, parking and battery constraints. Confirmed passenger-only regression. |
| 4.4 Idle prediction | Fit right-censored local/pooled survival curves, validated spell onset on held-out matched and surge days. Decision-age and real-world calibration remain open. |
| 4.5 Idle valuation | Implemented explainable quotes and break-even fees against staying staged, including traction, labor, switching, simulated failure, passenger opportunity and positioning. The best alternative among waiting, relocation and charging is not jointly optimized. |
| 4.6 Counterfactual accounting | Paired mileage, energy, cargo and modeled contribution with the same total fleet resources and demand hashes. Outside carrier mileage and leg-level displacement attribution remain unmodeled. |
| 4.7 Protection | Passenger-first dispatch, fixed global reserve and adaptive regional risk; measured daily and geographic service differences. Threshold failures remain. |
| 4.8 Value map | Versioned 40-row opportunity table with support, conditional residual availability, value, risk, break-even, decision label and clustered uncertainty. Added heatmap, geographic anchors and time profile. |
| 4.9–4.10 Benchmark | Seven main policies, four labeled ablations, 17 conditions and 1,200 runs. Two ablation labels have identical effects by construction. Price sensitivities and a passenger demand bracket are reported. No reliable break-even passenger demand threshold was identified. |
| 4.11 Research package | English findings, architecture, mathematical formulation, evidence audit, complete run tables, exploratory contrasts, reproducible plots and this session record. |

## Actual findings

In the baseline, IVE delivered 13.25 of 47.13 parcel offers per day, incrementally adding $105 modeled contribution, 60.1 total fleet miles, 25.6 completely empty miles and 20.4 traction kWh. Passenger completion changed +0.16 percentage points on average, with nominal interval −0.44 to +0.77. Passenger service exceeded tolerance on 3 of 16 days. Surprise demand and high handoff failure each raised violations to 7 of 16. Greedy served more parcels at a higher mileage cost, with broadly similar modeled contribution. The dedicated comparator delivered most parcels but partitioning vehicles materially reduced passenger service. No environmental or corporate-profit claim follows.

## Technical inventory

- `ghostmiles/ive/{model,valuation,survival,engine}.py` add event custody, empirical predictions, admission and accounting inputs.
- `ghostmiles/ive/{experiment,contrasts,plots}.py` implement the benchmark, comparisons, reproducibility and figures.
- `ghostmiles/simulation/{model,engine,metrics}.py` add parcel leg/state vocabulary while preserving existing event and mileage results.
- `configs/phase4/benchmark.json`, `reports/phase4/` hold the locked design, metrics, validated data identities, availability calibration, versioned CSV output contract and static figures.
- `docs/PHASE4_*.md`, `docs/IVE_*.md`, `reports/PHASE4_FINDINGS.md` and this file contain sources, assumptions, constraints, limitations and result interpretation.
- `tests/test_ive.py` adds independent custody, transition, reserve, causality, data validation and accounting checks.
- `README.md`, `ROADMAP.md`, `PROGRESS.md`, and `DECISIONS.md` link the research and acknowledge pending validation.

## Validation and local checkpoints

- **52 tests passed**, including 38 inherited tests and 14 IVE checks.
- Replayed all 60 Phase 2 experiments and 2,160 Phase 3 scenario runs with identical scientific outputs. Historical source and reports were unchanged.
- Replayed all **1,200 Phase 4** runs. Scientific CSVs, receipt, exploratory contrasts and three figures were byte-identical. Host elapsed timing is outside the bytewise check.
- Independently checked 272 paired scenario/day groups and passenger/parcel conservation, complete mileage decomposition, and financial identities across 1,200 run rows.
- Phase 3 baseline `55a8c10`. Phase 4 implementation checkpoint `e3ed504`. The subsequent research delivery commit contains this summary, final tests and verified reports. No remote was configured or published.

## Recommended Phase 5 research scope

Start with offline advisory policy comparison and deterministic replay of immutable quote inputs, feasible controls, uncertainty, and rejection reasons. Keep actuation and passenger-protection constraints in the engine. Before any field-facing evaluation, validate road directions and turnaround costs, estimate causal short-horizon outside options, and benchmark the staged-vehicle proxy against observed handoffs and origin demand. Phase 5, production frontend, and a complete agent were not started.
