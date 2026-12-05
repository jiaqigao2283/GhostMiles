# IVE 2.0 · Can richer idle control improve a passenger-first fleet?

## Abstract

IVE 2.0 compares six optional idle actions and screens them with both empirical vehicle availability and forward-looking zonal reserve estimates. In 1,600 locked synthetic runs, it improved base passenger completion by **0.84 percentage points** versus IVE 1.0 and reduced average time to pickup or expiration by **24.37 seconds**. It added **71.39 mi/day**, completed **3.84 fewer parcels/day**, and showed no clear contribution gain. Both versions breached the primary passenger threshold on **9 of 32** baseline days. Under combined stress, IVE 2.0 breached it on **10 of 32** days versus **1 of 32** for IVE 1.0, with materially lower modeled contribution. Simpler controls remain credible alternatives. The upgraded research instrumentation provides stronger grounds for evaluating and rejecting a policy than for deploying it.

## 1. Reference audit and research design

Freeze tag `phase4-reference-0b3b3ed` preserves the earlier IVE. Two representative prior days, 22 policy-day rows, matched the read-only replay. Independent aggregation of the old baseline recovered +$105.11/day, +60.14 total mi/day, +25.61 completely empty mi/day, +0.159 percentage points completion and 3/16 passenger service threshold breaches. The shock cell had 7/16 breaches.

The old fully empty increase is explained by +31.70 mi/day for parcel pickup against −5.86 passenger pickup miles and −0.24 combined parking/charging miles. Loaded cargo contributed another +35.23 mi/day. A local parked vehicle is unavailable while off serving an accepted parcel, and a demand shock may arrive after the commitment. Paired runs reveal this fleet-wide trade, but a single-leg replacement claim would need a valid per-decision counterfactual. The original claims and data remain frozen. [Independent audit](PHASE45_AUDIT.md)

The new locked experiment has 10 scenarios and 32 independent days per scenario. The base has 14 policies or variants; the nine stresses each have four. Passenger-only Stay and optimized relocation, dedicated, fixed off-peak, greedy, opportunity-aware, legacy risk-aware IVE, and full IVE 2.0 appear in the base. The six v2 ablations remove idle prediction, multi-action choice, capacity screening, stress uncertainty, passenger destination value, or proactive charging. Common random numbers and fingerprints cover complete passenger and parcel realizations within each case and seed. No future realization is consulted in individual decisions. [Frozen design](../configs/phase45/design.json) · [Experiment design and reproduction](../docs/PHASE45_EXPERIMENTS.md)

## 2. Models and evidence boundary

The controller enumerates stay, forecast staging, seeded cruise proposals, delivery, proactive charging and depot return. An engine event admits at most one feasible option at a five-minute tick. Vehicles remain protected by physical curb, custody, SOC and existing passenger rules. The finite-horizon decision score combines expected contribution, marginal modeled passenger loss, forecast-based positioning, a small future parcel credit and an SOC shadow value. It is a one-step surrogate. Location choice and charging can affect future opportunities without an explicit long-horizon trajectory optimizer. A zero-valued stay alternative provides the fallback.

An empirical landmark CDF estimates remaining parked time conditional on zone, six-hour period and current age, with partial pooling. Fit used 14,099 training landmarks. On the eight matched held-out Stay days, 20-minute daily mean Brier was **0.201 vs 0.237** for the pooled baseline. It was **0.212 vs 0.245** in surge and **0.225 vs 0.255** under the policy's own induced parking trajectories. Nominal central 80% intervals covered **90.6–92.0%** and spanned roughly **35–36 minutes** on average for the 40-minute top-coded outcome. This conservative coverage is obtained at the cost of wide intervals. The estimator improves on the simple baseline but has material regime and policy error. Censored future follow-up beyond the administrative cut-off is excluded by design. The target is loss of vehicle availability, not necessarily passenger arrival or on-time parcel completion. [Formulation](../docs/IVE_V2_FORMULATION.md) · [Calibration and model receipt](phase45/receipt.json)

