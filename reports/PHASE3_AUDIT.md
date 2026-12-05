# Phase 3.1 · Independent simulation audit

Audited the clean Phase 2 checkpoint `6f000c7`. Git integrity checks and the prior 22-test suite passed. Reviewed the simulator, assumptions, pinned demand scenarios, filed operations and reference calculations. The Phase 2 reporting artifacts remain frozen.

| Area | Assessment and Phase 3 treatment |
| --- | --- |
| Event ordering | Completion events have priority over simultaneous request arrivals and expirations. Dispatch occurs after the same-second batch. A pickup exactly at the deadline is accepted. This behavior remains tested. |
| Vehicle states | Parking departs release a slot. Nonlocal parking reserves its slot before travel. Occupied vehicles cannot be reassigned and the engine drains all trips before checking terminal vehicle states. |
| Energy and charging | Departure debits traction and preserves a floor. Admission budgets pickup, passenger movement and return to charger. Repeated parking detours may reduce availability. Threshold charging, constant power, no HVAC and an unbounded depot waiting area are model assumptions. A directed network requires directional depot-return checks. |
| Travel | Hourly common speeds integrate across the hour boundary and preserve FIFO for a fixed route. Phase 2 centroid distances are symmetric, and the fixed intrazonal allowance is a proxy. Mileage comparisons must not conflate route realism with policy effects. |
| Request denominator | Completion is per requested party, not per individual passenger. Expiration is a deterministic pickup deadline, not intentional cancellation. No cancellations, pending orders, or unfinished orders remain after draining. |
| Wait selection | Served wait quantiles exclude expired requests. Ranking by this statistic alone can favor configurations that lose service. Phase 3 reports expiration explicitly and adds request resolution time over the full cohort, using time to expiration for unserved requests. This is not a wait estimate for a ride that never occurred. |
| Warm-up and horizon | Campus-weighted initial parking and common starting SOC are transient. Phase 3 supports a pre-observation run, promises made before close are served during drain, and a full-run sensitivity checks the importance of warm-up. Fleet operating hours include drain. Cohort metrics use request arrival and mileage uses leg departure. A crossing leg belongs to the window in which it departs. |
| Forecast leakage | The simulator holds a pre-generated event calendar. Policies must not access the calendar, future arrivals, actual scenario intensities, or held-out days used for evaluation. Use a typed online snapshot and isolate demand RNG from policy RNG. |
| Aggregate calibration | CPUC P1 includes operational movement outside the simulator's scope. California-wide P3 per completion is a reference and cannot identify UCLA demand, local routes or late pickup tolerances. Preserve the observed regulatory and simulated outputs separately. |

The material reporting correction is the addition of denominator-consistent service measures and explicitly bounded measurement. Earlier served-only results were correctly conditional and remain reproducible. Directed reachability and SOC changes are validated with the street routing integration before any policy comparisons.
