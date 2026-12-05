# IVE 2.0 · Bounded anticipatory optimization

At an epoch the policy observes parked vehicles and ages, staged origin counts, SOC, open offers, curb occupancy, charger state, known request backlog and recent arrivals. Exogenous future arrivals and parcel handoff outcomes are hidden. For vehicle i, action a has an origin o, destination d, estimated duration t, distance m, feasible status, expected immediate fee and operating cost. A stay action keeps all resources available. At most one new optional action is chosen every five minutes, after passenger dispatch. Existing jobs continue. Known waiting passengers veto optional actions.

## Enumerated action space

- Stay is always feasible and worth zero relative to the common current state.
- Forecast relocation considers the two highest forecast-per-parked-vehicle nondepot zones for every parked vehicle.
- Cruise proposes one seeded random destination per vehicle, then faces the same value and risk checks. It is a candidate generator, not an uninformed standalone benchmark.
- Depot return stages at the modeled depot without committing to charge. It shares relocation mechanics and must find a parking slot.
- Delivery examines the first three offers by merchant pickup deadline. It requires curb reservations, capacity, known time windows and reserve for a loaded return and depot reachability.
- Charging reserves access only when a plug is not already accounted for by a charging, queued or en-route vehicle. It requires low enough SOC, modeled energy, road and horizon feasibility. The energy-inventory benefit uses a shadow price. Electricity remains accounted for once in the realized traction ledger.

The enumeration is a bounded rolling-horizon approximation. It does not jointly allocate multiple optional actions, optimize the future charging queue or solve the full stochastic dispatch problem. A physically infeasible candidate is rejected independently of valuation. Staying is the explainable fallback if alternatives fail, tie, or do not beat zero.

## Score

Let H = 1,800 seconds, f = min(1,t/H), and μ_z the forecast number of passenger requests over H. Let n_z be the actual parked fleet count in zone z. For Poisson demand N, the marginal shortage from removing a vehicle at capacity n is P(N ≥ n). Approximate origin passenger opportunity loss by m_p P(Poisson(μ_o × f) ≥ n_o) for returns to the same zone and by m_p P(Poisson(μ_o) ≥ n_o) for moves away. Here m_p is the assumed fare minus five modeled miles of variable cost, floored at zero. The origin loss is a one-ride margin proxy at planning time, not deducted from final receipts.

When d differs from o, approximate destination passenger value by m_p P(Poisson(μ_d × (1−f)) ≥ n_d+1), with no value for periods still occupied by the action. Add a small post-action delivery opportunity proxy from the configured merchant mix, scaled by local staged supply and remaining horizon. This value is signed and used only by the optimizer.

The action score is expected parcel revenue minus expected handling, switch, failure and traction costs, minus origin passenger opportunity, plus destination passenger and delivery positioning value and, for charging, an SOC credit. Delivery cash terms reuse the Phase 4 assumptions but not the old stay-only lost-ride formula. Nonparcel actions must also exceed an anti-churn margin of $1.20. This margin was selected on six development seeds after the unrestricted controller generated excessive repositioning. No held-out results informed the threshold.

## Protection and uncertainty

- Keep at least two vehicles parked after an optional action, or three during the causal demand-shock flag. The flag uses arrivals over the previous 15 minutes versus an unadapted expectation for that time.
- Screen the worst origin shortage proxy over forecast multipliers 0.75, 1.0 and 1.45, with an additional stress multiplier during a detected shock. The cutoff is 0.34. This is not a chance constraint on the full day's observed service.
- For deliveries, require conditional residual idle survival at least 0.24. Probability is averaged using a 75% planning-duration scenario and a 25% seven-minute delay scenario. These weights are engineering settings, not calibrated driverless failure rates.
- Landmark CDFs model residual time through a 40-minute top code from a fixed ten-minute clock, with eligibility requiring 40 minutes of remaining administrative follow-up. Fit uses passenger-only operation and shrinkage across zone, time and elapsed idle age. Test on held-out Stay days, surge days and on the IVE 2.0 policy's own induced parked spells. The latter measure availability under intervention, not latent passenger demand under a counterfactual.

The time-scale, staged-supply, and independent Poisson approximations are simplifications. Congestion and heterogeneous overlapping jobs can change risks even when the local score is small. One action per tick and shortlist size three keep enumeration bounded, roughly linear in parked vehicles times the number of candidate actions. There is no proprietary solver, or scenario tree with future-information access.
