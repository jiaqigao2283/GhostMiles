# GhostMiles Idle Value Engine · Sequential passenger-first logistics

## 1. Abstract

A parcel can turn idle vehicle time into contribution without reducing travel. We tested that distinction in 1,200 paired synthetic West Los Angeles fleet runs. At baseline demand, the risk-screened IVE delivered 13.25 of 47.13 offered parcels per day and increased modeled contribution by **$105/day** (nominal paired 95% interval $65 to $147) versus passenger-only Stay. Total mileage increased **60.1 mi/day** (41.8 to 79.4), completely empty mileage increased **25.6 mi/day** (16.0 to 36.9), and traction increased 20.4 kWh/day. A mean passenger completion difference near zero coexisted with a service threshold violation on 3 of 16 days. These results support further research on selective admission, while leaving real service and environmental claims unvalidated.

## 2. Motivation

Passenger-empty travel labels a vehicle by cabin occupancy. A van carrying a parcel can still be passenger-empty. The relevant questions are whether the fleet incurs extra travel relative to a feasible no-delivery day, what service is displaced, and whether modeled incremental receipts cover the extra resources.

## 3. Literature review

The Share-a-Ride Problem extends pickup-and-delivery routing to heterogeneous passengers and parcels. Liu and Li model the economics of flexible parcel offers during idle ride-sourcing periods, Gao et al. incorporate electric vehicles and customer priorities under stochastic arrivals, and Meinhardt et al. study autonomous passenger-first freight integration with MATSim. Munich ride-parcel pooling work examines simultaneous route insertion. These studies establish the concepts, with different routing, party compatibility and market information assumptions. Industry announcements document real trunk-based handoff, which still requires people at the merchant and recipient. [Verified related-work comparison](../docs/PHASE4_RELATED_WORK.md)

## 4. Research gap and proposed contributions

GhostMiles applies established methods to a narrower question. It combines conditional vehicle availability, zonal passenger capacity screening, explicit cargo custody and paired no-delivery mileage accounting in a compact simulator. The research package links a decision-time valuation to realized service and mileage outcomes without using realized outcomes in admission. The Idle Value Map exposes the uncertainty and sample support of those quotes. The project makes no priority or novelty claim for integrated passenger-parcel operation itself.

## 5. Mathematical formulation

Vehicles with valid curb, routing, volume, deadline and traction feasibility compete for an optional one-vehicle assignment. Compare success-weighted parcel receipts with direct traction/vehicle and handling costs, a failure penalty, an assumed charging shadow charge, prospectively lost passenger contribution and a staging value adjustment. The risk-aware policy screens the maximum positive offer score against a parked reserve floor and a zonal shortage proxy. Quotes use a transparent stay-available reference. A joint optimization among delivery, relocation and early charging is not identified by the available model. [Equation, constraints and accounting](../docs/IVE_FORMULATION.md)

## 6. Idle Value Engine architecture

Passenger dispatch runs first every event batch. Parcel acceptance reserves synthetic merchant and recipient curb capacity and one vehicle. Pickup travel, loading, cargo travel, unloading, returns, parking and charging are explicit. Vehicles carry one parcel up to 65 L and do not carry passengers simultaneously. A failed or late recipient handoff triggers a loaded return. A canceled offer that has not yet been accepted is distinct from expiry or physical mission failure. [State model and output interfaces](../docs/IVE_ARCHITECTURE.md)

## 7. Data and assumptions

Road topology is the Phase 3 pinned CAMS centerline proxy. Its known direction and turn limitations remain. One sensitivity uses asymmetric distance inflation and a slower clock to expose dependence on road assumptions. Passenger demand, parcel offers, loading and unloading, direct costs, $14 completed-passenger revenue and parcel fees are synthetic. CPUC aggregates provide passenger mileage context. Waymo's Phoenix delivery announcements provide handoff context. No CPUC, Waymo, UCLA, DoorDash, Amazon or municipal data are used as observed local parcel or passenger arrival targets. FAF and zoning are plausible scope or land-use proxies, while the Amazon research data are human courier tours with a noncommercial license. [Source and compatibility audit](../docs/PHASE4_DATA_AUDIT.md)

