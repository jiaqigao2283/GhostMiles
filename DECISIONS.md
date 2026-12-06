# GhostMiles decisions

| Phase | Decision | Rationale |
| --- | --- | --- |
| 0 | Use the seven contiguous Waymo CPUC driverless commercial passenger releases from 2025 Q1 through 2026 Q3. | A common reporting template improves comparability. Pilot, drivered and earlier schemas require separate treatment. |
| 0 | Define filed empty mileage as P1 + P2, preserve all disclosure states, and treat the tract table as reported ODD coverage. | P1 and P2 represent different operations. Public tract endpoint counts and detailed trip geography are withheld. |
| 1 | Store exact centimiles and centihours. Materialize field profiles and trip-shard summaries. | Exact filing precision and provenance support cross-table reconciliation with a small local database. |
| 1 | Use descriptive associations and first-difference and coverage-window sensitivity. | The short longitudinal series contains changes in coverage, potential seasonality, common trends, and no credible counterfactual. |
| 2 | Adopt an eight-zone proxy, exogenous synthetic demand, and oldest-feasible nearest-pickup dispatch. | Provides deterministic decisions and test cases under transparent assumptions. |
| 2 | Reserve a parking slot before moving, check traction energy to the depot, and drain the event queue after demand closes. | Exposes capacity interactions and makes mileage, energy and request outcomes fully accountable. |
| 2 | Calibrate occupied length only in one sensitivity variant and isolate historical reference output. | The published passenger aggregates do not identify local OD, road distance, pickup policy, or actual delivery performance. |
| 3 | Use local CAMS street centerlines after public OSM acquisition failed for the requested extract. | Provides a reproducible local distance proxy. Unknown direction and unclear downstream reuse terms limit interpretation and distribution. |
| 3 | Retain shared earliest-pickup dispatch and expose only causal snapshots to idle policies. | Isolates relocation decisions under matched workloads. |
| 3 | Use exact optional integral flow per epoch with explicit conservative feasibility and bounded greedy fallback. | Enables optimization without assuming a global stochastic solution or adding solver dependencies. |
| 3 | Report completion, empty and total miles, and expiry-inclusive resolution jointly. | Lower mileage or a served-only wait improvement can reflect lower service. Replicate and resample at the whole-day level. |
| 3 | Hold out separate forecast and controller evaluation seeds and preserve the negative result. | The selected flow controller offered no clear medium-demand empty-mile reduction. |
| 4 | Use sequential single parcel custody and return undelivered cargo before restoring passenger eligibility. | Separates cargo exposure from passenger pickup and completely empty mileage. |
| 4 | Compare matched fleet-day accounts and retain a fixed whole-day service threshold. | Prevents forecast opportunity charges from being debited again and exposes failures hidden by conditional waits. |
| 4 | Use conditional Kaplan–Meier survival and a separate regional reserve proxy. | An idle vehicle and fleet-wide spare capacity have different meanings. |
| 4 | Keep modeled gross contribution, net mileage and threshold violations separate. | The baseline shows positive contribution, additional travel and occasional passenger degradation. |
| 4.5 | Freeze IVE 1.0 at `phase4-reference-0b3b3ed` and implement v2 in a separate package. | Retains past behavior and separates new policy results from historical reports. |
| 4.5 | Fit capped residual-time landmarks and evaluate a pooled baseline under regime and policy shift. | Aligns prediction with already-idle decision epochs and exposes calibration dependence. |
| 4.5 | Enumerate six action types with physical and risk checks, plus an explicit stay fallback. | Provides inspectable opportunity-cost comparisons while bounding computation. |
| 4.5 | Keep service tolerances fixed and publish a service-equivalent external sensitivity separately. | Simulation-derived profits or fewer miles are not statements about a larger carrier network. |
| 4.5 | Retain the locked full controller even when ablations do better. | Treat negative results as evidence and reserve improvements for a new evaluation design. |
| 5 | A single bounded orchestrator directs fixed research tools. | A typed intent adapter does not acquire tool permissions or write claims. |
| 5 | Use exact compatible computation keys and retain immutable-by-key source/output receipts. | Paraphrases can reuse results while dependency changes invalidate the cache. |
| 5 | Reconstruct all report numerics and recompute statistics from stored cohort rows. | Makes manipulation detectable without asking a language model to judge its own claims. |
| 5 | Follow up only with a predefined separate case and disjoint seeds. | Preserves evidence boundaries and avoids tuning repeatedly against evaluation results. |

## Phase 6 · Same-origin local terminal

Use a dependency-free ES-module client and one loopback Python server while the target remains a single-user research workspace. Share the asset allowlist, scientific tool and registry contracts, and a bounded worker. Retain frozen reports as the source for historical research summaries. Distinguish the simulator's time-stamped ledger from its schematic projection. CAMS road extracts and derived OD files stay local pending clarification of reuse terms.

## Phase 7 · Local release reliability

Keep the existing same-origin architecture and registry. Recover abandoned web jobs by finalizing their status with a trace. Resume by resubmitting the original study, with compatible evidence reuse. Keep independent CLI jobs outside the recovery scan. Separate liveness, readiness and integrity verification. Rebuild the analytical and routing artifacts to separate paths to preserve existing data.

## V1.2 · One research workflow

Default navigation follows the evidence from measurement to simulation and idle-capacity evaluation. Keep advanced URL routes valid. Reuse the published benchmark renderer inside the two Idle Value Lab comparison sections. Keep data exports and evidence tables available alongside the primary visualizations. Continue serving pinned local roads and retain the Phase 7 runtime contract.
