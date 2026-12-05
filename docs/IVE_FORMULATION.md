# IVE mathematical and economic formulation

## Vehicle availability

Fit right-censored Kaplan–Meier curves to parked spells in independent passenger-only runs. A departure from parking ends the spell, even if the departure is for charging, so the learned event is loss of availability rather than pure passenger assignment. Initial spells before 02:00 are excluded. Spells remaining parked at midnight are right censored. Estimate survival for a further h seconds given age a as S(a+h)/S(a). Pool zone/6-hour onset cells with fewer than 30 spells and shrink supported local probabilities to the pooled estimate using weight n/(n+60). Predictions beyond follow-up support are conservative. Synthetic validation at spell onset uses a 20-minute horizon, reports grouped reliability and mean daily Brier score, and excludes early censoring at that horizon. It does not validate age-conditional predictions at accepted delivery offers.

A vehicle's survival is not fleet spare capacity. The independent protection proxy forecasts expected arrivals μ in the staging zone over estimated mission duration. Let k = max(0, parked or reserved inbound staging count − 1). The screen uses P(Poisson(μ + 0.6√μ) > k), a local shortage proxy under no replenishment. It omits occupied drop-offs, neighboring demand and competition across overlapping assignments. At large μ a conservative risk bound replaces numerically fragile tail calculation. A portfolio-wide chance constraint or probabilistic service guarantee is outside this model.

## Candidate decision and constraints

For each waiting parcel attempt, let x_v be a binary admission choice for a vehicle. Maximize sum(x_v × V_v), allowing all x_v to be zero. Require at most one selected vehicle, one active mission per vehicle, passenger dispatch first, total/candidate curb limits, known time windows with planning allowances, volume limit, and battery budget for pickup, outbound, potential return and depot access plus reserve. In full IVE, preserve at least two parked vehicles after assignment and require modeled local shortage proxy ≤0.68. The engine greedily processes offers by pickup deadline and enforces actual admission for each candidate. It does not solve a joint time-expanded assignment or guarantee later service. Hidden handoff delays can violate the planning allowance.

For a feasible candidate, define p as assumed mission failure probability, R as fee paid on completion, d as planned pickup plus cargo miles, r as cargo return miles, c as nonenergy mileage plus traction electricity per mile, H as the planning handoff labor cost, K as the switch cost, F as failure penalty, E as planned traction kWh, and s as a charging scarcity premium per kWh. Define L = (1−S) × max(0, fare−5c), a proxy for one marginal ride contribution lost during occupancy. P is a modest signed staging credit for moving from current zone to recipient, proportional to the difference in forecast per staged vehicle. The score is

```
V = (1−p)R − [(d + pr)c + H + K + pF + sE + L − (1−p)P]
R_break_even = [(d + pr)c + H + K + pF + sE + L − (1−p)P] / (1−p)
```

The decision is incremental against keeping the vehicle staged, with heuristic charging and positioning shadow prices. It excludes fixed fleet cost shared by the alternatives. It approximates failure outcomes conservatively by adding expected return distance to the full planned route. It does not jointly price the best feasible repositioning or charging action, or infer a causal marginal passenger loss. The optimized passenger-only benchmark supplies a separate day-level alternative. A logged quote and a realized economic result have different meanings.

## Realized accounts

Revenue credits $14 per completed passenger trip and the accepted fee per completed parcel. Subtract fleet-hours, total nonenergy mileage, traction electricity, actual human service seconds, switching, failed mission penalties and any stipulated charge for unmet delivery offers. Delayed curb waiting consumes fleet time. Handling cost applies to the hours of active human service, not the entire vehicle dwell. All coefficients are synthetic. A positive balance is estimated contribution under assumptions, not profit.

Compare against the matched no-delivery day using identical fleet, OD, seeds and costs. The difference in passenger receipts reflects actual modeled completions. Do not subtract forecast L, charging scarcity premium, or forecast positioning credit again. Exogenous delivery demand is common even when delivery is not offered by the operator. No outside delivery carrier is modeled. An unmet-order cost is supported, but set to zero in the bundled experiments.

System miles = passenger-occupied + cargo (including loaded returns) + completely empty. Passenger-empty = cargo + completely empty. Completely empty includes passenger pickup, parcel pickup, repositioning, overflow parking and charger access. Track all categories directly from the leg ledger. Compare absolute total VMT and traction energy, with attribution limited to the level of paired simulations. A realized, fixed-policy break-even fee can be calculated by removing simulated parcel receipts from the difference and dividing remaining cost by delivered parcels. This does not predict the fee at which the controller would admit the same parcels under a changed policy.