## 8. Algorithm design

The availability model fitted 6,807 parked spells across 24 independent passenger-only synthetic days, with 31 supported local curves. The conditional residual probability accounts for the elapsed idle time. Validation on eight independent matched days used a 20-minute prediction horizon and produced mean daily Brier score 0.172. Under a separate event/surge variant on the same held-out seeds the score was 0.155. The lower raw Brier under surge does not establish better calibration. In the forecast bin around 0.31 under surge, only 0.22 of spells remained idle 20 minutes. At about 0.61 in the matched high-probability bin, observed frequency was 0.81 on only 32 spells. Deployment requires decision-age, baseline and out-of-domain calibration.

The full policy reserves at least two parked vehicles after admission. For the candidate vehicle's zone it also screens a conservative Poisson-tail approximation with a forecast inflation term. Neither calculation observes future demand. The uncertainty ablation removes the inflation term. The fixed-reserve ablation retains the global reserve and removes the regional dynamic screen. [Availability validation and run receipt](phase4/receipt.json)

## 9. Experimental methodology

The 17 scenario cells use 16 evaluation seeds, 55000–55015. The baseline includes 11 policies, comprising seven benchmark policies and four ablations. Sensitivities compare Stay, dedicated, greedy and IVE. Each pair uses exactly the same passengers, offers and hidden parcel service draws. Passenger forecast fitting uses the Phase 3 splits, availability training uses seeds 52000–52023, and availability validation uses 53000–53007. Test-day pairs are the inference unit. Intervals use 1,500 resamples of daily differences and are nominal and unadjusted. Samples are bounded for sensitivity exploration. They do not establish tight tail-risk guarantees.

Passenger service thresholds were fixed before the final experiments at a loss greater than 1 percentage point in completion or an increase greater than 30 seconds in all-request mean time to pickup or expiration. The thresholds are an explicit engineering screen, not externally validated service standards. Passenger-only baselines carry the same unserved demand obligation in the tables, and the dedicated fleet partitions the same total vehicle budget, allocating two vehicles to parcel operations. Unserved requests are reported. No outside carrier moves are included. Full-day measurements include early operation and drain. [Frozen benchmark](../configs/phase4/benchmark.json) · [Paired run metrics](phase4/runs.csv)

## 10. Counterfactual analysis

| Baseline policy | Passenger completion | Parcels delivered/day | Δ total mi/day vs Stay | Δ modeled contribution/day | Days crossing passenger threshold |
| --- | ---: | ---: | ---: | ---: | ---: |
| Passenger-only Stay | 79.2% | 0.00 | 0.0 | $0 | 0/16 |
| Passenger-only optimized reposition | 79.1% | 0.00 | −7.0 | +$6 | 1/16 |
| Dedicated | 74.6% | 27.31 | +64.1 | −$99 | 16/16 |
| Fixed off-peak | 78.5% | 17.06 | +78.7 | +$70 | 7/16 |
| Greedy | 78.5% | 21.13 | +98.5 | +$104 | 5/16 |
| Opportunity cost | 79.2% | 14.06 | +65.1 | +$102 | 6/16 |
| Risk-aware IVE | 79.4% | 13.25 | +60.1 | +$105 | 3/16 |

IVE reduced mean passenger pickup mileage from 733.15 to 727.30, added 31.70 parcel pickup miles and 35.23 cargo miles including loaded returns. Average discretionary repositioning in the optimized passenger-only arm was just 1.20 miles. IVE still added **67.10 system miles/day** to that arm in an exploratory direct paired comparison. The test cannot establish that a particular loaded leg replaced a particular planned empty leg. Even with the same exogenous cohorts, choices, parking, charging and subsequent routes diverge. Report the whole-fleet paired net difference. There is no basis for an environmental savings claim. [Mileage and uncertainty](phase4/paired_effects.csv)

## 11. Economic feasibility