Underlying geography remains the frozen CAMS distance proxy. Directional stress increases asymmetric route distance and slows speeds without reconstructing legal routes. Urban freight and fleet studies establish mechanisms and relevant uncertainties. They do not validate West LA demand, traffic, handoffs, legal curb availability or costs. [Research matrix](../docs/RESEARCH_DIFFERENTIATION.md) · [Validation and sources](../docs/VALIDATION_AND_LIMITATIONS.md)

## 3. Comparison with existing controllers

| Base outcome | Stay | Greedy | IVE 1.0 | IVE 2.0 |
| --- | ---: | ---: | ---: | ---: |
| Passenger completion | 80.5% | 79.4% | 80.0% | 80.8% |
| Completed parcels/day | 0 | 19.84 | 14.16 | 10.31 |
| Fleet VMT/day | 1,765.5 | 1,841.6 | 1,823.6 | 1,894.9 |
| Completely empty mi/day | 732.3 | 762.5 | 757.7 | 821.8 |
| Modeled contribution/day | $2,418 | $2,483 | $2,478 | $2,473 |
| Served-only pickup P95 (seconds) | 873.5 | 874.2 | 871.5 | 868.0 |
| All-request resolution (seconds) | 558.2 | 568.5 | 558.1 | 533.7 |
| Days breaching passenger threshold | 0/32 | 22/32 | 9/32 | 9/32 |

With paired day bootstrap intervals, IVE 2.0 versus IVE 1.0 yielded:

- **+0.84 pp** completion, interval **+0.36 to +1.33**.
- **−24.37 seconds** full-cohort resolution, interval **−30.80 to −19.03**.
- **+71.39 total miles/day**, interval **+56.13 to +85.51**, and **+64.18 completely empty miles/day**, interval **+54.56 to +73.56**.
- **+24.27 traction kWh/day**, interval **+19.08 to +29.07**.
- **−$4.46/day** modeled contribution, interval **−$36.51 to +$30.96**.
- **−3.84 parcels/day**, interval **−4.72 to −2.91**.

Both versions had nine base violations. Their marginal Wilson intervals are 15.6%–45.4%, which does not establish low fleet-wide breach probability or equality of paired risk. The rule flags either lost completion above 1 pp or increased all-request resolution above 30 seconds against Stay. All-request resolution treats expiry explicitly and is not served waiting. Zone effects differ. Pooled base completion at UCLA campus was 63.05% for v2 and 62.31% for Stay, while Westwood/Rancho Park fell from 95.02% to 93.68%. Pooled zone shares weight requested parties and are descriptive. Passenger cancellations are not implemented, while expirations and parcel pre-admission cancellations have separate ledger categories.

No policy dominates every metric. For example, the dedicated fleet completed 26.97 parcels/day but breached the passenger threshold on all base days. IVE 2.0 serves fewer parcels than greedy while providing a better passenger service mix. A completion gain alone does not justify using more mileage when the policy's economic gain and service assurance are weak. [Paired effects](phase45/paired_effects.csv) · [Service uncertainty](phase45/service_risk.csv) · [Pareto table](phase45/pareto.csv)

## 4. Adversarial failures and mechanism checks

IVE 2.0 added mean mileage relative to v1 in every stress, with ten pointwise paired mileage intervals above zero. In combined stress (surge, reduced battery/charger access, slower travel, slow handoffs and a lower fee), it lost **$40.57/day** versus v1 (interval **−$79.31 to −$3.85**), added 49.14 fleet miles/day, and delivered fewer than one parcel/day. There were **10/32** primary breaches for v2 (Wilson 18.0%–48.6%) and **1/32** for v1 (0.6%–15.7%). Loosening the descriptive completion tolerance to 2 pp still produces 4 v2 breaches against zero v1, holding the resolution threshold fixed. The locked threshold was not changed.

