# IVE 2.0 architecture

`ghostmiles.ive` remains the original IVE 1.0. The tag `phase4-reference-0b3b3ed` identifies its exact historical implementation and reports. The separate `ghostmiles.ive_v2` package reuses passenger and parcel movement, energy checks, custody states and accounting. It does not change previous simulation class defaults.

| Module | Interface |
| --- | --- |
| `landmarks.py` | Extract residual idle labels from completed replay traces, fit empirical CDFs, compute prediction intervals and calibrate by independent day. |
| `policy.py` | Immutable `Action`, `View`, `PolicyConfig` and `Evaluation`. Score fixed candidates and select the best permitted action. |
| `engine.py` | Add five-minute control events. Forward standard events to the legacy fleet. Construct action candidates from known state, then execute one or stay. |
| `benchmark.py` | Load fixed RoadNetwork and settings, independently generate demand, hash complete exogenous inputs, compare daily metrics and write external boundary sensitivity. |

The gzip JSON Lines trace records one complete held-out base day. It contains schema version, time, forecast by zone, parked supply, shock flag, option feasibility, individual value components, risks, chosen action, and reason. Statically rejected choices are logged where visited in the shortlist. Decisions vetoed by known passenger backlog record the veto and no candidates. The trace excludes unarrived events and hidden parcel draws. It is a research artifact, not a road actuation interface. Validate schema and physics independently before adding downstream agents.

The v2 Idle Value Map aggregates candidate ticks in the first eight locked base days by merchant zone and four-hour block, taking the selected representative within the evaluated shortlist. It distinguishes technical feasibility, admission, signed action value, modeled risk and capped idle survival. Intervals resample day-level means and are conditional on feasible candidates. It is neither a census of merchant demand nor an acceptance heatmap for the whole region. Repeated quotes for one offer can appear at successive ticks.