IVE and greedy gave nearly equal average modeled contribution. The exploratory direct difference was +$1.01 with interval −$33.68 to +$37.70. IVE drove 38.37 fewer miles/day (−55.19 to −24.21), and raised completion by 0.85 percentage points (+0.29 to +1.40) relative to greedy, while serving fewer parcels. It therefore buys a different service mix. Dedicated delivery covers more parcel demand but loses more passenger contribution at this resource budget.

The mean of baseline IVE daily fixed-policy break-even fees was $5.20 per completed parcel. This takes realized ledgers, removes parcel receipts, and keeps observed operations fixed. Cutting the quoted fee to $7 actually changed behavior to 1.06 parcels/day and a noisy +$18 contribution difference. Raising the fee to $19 increased modeled contribution to +$192, mileage to +89.9 and threshold violations to 6/16. Quote break-even, fixed-policy break-even and a behavioral price-response curve are distinct. The passenger intensity sweep at 0.68×, 1× and 1.30× gives +$98, +$105 and +$59, respectively. It does not locate a reliable break-even passenger intensity or support extrapolation beyond that bracket.

[Economics and service trade-offs](phase4/economic_tradeoffs.png) · [Exploratory direct contrasts](phase4/exploratory_contrasts.csv)

## 12. Passenger service protection

Base IVE passenger completion changed by +0.16 pp versus Stay, with an interval of −0.44 to +0.77 pp. Served-only mean wait changed from 476.5 to 474.5 seconds, and daily served-only P95 from 874.5 to 877.0 seconds. Mean resolution across all offers fell 2.1 seconds. Completion and threshold violations matter because served-only wait excludes expiry. The passenger simulator does not model voluntary cancellation. Parcel pre-admission cancellations are recorded separately.

The threshold failed on three base days, seven unexpected-demand days (7/16), and seven high-failure days. The predicted risk score is not calibrated to those day-level outcomes. Pooled base completion at campus fell about 0.32 pp and at Sawtelle 0.61 pp while Brentwood increased about 1.40 pp. Unequal zone supports and 16 shared days make these descriptive comparisons. No spatial service protection guarantee is supported. [Zone-level service counts](phase4/service_by_zone.csv)

## 13. Sensitivity and uncertainty analysis

| Scenario (IVE) | Additional modeled contribution/day | Additional system miles/day | Passenger threshold failures |
| --- | ---: | ---: | ---: |
| Lower passenger intensity | $98 | 87.5 | 4/16 |
| Higher passenger intensity | $59 | 48.7 | 2/16 |
| 70% more parcel offers | $105 | 88.6 | 5/16 |
| Smaller fleet | $37 | 40.2 | 4/16 |
| Larger fleet | $129 | 104.5 | 4/16 |
| Unexpected event and concentrated origins | $37 | 49.4 | 7/16 |
| Long parcel OD | $64 | 61.5 | 5/16 |
| Slow human handoff | $31 | 21.8 | 3/16 |
| High stop-failure probability | $30 | 48.0 | 7/16 |
| Higher operating and energy costs | $67 | 33.6 | 2/16 |
| Naive passenger forecast | $102 | 67.0 | 6/16 |
| Lower battery capacity and one charger | $50 | 43.5 | 3/16 |
| Stricter local modeled risk cutoff | $86 | 46.4 | 5/16 |
| Directional distance and speed stress | $43 | 47.8 | 2/16 |

The outcome interval crossed zero for contribution under the surprise and high-failure settings. A stricter local score cutoff reduced mean mileage but did not reduce daily threshold failures in this sample. This suggests the zone proxy and day-level service criteria capture different risks. Scenario-specific runs averaged around 37, 51 and 61 ms per day at 9, 12 and 24 vehicles. Quote counts depend on backlog and early cancellation and are not monotone in fleet size. The event-level candidate sweep grows with parked fleet size and waiting parcel backlog. These measurements are useful for small simulations and do not establish production scalability.

