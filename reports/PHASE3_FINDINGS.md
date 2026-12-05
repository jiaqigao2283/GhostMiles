# Phase 3 · When should a robotaxi move without a passenger?

## 1. Abstract

We compared idle repositioning policies in a ten-zone West Los Angeles discrete-event model using county street centerlines, synthetic time-varying demand, finite parking and charging, and a shared earliest-pickup dispatcher. The locked evaluation used 2,160 simulations across 15 conditions. At medium demand, the development-selected minimum-cost-flow controller changed empty mileage by **+1.27 miles per evaluation day** versus staying put (95% paired bootstrap interval −3.62 to +6.32). Completion changed by **−0.01 percentage points** (−0.32 to +0.26). In contrast, a lower mileage penalty improved mean time to service or expiry by about 10 seconds while adding 32 empty miles. Results support using Stay as a serious benchmark. They show how a strong surrogate optimizer can deliver a near-zero operational gain under limited lookahead and service constraints.

## 2. Research motivation

Empty miles combine pickup travel with other movement that operators may influence through staging, service area, charging, and assignment. Optimizing one component can increase another. Reducing total empty miles by abandoning more requests is an operational loss that a ratio or mileage objective may obscure. The study asks when acting before the next request improves this trade-off and examines the same exogenous demand under different fleet decisions.

## 3. Related work