Parcel-surge contribution fell $45.60/day relative to v1. Slow roads improved modeled contribution by $47.43/day while adding 68.61 miles/day and serving fewer parcels. The driver is a different mix of passenger and parcel receipts, within a scenario where all modeled paths are slower. Those two directions illustrate why a policy cannot be ranked without choosing the relevant service and resource objectives.

The **no-position** variant is a strong falsification signal. It gained $68.13/day (interval $37.09 to $98.42) and saved 40.76 mi/day (24.00 to 58.58 fewer) relative to full v2 in base. The destination passenger reward may encourage moves that consume travel more often than they create value. Removing multi-action choice saved 55.04 mi/day (40.11 to 70.83 fewer) with no clear contribution effect. Removing proactive charge reduced modeled contribution about $27/day in base but did not fix the mileage cost of relocation. No-protection increased fleet mileage by about 70/day while coincidentally reducing threshold breaches from nine to six in this sample. The local risk proxy cannot certify the daily metric. No variant was promoted against the held-out results. [Paired ablation and cost diagnostics](phase45/diagnostics.csv) · [Scenario effects figure](phase45/paired_tradeoffs.png)

In base overall, v2 took 1,093 forecast relocation, 390 cruise, 234 depot staging, 104 optional charging and 369 parcel admission actions across 32 days. It held position or hit a known passenger backlog guard at most ticks. The base median wall-clock per day run was about 21 ms for Stay, 44 ms for v1 and 75 ms for v2 on the local run. This includes simulation and analysis bookkeeping. More informative profiling will require larger observed workload variation. [Decision trace](phase45/decision_trace.jsonl.gz) · [Timing data](phase45/timings.csv)

## 5. Wider boundary and economics

With untreated outside travel excluded, v2 adds **129.46 mi/day** and **$55.17/day** modeled contribution versus Stay. If every unserved offer is instead covered by an external carrier in both arms, credit IVE for avoiding outside miles and expense only on internally delivered orders; subtract the difference in simulated parcel receipts because equal service earns common receipts in both arms. At **5 mi and $10 per outside order**, the base still adds **77.89 system mi/day** (60.79 to 94.69), with **+$24.23 modeled contribution/day** (−$12.45 to +$61.37). Aggregate break-even values are **12.55 mi** and **$7.65 expense per displaced order**. These are algebraic thresholds under fixed realized decisions, not measured courier costs or evidence the service would reroute a complete external tour. Even at the grid's highest outside mileage assumption of 8 mi the base contrast remains positive. There is no environmental benefit claim.

A fixed scheduled fleet-hour repricing, which removes the cost difference from variable drain hours while preserving physically realized miles and completed outcomes, gives v2 about −$15.74/day versus v1 (interval −$45.97 to +$17.19). The main economic conclusion is not rescued by that terminal cost sensitivity. No causal route-level replacement or demand break-even beyond the tested design is identified. [Outside boundaries](phase45/outside_boundaries.csv) · [Boundary definitions](../docs/VALIDATION_AND_LIMITATIONS.md)

## 6. Reproducibility and disposition

The outcome, probability bins, vehicle and demand assumptions, and allowed controller actions can all be examined from the machine-readable outputs. The updated map reports conditional zone and hour summaries across eight base days, along with the number of technically feasible or risk-admitted ticks. The replay includes a complete scored base-day trace for later offline analysis. Monte Carlo intervals are descriptive and nominal, covering synthetic day variation rather than real traffic, fleet economics or deployment uncertainty.

Retain IVE 2.0 as a validated research and decision-logging implementation. The held-out evidence opposes deploying its full policy as an upgrade over IVE 1.0. Prioritize a quieter positioning surrogate, route-direction and curb validation, and directly calibrated passenger-shortfall control. A later independent evaluation should compare a simpler delivery-only controller and a charging-only extension against the full policy. [Idle Value Map v2](phase45/idle_value_map.csv) · [Risk and calibration figure](phase45/risk_and_calibration.png) · [Learning guide](../docs/LEARNING_GUIDE_PHASE45.md)
