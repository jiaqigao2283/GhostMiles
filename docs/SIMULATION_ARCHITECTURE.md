# Simulation architecture

## Entry points

- `python -m ghostmiles.simulation configs/west-la.json` runs one scenario. Use `--seed` to select a new synthetic day, `--output` to write JSON, and `--trace` to include request records, movement legs, and state changes.
- `python -m ghostmiles.simulation.experiments` reads the validation suite and empirical comparison periods from the local analytical database. It emits independently labeled observed and simulated output files. Use `--spec`, `--db`, or `--output` to select alternate inputs or output locations.
- JSON receipts embed the effective scenario, canonical SHA-256 fingerprints of it and the synthetic request stream, the Python version, policy identifier, and output schema version. Reproduce bit-for-bit with the same pinned inputs, repository revision, and Python version.

## Modules and state ownership

| Module | Responsibility |
| --- | --- |
| `config.py` | Parse and validate typed scenario, fleets, battery, costs, geography and demand regimes |
| `model.py` | Domain state objects, spatial proxy, movement ledger and time-dependent travel computation |
| `demand.py` | Generate request arrivals and marks with independent seeded random streams |
| `policy.py` | Rank eligible vehicles without mutating simulation state |
| `engine.py` | Own the event queue, reservation and admission logic, jobs, vehicles, chargers and parking |
| `metrics.py` | Compute service, exposure, energy and cost summaries, with conservation checks |
| `experiments.py` | Compare seeded variants, build an empirical reference, and calibrate one controlled proxy parameter |

Events are ordered by integer second, priority, and insertion sequence. Movement and service completions run first, followed by request arrivals and deadlines. Dispatch runs after all events at that second. A request admitted before its deadline reserves a vehicle and follows a scheduled pickup and drop-off. Events at the pickup deadline count as on time. Requests without an eligible assignment remain in insertion order and expire at their deadlines. A blocked request can be bypassed so a later feasible request is not held behind it.

```mermaid
stateDiagram-v2
    Parked --> ToPickup
    ToPickup --> PickupService
    PickupService --> Occupied
    Occupied --> DropoffService
    DropoffService --> Parked
    DropoffService --> ToParking
    ToParking --> Parked
    DropoffService --> ToCharger
    Parked --> ToCharger
    ToCharger --> ChargerQueue
    ChargerQueue --> Charging
    Charging --> Parked
    Charging --> ToParking
```

Parking slots are occupied by idle parked vehicles or reserved by vehicles already traveling to park. Each vehicle can carry one passenger party subject to seat count. Charger service and waiting occupy distinct states, with first-in-first-out service at a finite number of plugs. End-of-day drains all accepted jobs and resulting repositioning/charge events, plus waiting requests until expiry. Every vehicle ends parked. Energy is reserved before completing an assignment and again when choosing a parking move.

## Extension points

A dispatch policy receives a request and an immutable tuple of eligible vehicle summaries, and returns a vehicle ID or declines. The engine retains hard feasibility checks. Future repositioning can add policy decisions that schedule empty legs through the same event and resource model. Delivery and mixed-purpose studies can extend job and cargo state with explicit priority, time windows, capacity and vehicle compatibility. Profitability experiments can extend the cost and outcome ledger with revenue and externality assumptions. Forecasts and agent decisions can operate through bounded policy interfaces and replayable inputs. This revision implements passenger operations and a nearest-pickup policy.
