# GhostMiles roadmap

## Implemented

1. **Phase 0 · Data feasibility.** Pinned a consistent CPUC public Waymo sample, audited the operating disclosures, and identified evidence boundaries for dispatch and delivery.
2. **Phase 1 · Data intelligence.** Built the reproducible source-to-SQLite pipeline, reconciled the independent implementation against the initial audit, analyzed longitudinal operating trends, and exported research figures.
3. **Phase 2 · Passenger simulation.** Implemented reproducible, configurable passenger operations, nearest-pickup dispatch, finite parking and charger resources, and a seeded validation suite.

## Recommended Phase 3 research scope

Use the Phase 2 engine to evaluate one transparent passenger repositioning baseline with the same request stream and explicit service-level guardrails. First validate road-distance and travel-time assumptions against public network geometry, then separate calibration from evaluation. Compare empty miles, total miles, service rates and P95 waits across stable and directional demand. Investigate the causes of the observed pickup and P1 gaps before trying multi-objective fleet optimization.

Delivery should follow as a staged research extension. Model passenger-priority time windows, loading and handoff, custody, local staging, off-duty labor, energy, and opportunity cost. Separate genuinely observed delivery inputs from proxy and synthetic ones. Require evidence for claims about actual fleet economics. Full AI dispatch agents and revenue optimization remain future work.
