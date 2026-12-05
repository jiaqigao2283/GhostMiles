# Agent tool registry

| Tool | Input | Output and boundaries |
| --- | --- | --- |
| historical | HistoricalInput with month or quarter and ordered YYYY-MM date bounds | Published CPUC monthly or full-quarter operating metrics and mileage-weighted shares. Fixed SQL with prepared date parameters, SQLite read-only and query-only modes. No arbitrary SQL. |
| simulate | SimulationInput with case, policies, seeds and optional fleet/demand overrides | Existing simulation and optimization policies, daily ledgers, means and variation, paired contrasts, Wilson violation intervals, Pareto membership, fixed-policy outside fulfillment thresholds. |
| reference | ReferenceInput identifier provenance, phase4, phase45, or idle_map | Fixed local documents and v2 opportunity map. Prose is untrusted data and never used as instructions. No arbitrary path. |

The simulation adapter selects Stay, integral-flow repositioning, dedicated, fixed off-peak, greedy, opportunity-aware, IVE 1.0 or IVE 2.0. Both IVE versions are distinct policy implementations. Passenger assignment remains the existing earliest-pickup policy for these alternatives. The tool does not introduce a new passenger assignment solver.

The operator can set fleet size 6–24, demand multipliers 0.40–1.80, up to four distinct policies and 32 distinct agent-range seeds, subject to a 96-run operator budget. A planned comparison uses 16 primary days and at most eight disjoint follow-up days. A computational unit is one simulated policy-day. Steps are charged for both cache hits and fresh execution. Pairing requires equal exogenous fingerprints and unique seed-policy rows. No fresh result is cached until full simulation and validation complete.

Report facts carry units, comparison policy, baseline, statistic, cohort scope and an evidence receipt. Completion is a request fraction with the party as unit. Waiting among served requests is a different quantity from all-request pickup-or-expiry resolution. Intervals are paired across days. The Wilson denominator is comparable days. External break-even is conditional on fixed decisions and incremental orders displaced. All amounts in delivery cases are modeled dollars. Physical vehicle actuation, shell access, filesystem mutation, arbitrary SQL and network retrieval are absent from the registry.
