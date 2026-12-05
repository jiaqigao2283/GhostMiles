# GhostMiles roadmap

## Implemented

1. **Phase 0 · Data feasibility.** Pinned a consistent CPUC public Waymo sample, audited the operating disclosures, and identified evidence boundaries for dispatch and delivery.
2. **Phase 1 · Data intelligence.** Built the reproducible source-to-SQLite pipeline, reconciled the independent implementation against the initial audit, analyzed longitudinal operating trends, and exported research figures.
3. **Phase 2 · Passenger simulation.** Implemented reproducible, configurable passenger operations, nearest-pickup dispatch, finite parking and charger resources, and a seeded validation suite.

4. **Phase 3 · Fleet optimization.** Audited the simulator, introduced a West LA road-distance proxy and causal demand forecasts, and evaluated idle strategies with constrained min-cost flow and paired statistical comparisons. [Phase 3 research](reports/PHASE3_FINDINGS.md)

## Recommended Phase 4 research scope

Verify public road dataset reuse terms and resolve key local route and curb-access uncertainties. Evaluate dual-purpose operations with one transparent parcel-insertion policy and strict passenger-priority service criteria. Model pickup, delivery, handoff, capacity, safe compartment use and failed stops. Report parcel performance and passenger service separately, and count additional passenger-empty and fully empty mileage alongside net system mileage. Use independent held-out scenarios and develop observability for mission switching before operational or economic claims.

## Later

Use deterministic policy contracts and logged decision inputs as the starting point for accountable AI decision support in Phase 5. Full AI dispatch and generalized revenue optimization remain future work.
