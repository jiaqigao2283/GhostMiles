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
