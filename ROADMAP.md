# GhostMiles roadmap

## Implemented

1. **Phase 0 · Data feasibility.** Pinned a consistent CPUC public Waymo sample, audited the operating disclosures, and identified evidence boundaries for dispatch and delivery.
2. **Phase 1 · Data intelligence.** Built the reproducible source-to-SQLite pipeline, reconciled the independent implementation against the initial audit, analyzed longitudinal operating trends, and exported research figures.
3. **Phase 2 · Passenger simulation.** Implemented reproducible, configurable passenger operations, nearest-pickup dispatch, finite parking and charger resources, and a seeded validation suite.

4. **Phase 3 · Fleet optimization.** Audited the simulator, introduced a West LA road-distance proxy and causal demand forecasts, and evaluated idle strategies with constrained min-cost flow and paired statistical comparisons. [Phase 3 research](reports/PHASE3_FINDINGS.md)

5. **Phase 4 · Idle Value Engine research checkpoint.** Sequential handoff and custody, a causal valuation score, reserve screen, counterfactual fleet accounts and 1,200 experiments. See [findings](reports/PHASE4_FINDINGS.md).

6. **Phase 4.5 · IVE 2.0 research hardening.** Frozen legacy baseline, calibrated residual-idle models, multi-action evaluation and a locked benchmark. Added miles and compound failures prevent calling the full policy an upgrade. [Results](reports/PHASE45_FINDINGS.md)

## Remaining validation

Resolve real one-way and turning rules, curb feasibility, handoff timing and source reuse rights. Extend the counterfactual to outside delivery routes. Validate and simplify the destination positioning surrogate, establish empirical external parcel substitution, and quantify sustained passenger protection with larger independent replication and compatible field data.

## Recommended Phase 5 research scope

Design a replayable, advisory-only policy integration with IVE. Expose immutable inputs, forecast uncertainty and constraint reasons. Compare advice against fixed policy baselines using offline replay and stable service metrics. Keep safety, feasibility and platform actuation outside the advisory layer.

## Phase 5 research integration

The local agent exposes versioned plans, immutable evidence receipts, ordered execution traces, cancellation and validated reports with an offline interpreter. See [Phase 5 findings](reports/PHASE5_FINDINGS.md). The Phase 6 interface reuses those contracts. Remote multi-user operation would require deployment authentication, orchestration and isolation.

## Phase 6 · Local research platform

The local release integrates CPUC history, synthetic event playback, published IVE maps, paired benchmarks, the offline research agent, and job persistence. The next research and engineering work should prioritize contract evolution, independent accessibility checks, cross-browser coverage, and stronger worker recovery before any externally accessible deployment.

## Phase 7 · V1.0 local release candidate

Harden local service boundaries, worker recovery and job monitoring. Verify the core workflows against the pinned analytical, routing and simulation inputs. Keep the release candidate and tag local. V1.1 redesign is deferred.

## V1.1 · Product redesign

An isolated owner-review branch integrates the eight redesigned research pages with the existing services. Keep the V1.0 reference pinned. Resolve remaining items from the design acceptance matrix before merging or preparing public distribution.

## V1.2 · Focused portfolio product

The four primary pages are the local portfolio entry point. Preserve the full application on the eight-page geographic checkpoint. Public publishing follows owner acceptance, rights review, a repository history audit, and a clean-machine installation rehearsal. See [V1.2 product scope](docs/V12_PRODUCT_SCOPE.md).
