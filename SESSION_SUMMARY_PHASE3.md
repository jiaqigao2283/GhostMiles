# GhostMiles Phase 3 · Session summary

**Project:** `/Users/jackgao/Desktop/GhostMiles`
**Date:** December 5, 2026

## Status by subphase

| Subphase | Status and verification |
| --- | --- |
| 3.1 Engineering and scientific audit | Complete. Verified Phase 2 checkpoint and Git integrity, independently tested terminal accounting, and preserved the older outputs. Introduced cohort and expiry-aware measurement. |
| 3.2 RoadNetwork and geography | Complete at proxy scope. Public OSM queries could not provide the requested extract. Built and validated a persistent local CAMS centerline graph and ten-zone OD cache with explicit errors for isolated anchors. No observed travel speed model or road-rule validation. |
| 3.3 Forecasting | Complete at synthetic scope. Fit historical-average and weekday/weekend time-of-day count models, tuned a causal adjustment and scored untouched days. Modeled separate directional, overdispersed and event scenarios. |
| 3.4 Dispatch and repositioning | Complete. Shared nearest-pickup dispatch for all policies. Five approaches and a distinct flow penalty variant use constraint-checked online snapshots. |
| 3.5 Optimization | Complete. Tested optional integer minimum-cost flow with residual augmentation and bounded greedy fallback. Solver optimizes the epoch surrogate. The benchmark uses a two-axis empirical Pareto comparison. |
| 3.6 Benchmark | Complete. Five active variants plus Stay, across 15 conditions and 24 independent shared-seed days, with uncertainty, paired diagnostics, runtime and scaling results. |
| 3.7 Research delivery | Complete. English report, audit, methods, formulation, two rendered research figures, reproduction instructions and local Git checkpoints. |

## Findings

The selected Flow variant (mileage penalty 2.0) did not improve the main medium-demand comparison in a distinguishable or practically useful way. It averaged +1.27 empty miles/day (95% paired interval −3.62 to +6.32) and −0.01 pp completion (−0.32 to +0.26). The lower penalty variant (0.25) reduced mean time to service or expiry by 10.33 seconds but added 32.44 empty miles/day. Changing to one charger, anticipating demand poorly, or increasing control frequency exposed different trade-offs. On a more volatile set, selected Flow reduced empty mileage while also reducing completion. At the day level some apparent savings coincided with lost afternoon service. All days were kept in the analysis. The algorithms and sensitivity outcomes are synthesized in [Phase 3 findings](reports/PHASE3_FINDINGS.md).

## Code, configuration and artifacts

| Files | Content |
| --- | --- |
| `ghostmiles/phase3/measurement.py`, `reports/PHASE3_AUDIT.md` | Independent audit, observation windows and service measures |
| `ghostmiles/phase3/fetch_roads.py`, `routing.py`, `configs/phase3/west-la.json`, `configs/phase3/roads.overpass` | Local CAMS snapshot, routed distances, ten-zone configuration, and original unsuccessful Overpass query |
| `ghostmiles/phase3/demand.py`, `reports/phase3/forecast.json` | Synthetic generation, online forecast contracts, and held-out comparison |
| `ghostmiles/phase3/policy.py`, `flow.py`, `reposition.py` | Policies A–E, min-cost flow and simulation integration |
| `ghostmiles/simulation/{model,engine,metrics}.py` | Backward-compatible repositioning leg and vehicle state |
| `ghostmiles/phase3/evaluate.py`, `plots.py`, `configs/phase3/benchmark.json` | Locked experiments, performance output and figure reproduction |
| `reports/phase3/` | Road provenance, 2,160 run records, intervals, frontier, timing, scale tests and figures |
| `docs/PHASE3_*.md`, `reports/PHASE3_FINDINGS.md`, `SESSION_SUMMARY_PHASE3.md` | Technical documentation, research paper and session record |
| `tests/test_phase3_*.py` | Regression, conservation, causality, optimization, pairing and feasibility tests |
| `README.md`, `ROADMAP.md`, `PROGRESS.md`, `DECISIONS.md` | Project tracking and reproduction links |

## Tests and reproduction

- All **38 automated tests passed**, including all 22 earlier tests. Phase 2's 60-run outputs matched byte-for-byte after integration. Phase 3 solver checks include exhaustive tiny instances and forced bounded fallback.
- Rebuilding the pinned road OD cache reproduced the same file. A full rerun reproduced run metrics, effects, Pareto results and benchmark receipt **byte-for-byte**. Timing data are intentionally outside the bitwise check. Both figures were visually reviewed.
- The street snapshot and derived OD stay in the local ignored data directory, with fingerprint recorded. A fresh fetch is reproducible as a procedure, but a living county service can yield a different source snapshot.

## Local checkpoints

- `6f000c7` Phase 2 baseline verified before Phase 3.
- `5cd44e8` Phase 3 independent audit and measurement.
- `e4bda72` county street-distance proxy.
- `667eb9b` synthetic demand and causal forecasts.
- `061684a` repositioning engine and exact flow.
- The Phase 3 benchmark and research delivery are the subsequent local commit containing this summary.

## Important limitations and next phase

CAMS is a geographic proxy and its terms need explicit confirmation before including these data in an externally distributed project. It lacks turn and directional information for the acquired segment set. The study has no observed local travel speeds, Waymo service boundaries, West LA passenger OD, actual charger usage, genuine logistics demand or measured costs. Synthetic model accuracy, paired effect intervals, and point-estimate Pareto membership do not transfer to real-world operators. The model does not implement voluntary cancellation, trip pooling, in-progress reposition interruption or congestion feedback. End-of-day drain and starting distribution still matter.

For Phase 4, first validate key travel assumptions, curb access and loading/handling. Implement one bounded passenger-first delivery insertion policy, preserve a comparable passenger-only baseline, and measure passenger waits and expiry, parcel timeliness, and total system mileage. Do not convert simulated efficiency into a profit claim without compatible field data.

No GitHub publication, paid API, Phase 4 implementation, frontend, or autonomous AI agent work occurred during this session.
