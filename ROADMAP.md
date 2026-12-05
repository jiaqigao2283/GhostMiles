# GhostMiles roadmap

## Implemented

1. **Phase 0 · Data feasibility.** Pinned a consistent CPUC public Waymo sample, audited the operating disclosures, and identified evidence boundaries for dispatch and delivery.
2. **Phase 1 · Data intelligence.** Built the reproducible source-to-SQLite pipeline, reconciled the independent implementation against the initial audit, analyzed longitudinal operating trends, and exported research figures.
3. **Phase 2 · Passenger simulation.** Implemented reproducible, configurable passenger operations, nearest-pickup dispatch, finite parking and charger resources, and a seeded validation suite.

4. **Phase 3 · Fleet optimization.** Audited the simulator, introduced a West LA road-distance proxy and causal demand forecasts, and evaluated idle strategies with constrained min-cost flow and paired statistical comparisons. [Phase 3 research](reports/PHASE3_FINDINGS.md)

5. **Phase 4 · Idle Value Engine research checkpoint.** Sequential handoff and custody, a causal valuation score, reserve screen, counterfactual fleet accounts and 1,200 experiments. See [findings](reports/PHASE4_FINDINGS.md).

## Remaining validation

Resolve real one-way and turning rules, curb feasibility, handoff timing and source reuse rights. Extend the counterfactual to outside delivery routes. Estimate the best non-parcel action per vehicle and evaluate event-specific calibration and a separate idle-window guard. Age-dependent survival and sustained passenger protection need larger independent tests and compatible field data.

## Recommended Phase 5 research scope

Design a replayable, advisory-only policy integration with IVE. Expose immutable inputs, forecast uncertainty and constraint reasons. Compare advice against fixed policy baselines using offline replay and stable service metrics. Keep safety, feasibility and platform actuation outside the advisory layer.