Pavone et al. model directional vehicle imbalance in mobility-on-demand and derive empty-vehicle rebalancing flows. Zhang and Pavone formalize the interaction between fleet availability, passenger loss and rebalancing in a queueing framework. Alonso-Mora et al. separate dynamic matching and fleet control within a broader high-capacity shared-ride assignment framework. GhostMiles takes these as established approaches and implements a narrower, zone-scale experiment. It keeps passenger assignment fixed, allows parking and traction constraints, and tests one deterministic integer-flow surrogate under matched simulated demand. This is an application and evaluation, with no claim of algorithmic novelty. [Pavone et al.](https://web.stanford.edu/~pavone/papers/Pavone.Smith.ea.IJRR11.pdf) · [Zhang and Pavone](https://doi.org/10.1177/0278364915581863) · [Alonso-Mora et al.](https://doi.org/10.1073/pnas.1611675114)

## 4. Data sources and limitations

| Class | Source and role |
| --- | --- |
| Observed regulatory | CPUC Waymo deployment aggregates motivate the problem and establish a California-wide P1+P2 share of 44.60%. Missing real OD and time data preclude using filings as local demand, route, or model validation labels. |
| Geographic proxy | The locally pinned CAMS extract contains 16,310 centerlines. Filtering and endpoint joins yield 9,517 graph nodes and 13,147 edges. All ten study anchors connect. Dijkstra road distances are reused across variations. |
| Synthetic | Hourly travel speeds, demand, service windows, battery hardware and energy parameters, parking, costs, and event locations are scenario choices. |

Relative to Phase 2's 1.32× great-circle proxy on the same anchors, the routed distances had a median ratio of 0.936. The largest ratio, 3.135, was UCLA campus to the medical district, where routing and connector choices dominate a short straight-line separation. All driving-direction fields in the subset were null. The graph is bidirectional by assumption and lacks turn restrictions. No empirical traffic, proprietary service boundaries or routes were inferred. The road service is live and has no explicit reuse license in the public item. The snapshotted roads and OD caches remain local. [CPUC archive](https://www.cpuc.ca.gov/regulatory-services/licensing/transportation-licensing-and-analysis-branch/autonomous-vehicle-programs/quarterly-reporting) · [CAMS source](https://services.arcgis.com/RmCCgQtiZLDCtblq/arcgis/rest/services/eGIS_Addressing_ROAD_LINES/FeatureServer/0) · [Geographic documentation](../docs/PHASE3_GEOGRAPHY.md)

## 5. Mathematical problem formulation

At a decision tick, each vehicle can take zero or one admissible relocation arc. Eligibility requires a parked vehicle, a present destination slot, route and deadline feasibility, cap of three road miles, and enough energy to preserve access to the charging depot plus reserve. Origin flow is capped at integral staging surplus, destination flow at reserved parking space and target deficit, and total movement at the epoch budget. Arc cost is a mileage weight times distance plus a penalty for elapsed minutes. Delivering the \(k\)-th vehicle to zone \(z\) earns a diminishing reward based on forecast-relative deficit \(g_z-k+1\). No movement is always feasible.

The integer flow problem optimizes a staging surrogate for the current tick. It sees neither actual future demand nor passengers arriving after the epoch; the cost is not an end-to-end measure of future service. Service-level guardrails are evaluated across paired days, and the formulation documents optional arcs, capacity, objective units, feasibility and complexity. [Complete formulation](../docs/PHASE3_OPTIMIZATION.md)

## 6. Methodology

The audit independently verified the Phase 2 event calendar, terminal accounting and analytical test cases. Because served-only waiting can hide unsuccessful requests, the new analysis measures both waiting within the served cohort and time to pickup or expiry across every offered request. The clock counts the first two hours as warm-up for the main evaluation. Requests and leg departures after that boundary form their respective denominators. Outcomes drain after nominal close. Initialization and late obligations influence the observations, so the no-warm-up scenario is an explicit sensitivity. Legacy Phase 2 results reproduced exactly.

Demand is generated before simulation using gamma-Poisson regimes and synthetic OD marks. A flat historical forecast, shrunken weekday/weekend half-hour profile, and causal recent-arrival adjustment were compared on separate 40/12/16-day fitting, tuning and test splits. Test zone/half-hour MAEs were **1.047, 0.692 and 0.673** requests, respectively. The tuned adjustment gain was 0.35. These differences reflect the synthetic generator. An event overlay was absent from fitting. [Engineering and scientific audit](PHASE3_AUDIT.md) · [Demand and forecast methods](../docs/PHASE3_DEMAND.md)

## 7. Algorithms

- **Stay:** Park until passenger dispatch or an operational move requires leaving.
- **Cruise:** Seeded random draws from legal moves, subject to parking and movement budget.
- **Demand:** Greedily move toward large differences between forecast requests and staged supply.
- **Balance:** Target relative deficits, leave integral supply at origins, and penalize miles.
- **Flow:** Jointly allocate the same idle resource pool with integer minimum-cost flow. The controller uses Bellman–Ford on the residual graph with reverse arcs and optional no-move. The bounded solver falls back to greedy balancing on graph limits or unexpected arithmetic infeasibility. Two coefficients reveal sensitivity.

All policies share nearest-pickup passenger assignment, battery and charging rules, a guard against moving while passenger requests remain queued, and non-preemptive relocation. No oracle is used. [Policy architecture and tests](../docs/PHASE3_OPTIMIZATION.md)

## 8. Experimental design

The benchmark declares 15 cells, 24 independent days per cell and six policies. Conditions include low/medium/high demand, directional peaks, geographic concentration, weekend schedules, sudden events, forecast error, enlarged fleet, battery/charging constraints, hourly-speed reductions, higher operating costs, interval changes and initialization sensitivity. Common random numbers ensure policies in a paired day see the identical request stream, confirmed via SHA-256. Direct routing and fixed traffic profiles eliminate policy-induced traffic feedback. Development used seeds 44000–44007. The final test uses 46000–46023, held apart from forecast and controller development. An earlier pilot yielded duplicate selected/conservative flow coefficients, so the final design retained a distinct alternate and fresh seeds. The 24-day budget provides interpretable Monte Carlo variation while keeping the grid and exact reproducibility check bounded. [Benchmark design](../docs/PHASE3_EXPERIMENTS.md) · [Frozen configuration](../configs/phase3/benchmark.json)

## 9. Results

### Medium demand

| Policy | Empty mi/day | Completion | Δ empty mi vs Stay (95% CI) | Δ completion, pp (95% CI) | Δ resolution, sec (95% CI) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Stay | 747.0 | 80.05% | Reference | Reference | Reference |
| Cruise | 907.7 | 79.60% | +160.7 [145.8, 174.8] | −0.45 [−1.27, +0.38] | −2.82 [−8.38, +3.35] |
| Demand | 882.9 | 80.40% | +135.9 [122.1, 149.9] | +0.35 [−0.52, +1.16] | −8.43 [−14.51, −1.64] |
| Balance | 767.2 | 80.26% | +20.2 [+9.24, +30.65] | +0.21 [−0.47, +0.96] | −6.26 [−9.28, −3.02] |
| Selected Flow (α=2.0) | 748.3 | 80.03% | +1.27 [−3.62, +6.32] | −0.01 [−0.32, +0.26] | −0.60 [−1.53, +0.19] |
| Alternate Flow (α=0.25) | 779.4 | 80.71% | +32.4 [+21.53, +42.71] | +0.67 [−0.18, +1.41] | −10.33 [−14.49, −5.80] |

Apply the following interpretation to the selected intervals. The alternate saves roughly 16.7 pickup miles per day but adds 47.5 discretionary repositioning miles. Mean total mileage increases from 1,808 to 1,848 and model cost from $2,442 to $2,467. Estimated cost per completion is $6.83 under Stay and $6.84 under the alternate. Mean daily served-only P95 stays near 875 seconds out of the 900-second limit under both policies. Conditional P95 barely moves even as whole-cohort resolution shifts. Under Stay roughly 82.0% of morning requests and 57.1% of afternoon requests complete, pooled across days. A directional peak is a material problem even when daily averages look stable. [Medium demand paired estimates](phase3/medium_policy_effects.png) · [All run metrics](phase3/runs.csv)

### Sensitivity and failures

- **Low demand and weekends.** Demand-based movements sometimes bought additional service. At low demand, completion was 89.65% versus 87.57% with Stay, alongside 164 additional empty miles per day. The lower flow penalty improved full-cohort resolution by about 28 seconds with 34 extra empty miles. Unconditional cruising remained expensive.
- **High demand and congestion.** The selected Flow retained near-Stay behavior, while the low-penalty variant spent 29 additional empty miles in high demand for a completion change of +0.19 pp with a nominal interval crossing zero. Under the slower road clock, Stay completed 61.9%, even though it recorded fewer empty miles than in the medium cell. This demonstrates why cross-condition mileage is not a service-adjusted efficiency measure.
- **Event and geographic concentration.** The surprise event dropped Stay completion to 72.19%. The low-penalty variant achieved 72.96% with 35 extra empty miles. The selected Flow recovered no clear benefit. When campus origin weight increased 2.5×, selected Flow drove 2.7 fewer empty miles but completed about 0.22 pp fewer requests. Both findings are conditional on the generated OD and held-fixed forecast.
- **Charging and batteries.** With one charger, Cruise added about 142 empty miles while completion fell from 76.23% to 74.14%. The selected Flow also averaged slightly worse service and higher mileage in that cell. Reducing usable battery capacity did not produce an unambiguous advantage for either Flow policy.
- **Forecast, control frequency, and cost.** A lower-RMSE forecast did not guarantee lower cost or better control. Giving Flow the naive forecast produced +2.29 empty miles and +0.06 pp versus the same Stay baseline, both small point differences. Changing the interval from 30 to 15 minutes increased Cruise mileage from 908 to 1,106 in the medium environment. The expensive-mile variant increased the alternate Flow mean cost premium over Stay from about $25 to $44 without changing dispatch outcomes.
- **Volatility and warm-up.** In the more volatile cell, selected Flow reduced empty miles by 4.68 (95% CI −9.08 to −0.46) but also reduced completion by 0.31 pp (−0.55 to −0.09). Including the initial two hours increased the alternate's medium-demand empty-mile penalty from 32.4 to 39.2 per day. The qualified conclusion about Stay remained unchanged.
- **Daily outliers.** Kept every replication. On seed 46008, low-penalty Flow saved 28.9 net empty miles but completed 343 of 425 requests compared with 371 under Stay. Twenty-three of the 28 lost completions occurred in the afternoon. Shorter pickup mileage largely reflected fewer completions, not a uniformly better service process. On seed 46007, the same policy completed 18 more requests at the cost of 71.5 additional empty miles. The simulation cannot identify the causal effect of particular moves from these paired aggregates alone.

[Empirical frontiers](phase3/service_mileage_frontiers.png) · [Paired estimates and full observed variation](phase3/paired_effects.csv) · [Pareto coordinates](phase3/pareto.csv)

## 10. Statistical analysis

The comparison unit is a simulated day, retaining the paired request stream across alternatives. Differences and SD use complete paired days. Empty-mile SD for the selected Flow medium effect is 12.4 miles and daily differences span −32.8 to +29.0. The low-penalty completion range spans −6.59 to +3.88 pp, substantially larger than its mean gain. Nominal 95% percentile bootstrap intervals resample 24 days with replacement. There are no trip-level independence claims and no multiplicity correction across the exploratory scenario grid. Pareto comparisons use point estimates on completion and empty miles only. For example, Stay dominates selected Flow in the medium cell on sample means. The direction can vary across other cells, without statistical evidence of a robust separation. Practical gains must justify absolute mileage, time and cost changes.

### Computational performance

For the medium cell, the selected flow controller evaluated 807 ticks and took no move at 771 of them. Another 321 ticks were guarded because passenger work remained queued. Across all cells on the local host, median total simulation time was roughly 17 ms for Stay and 22 ms for selected Flow, with median controller time about 1.4 ms per day. In the isolated scale probe, 60 and 240 candidate arcs took about 0.18 and 1.36 ms, while 750 and 2,500 arcs took 11.3 and 41.6 ms with 30 and 40 movement units. A 4,000-arc case skipped the test solver under a 3,000-arc probe cap. This probes computation, not urban-scale service performance or end-to-end production latency. At larger scales the repeated shortest-path passes and candidate construction are scaling concerns. [Run timings](phase3/timings.csv) · [Scaling probe](phase3/scaling.csv)

## 11. Discussion

Stay was the clearest reference when the forecast signal was weak, supply was already relatively well placed, or empty moves were expensive. Forecast-directed staging helped service under some less constrained or concentrated synthetic conditions, generally with a mileage premium. The optimizer often preferred no action, so its small day-level difference partly reflects its conservative configuration. A less conservative configuration exposes the coverage–mileage frontier, rather than solving away the trade-off. Crossing a congestion period or moving before a directional peak can position vehicles conveniently or pull them away from subsequent service. More accurate counts alone will not resolve dispatch bias, parking access, travel restriction, or charging timing.

## 12. Limitations

Ten geographic centroids, one synthetic depot and a fixed-speed clock compress important local structure. CAMS inferred road connectivity excludes turn restrictions and one-ways and can overstate or understate access. Vehicle initialization, end-of-day drain, battery control and non-preemptive idle moves can all affect estimates. Forecasts predict origins, with no passenger destination forecast or joint pickup–reposition decisions in the objective. There is no empirical Los Angeles request sample, staging behavior or cost record. Pointwise bootstrap intervals exclude structural uncertainty and may be optimistic for tail effects. Public source terms and pinning require further work before distributing the geographic input.

## 13. Future work

Validate uncertain local road and pickup assumptions, including the campus–medical route. Evaluate whether better short-run supply forecasts, in-progress preemption or coordinated charging can improve the observed frontier within the same passenger-service constraints. A later Phase 4 can study passenger-first parcel windows only after explicit assumptions about loading, custody, staging, driverless handoff and marginal vehicle costs have been grounded. Preserve shared demand, report passenger and parcel service separately, and account for total rather than only passenger-empty mileage.

## 14. References

1. Pavone, M., Smith, S. L., Frazzoli, E., and Rus, D. (2012). *Robotic load balancing for mobility-on-demand systems*. International Journal of Robotics Research. [Author-hosted paper](https://web.stanford.edu/~pavone/papers/Pavone.Smith.ea.IJRR11.pdf)
2. Zhang, R., and Pavone, M. (2016). *Control of robotic mobility-on-demand systems: A queueing-theoretical perspective*. International Journal of Robotics Research. [Publisher article](https://doi.org/10.1177/0278364915581863)
3. Alonso-Mora, J., Samaranayake, S., Wallar, A., Frazzoli, E., and Rus, D. (2017). *On-demand high-capacity ride-sharing via dynamic trip-vehicle assignment*. PNAS. [Publisher article](https://doi.org/10.1073/pnas.1611675114)
4. California Public Utilities Commission. *Autonomous Vehicle Quarterly Reporting*. [Public release archive](https://www.cpuc.ca.gov/regulatory-services/licensing/transportation-licensing-and-analysis-branch/autonomous-vehicle-programs/quarterly-reporting)
5. Los Angeles County, Countywide Address Management System. *Address Street Lines*. [Public service and metadata](https://services.arcgis.com/RmCCgQtiZLDCtblq/arcgis/rest/services/eGIS_Addressing_ROAD_LINES/FeatureServer/0)