The zone/hour interface includes 40 rows, 16 with synthetic offers and 24 with no generated merchant orders. Across the 754 base offers, 404 received a feasible quote. Three cells passed the screening label, three were marginal, four uncertain and six deferred. The best late-hour mean quote in Westwood Village was about +$3.3. This is selection-conditioned, with synthetic demand ending at 22:00 inside the final four-hour bin. [Machine-readable Idle Value Map](phase4/idle_value_map.csv) · [Heatmap and geography](phase4/idle_value_map.png) · [Time profile](phase4/idle_opportunity_profile.png)

## 14. Ablation studies

Removing opportunity cost or forcing idle survival to one gave identical output by construction: survival enters only through the lost-passenger term. These are two labels for one effective intervention under this formulation and do not isolate separate causal contributions. They accepted 19.31 deliveries/day instead of 13.25, increased mileage by 80.55 vs 60.14 relative to Stay, and crossed service thresholds on six days instead of three. Removing dynamic capacity screening (while keeping the fixed reserve) produced +68.49 miles and four violations. Turning off forecast uncertainty inflation produced +65.94 miles and four violations. The contribution intervals for comparisons against those latter two ablations overlap zero. These results motivate a future structural idle-window constraint distinct from the economic valuation channel. [Ablation rows](phase4/runs.csv)

## 15. Negative findings

Base IVE increased both kinds of empty exposure. On seed 55004 it decreased contribution by $26.73 despite completing 10 parcels, and on other days it made much larger modeled gains. Pickup mileage alone can mask lost service. Low price and physical failure erode viability. Initial curb assumptions and early claim on two zones are deliberately conservative and may suppress deliveries that another dispatch design could complete. No evidence from these runs establishes reliably protected passengers or a universally advantageous policy.

## 16. Limitations

All demand and commercial inputs are synthetic. No traffic or legal curb validation, causal trip-level replacement analysis, independent arrival-time real-world survival validation, environmental lifecycle accounting, or modeled outside delivery routes are available. Patient-time and parcel failures do not capture real customer response or redelivery. The model uses single-unit sequential jobs and no future-aware fleet-wide alternative search. Holding endpoint curb capacity from admission is stronger than a time-slot reservation. Data reuse terms for CAMS remain open.

## 17. Conclusion

A guarded shared fleet can produce plausible modeled contribution while increasing travel and sometimes degrading passenger service. The framework separates those outcomes and creates an auditable basis for deciding whether more realistic geographic, demand and commercial inputs justify pursuing the concept. Prioritize externally checked routes, benchmarked handoff distributions, and a policy-level counterfactual that includes the displaced external fleet. For an eventual Phase 5 agent, retain the same feasibility checks and require deterministic replay of every decision.

## 18. Verified references

- Liu, Y. and Li, S. (2025). *Piggyback on Idle Ride-Sourcing Drivers for Integrated On-Demand and Flexible Intracity Parcel Delivery Services.* [Transportation Science](https://pubsonline.informs.org/doi/10.1287/trsc.2024.0601)
- *Integrating parcel deliveries into a ride-pooling service—An agent-based simulation study* (2023). [Transportation Research Part A, 169, 103580](https://www.sciencedirect.com/science/article/pii/S0965856422003317)
- Meinhardt, S., Schlenther, T., Martins-Turner, K. and Maciejewski, M. (2022). *Simulation of On-Demand Vehicles that Serve both Person and Freight Transport.* [Procedia Computer Science](https://www.sciencedirect.com/science/article/pii/S1877050922004665)
- Gao, Y., Zhang, S., Zhang, Z. and Zhao, Q. (2024). *The stochastic share-a-ride problem with electric vehicles and customer priorities.* [Computers & Operations Research](https://doi.org/10.1016/j.cor.2024.106550)
- Li et al. (2014). *The share-a-ride problem: People and parcels sharing taxis.* [European Journal of Operational Research](https://doi.org/10.1016/j.ejor.2014.03.003)
- Merchán et al. (2022). *2021 Amazon Last Mile Routing Research Challenge: Data Set.* [Transportation Science](https://pubsonline.informs.org/doi/10.1287/trsc.2022.1173)
- Waymo (2025). [Delivery live on DoorDash in Phoenix](https://waymo.com/blog/shorts/waymo-delivery-is-live-on-doordash-in-phoenix/)
