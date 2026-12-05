# GhostMiles Idle Value Engine

## Interfaces and event states

`Offer` carries only what is observable at receipt, including two time windows, volume and a proposed fee. `ServiceDraw` is an exogenous realization of loading, unloading, return, cancellation time and failures. The admission method never reads draws. Passenger arrivals are generated separately. Forecasts ingest observed passenger arrival origins only.

`DualFleet` extends the Phase 3 fleet with a separate parcel backlog and one active parcel per vehicle. After the shared earliest-pickup passenger dispatcher runs, a shared vehicle can accept a parcel if no passenger is pending. Travel to merchant, loading, cargo travel, recipient handoff and failure return are explicit states. Pickup and drop-off windows apply to the completion of human handoff. Failed merchant pickup has no cargo trip. A recipient failure or late recipient handoff returns the goods to the merchant and completes a return handoff before parking or charging. Pre-acceptance cancellation and expiration are distinct. Post-acceptance cancellations are outside the model. A vehicle cannot be simultaneously assigned passengers and parcels.

Cargo volume is limited to 65 L and one parcel. Both curb resources are reserved at admission and released on terminal outcome, including return. Same-zone reservation counts once. These conservative synthetic tokens constrain concurrency and do not indicate legal curb availability. The engine charges traction on every movement. Admission reserves energy for a possible return with cargo and preserves reachability of the depot. Existing charger queues, parking constraints and fleet hours remain authoritative. Arrival events, travel, handoff and queue processing share the clock, with passenger assignment preceding parcel assignment at the same second.

## Implementation map

- `model.py` defines offers, hidden realizations, terminal outcomes and economic inputs.
- `survival.py` extracts historical parked spells, builds right-censored empirical curves and scores decisions on independent days.
- `valuation.py` defines conditional reserve proxies, expected economics and break-even quotes.
- `engine.py` validates offers, chooses admissible vehicles, tracks curb and custody and applies state transitions.
- `experiment.py` isolates demand RNG, defines policies, performs paired accounting and publishes reproducible tables.
- `plots.py` reads published outputs and renders static research figures.

The extension keeps the passenger-only behavior available through existing Phase 2 and Phase 3 commands. No production API or frontend is included.

## Idle Value Map v1

`idle_value_map.csv` has zone, four-hour offer-arrival block and data class. It includes offered, quoted, completed and days supported. The source quote records the best (or selected) vehicle at the first scheduling check with a technically feasible candidate, conditional on the IVE simulation state at that time. Quoted value and risk need not have passed admission. Reported window is the vehicle's restricted mean residual parked time over 60 minutes, numerically integrated at five-minute midpoints. The separate duration field is the estimated mission completion time. Fleet-level information includes eligible idle candidate count, conditional probability and a local reserve-risk proxy. Quotes can use a vehicle staged outside the merchant zone.

The value interval bootstraps daily mean quotes in each cell. Every scenario zone and the four active offer windows appear, including six zones with no synthetic merchants. Empty cells must not be interpreted as zero propensity or surveyed geography. Action codes are `no_synthetic_offers`, `infeasible_in_sample`, `uncertain`, `defer`, `marginal_review`, and `screen_candidate`. They are research screening labels derived from modeled value intervals and risk, not deployment decisions.
