# GhostMiles research report

**Status** completed  
**Provider** offline\_rules\_v1

## Executive summary

No clear overall policy winner on the tested evidence

## Research question

Compare IVE 1 and IVE 2 under a demand shock

## Research plan

Stress passenger and parcel operations during a demand surprise

- Data requirements: CAMS-derived OD proxy, frozen policy and demand settings
- Policies: stay, ive1, ive2
- Primary case: surge
- Independent variables: policy, operating condition
- Stopping rule: Stop after planned cohorts; at most one separately labeled exploratory stress follow-up

## Methodology and assumptions

- Synthetic demand and economic inputs; fixed research presets selected by intent.
- Individual requests are not independent replicates.
- Passenger protection and system-wide environmental performance remain unvalidated.
- identical exogenous request fingerprints
- terminal request, mileage and cash conservation
- paired day-level uncertainty
- explicit scenario and baseline

Primary replications planned: 16 independent synthetic days.
Exploratory follow-up is reported separately and never pooled.

## Quantitative results and statistical uncertainty

| Scope | Policy and baseline | Metric | Statistic | Estimate | Interval | n | Evidence |
| --- | --- | --- | --- | ---: | --- | ---: | --- |
| primary | ive1 | Completed passenger parties divided by offered passenger parties | daily mean | 0.68313559 fraction | — | 16 | E1 |
| primary | ive1 | Fleet distance across all leg purposes | daily mean | 2,092.2811 vehicle mi | — | 16 | E1 |
| primary | ive1 | Modeled completed revenue less fleet and handling costs | daily mean | 3,103.6483 assumed USD | — | 16 | E1 |
| primary | ive1 | Parcels completed by the modeled fleet | daily mean | 12.8125 orders | — | 16 | E1 |
| primary | ive1 | Mean time to passenger pickup or expiry across all offers | daily mean | 618.18807 seconds | — | 16 | E1 |
| primary | ive1 | Distance with no passenger or cargo | daily mean | 865.02637 vehicle mi | — | 16 | E1 |
| primary | ive1 | Battery traction energy, excluding upstream electricity losses | daily mean | 711.37557 kWh | — | 16 | E1 |
| primary | ive1 | Daily P95 pickup time among served requests only | daily mean | 881.41562 seconds | — | 16 | E1 |
| primary | ive1 | Completed passenger parties | daily mean | 408.625 party requests | — | 16 | E1 |
| primary | ive1 | Passenger requests that reached pickup expiry | daily mean | 192 party requests | — | 16 | E1 |
| primary | ive1 | Average pickup time among served requests only | daily mean | 487.7095 seconds | — | 16 | E1 |
| primary | ive2 | Completed passenger parties divided by offered passenger parties | daily mean | 0.6884758 fraction | — | 16 | E1 |
| primary | ive2 | Fleet distance across all leg purposes | daily mean | 2,146.98 vehicle mi | — | 16 | E1 |
| primary | ive2 | Modeled completed revenue less fleet and handling costs | daily mean | 3,092.6537 assumed USD | — | 16 | E1 |
| primary | ive2 | Parcels completed by the modeled fleet | daily mean | 9.1875 orders | — | 16 | E1 |
| primary | ive2 | Mean time to passenger pickup or expiry across all offers | daily mean | 604.54759 seconds | — | 16 | E1 |
| primary | ive2 | Distance with no passenger or cargo | daily mean | 921.64771 vehicle mi | — | 16 | E1 |
| primary | ive2 | Battery traction energy, excluding upstream electricity losses | daily mean | 729.9732 kWh | — | 16 | E1 |
| primary | ive2 | Daily P95 pickup time among served requests only | daily mean | 881.38125 seconds | — | 16 | E1 |
| primary | ive2 | Completed passenger parties | daily mean | 411.25 party requests | — | 16 | E1 |
| primary | ive2 | Passenger requests that reached pickup expiry | daily mean | 189.375 party requests | — | 16 | E1 |
| primary | ive2 | Average pickup time among served requests only | daily mean | 471.67177 seconds | — | 16 | E1 |
| primary | stay | Completed passenger parties divided by offered passenger parties | daily mean | 0.68674073 fraction | — | 16 | E1 |
| primary | stay | Fleet distance across all leg purposes | daily mean | 2,033.2368 vehicle mi | — | 16 | E1 |
| primary | stay | Modeled completed revenue less fleet and handling costs | daily mean | 3,048.1524 assumed USD | — | 16 | E1 |
| primary | stay | Parcels completed by the modeled fleet | daily mean | 0 orders | — | 16 | E1 |
| primary | stay | Mean time to passenger pickup or expiry across all offers | daily mean | 618.24902 seconds | — | 16 | E1 |
| primary | stay | Distance with no passenger or cargo | daily mean | 840.25991 vehicle mi | — | 16 | E1 |
| primary | stay | Battery traction energy, excluding upstream electricity losses | daily mean | 691.3005 kWh | — | 16 | E1 |
| primary | stay | Daily P95 pickup time among served requests only | daily mean | 878.825 seconds | — | 16 | E1 |
| primary | stay | Completed passenger parties | daily mean | 410.625 party requests | — | 16 | E1 |
| primary | stay | Passenger requests that reached pickup expiry | daily mean | 190 party requests | — | 16 | E1 |
| primary | stay | Average pickup time among served requests only | daily mean | 490.44388 seconds | — | 16 | E1 |
| primary | ive1 vs stay | Completed passenger parties divided by offered passenger parties | paired daily mean difference | -0.0036051432 fraction | -0.0106164 to 0.00367181 | 16 | E1 |
| primary | ive1 vs stay | Fleet distance across all leg purposes | paired daily mean difference | 59.044314 vehicle mi | 36.149 to 83.2538 | 16 | E1 |
| primary | ive1 vs stay | Modeled completed revenue less fleet and handling costs | paired daily mean difference | 55.495852 assumed USD | 8.40267 to 103.819 | 16 | E1 |
| primary | ive1 vs stay | Parcels completed by the modeled fleet | paired daily mean difference | 12.8125 orders | 11.25 to 14.625 | 16 | E1 |
| primary | ive1 vs stay | Mean time to passenger pickup or expiry across all offers | paired daily mean difference | -0.060946379 seconds | -3.11093 to 2.77954 | 16 | E1 |
| primary | ive1 vs stay | Distance with no passenger or cargo | paired daily mean difference | 24.766452 vehicle mi | 12.2817 to 37.0555 | 16 | E1 |
| primary | ive1 vs stay | Battery traction energy, excluding upstream electricity losses | paired daily mean difference | 20.075067 kWh | 12.2907 to 28.3063 | 16 | E1 |
| primary | ive1 vs stay | Daily P95 pickup time among served requests only | paired daily mean difference | 2.590625 seconds | -0.6625 to 5.97812 | 16 | E1 |
| primary | ive2 vs stay | Completed passenger parties divided by offered passenger parties | paired daily mean difference | 0.0017350724 fraction | -0.00535524 to 0.00902271 | 16 | E1 |
| primary | ive2 vs stay | Fleet distance across all leg purposes | paired daily mean difference | 113.74324 vehicle mi | 75.0387 to 148.194 | 16 | E1 |
| primary | ive2 vs stay | Modeled completed revenue less fleet and handling costs | paired daily mean difference | 44.501269 assumed USD | -4.94464 to 96.9997 | 16 | E1 |
| primary | ive2 vs stay | Parcels completed by the modeled fleet | paired daily mean difference | 9.1875 orders | 8.0625 to 10.625 | 16 | E1 |
| primary | ive2 vs stay | Mean time to passenger pickup or expiry across all offers | paired daily mean difference | -13.701427 seconds | -18.204 to -9.70802 | 16 | E1 |
| primary | ive2 vs stay | Distance with no passenger or cargo | paired daily mean difference | 81.3878 vehicle mi | 59.3262 to 100.926 | 16 | E1 |
| primary | ive2 vs stay | Battery traction energy, excluding upstream electricity losses | paired daily mean difference | 38.672701 kWh | 25.5132 to 50.386 | 16 | E1 |
| primary | ive2 vs stay | Daily P95 pickup time among served requests only | paired daily mean difference | 2.55625 seconds | -1.42188 to 6.06563 | 16 | E1 |
| primary | ive2 vs ive1 | Completed passenger parties divided by offered passenger parties | paired daily mean difference | 0.0053402156 fraction | -0.00455461 to 0.0156742 | 16 | E1 |
| primary | ive2 vs ive1 | Fleet distance across all leg purposes | paired daily mean difference | 54.698924 vehicle mi | 17.8415 to 90.7429 | 16 | E1 |
| primary | ive2 vs ive1 | Modeled completed revenue less fleet and handling costs | paired daily mean difference | -10.994583 assumed USD | -77.6636 to 58.5855 | 16 | E1 |
| primary | ive2 vs ive1 | Parcels completed by the modeled fleet | paired daily mean difference | -3.625 orders | -4.5625 to -2.75 | 16 | E1 |
| primary | ive2 vs ive1 | Mean time to passenger pickup or expiry across all offers | paired daily mean difference | -13.640481 seconds | -18.4496 to -9.29014 | 16 | E1 |
| primary | ive2 vs ive1 | Distance with no passenger or cargo | paired daily mean difference | 56.621348 vehicle mi | 36.1413 to 77.3158 | 16 | E1 |
| primary | ive2 vs ive1 | Battery traction energy, excluding upstream electricity losses | paired daily mean difference | 18.597634 kWh | 6.06612 to 30.8526 | 16 | E1 |
| primary | ive2 vs ive1 | Daily P95 pickup time among served requests only | paired daily mean difference | -0.034375 seconds | -2.69375 to 2.63125 | 16 | E1 |
| primary | ive1 vs stay | Days above one-pp completion loss or 30-s resolution increase | observed threshold rate | 0.375 fraction of days | 0.184812 to 0.61359 | 16 | E1 |
| primary | ive2 vs stay | Days above one-pp completion loss or 30-s resolution increase | observed threshold rate | 0.25 fraction of days | 0.101821 to 0.494983 | 16 | E1 |
| primary | ive1 vs stay | Fixed-policy fee threshold for external fulfillment | fixed-policy displaced-order threshold | 8.6686164 assumed USD/order | — | — | E1 |
| primary | ive1 vs stay | Fixed-policy distance threshold for outside fulfillment | fixed-policy displaced-order threshold | 4.6083367 vehicle mi/order | — | — | E1 |
| primary | ive2 vs stay | Fixed-policy fee threshold for external fulfillment | fixed-policy displaced-order threshold | 8.1563244 assumed USD/order | — | — | E1 |
| primary | ive2 vs stay | Fixed-policy distance threshold for outside fulfillment | fixed-policy displaced-order threshold | 12.380216 vehicle mi/order | — | — | E1 |
| exploratory_followup | ive1 | Completed passenger parties divided by offered passenger parties | daily mean | 0.77544677 fraction | — | 8 | E2 |
| exploratory_followup | ive1 | Fleet distance across all leg purposes | daily mean | 1,867.2635 vehicle mi | — | 8 | E2 |
| exploratory_followup | ive1 | Modeled completed revenue less fleet and handling costs | daily mean | 2,660.3183 assumed USD | — | 8 | E2 |
| exploratory_followup | ive1 | Parcels completed by the modeled fleet | daily mean | 15.25 orders | — | 8 | E2 |
| exploratory_followup | ive1 | Mean time to passenger pickup or expiry across all offers | daily mean | 570.71949 seconds | — | 8 | E2 |
| exploratory_followup | ive1 | Distance with no passenger or cargo | daily mean | 768.5496 vehicle mi | — | 8 | E2 |
| exploratory_followup | ive1 | Battery traction energy, excluding upstream electricity losses | daily mean | 634.86958 kWh | — | 8 | E2 |
| exploratory_followup | ive1 | Daily P95 pickup time among served requests only | daily mean | 879.79375 seconds | — | 8 | E2 |
| exploratory_followup | ive1 | Completed passenger parties | daily mean | 366.75 party requests | — | 8 | E2 |
| exploratory_followup | ive1 | Passenger requests that reached pickup expiry | daily mean | 108.125 party requests | — | 8 | E2 |
| exploratory_followup | ive1 | Average pickup time among served requests only | daily mean | 475.90005 seconds | — | 8 | E2 |
| exploratory_followup | ive2 | Completed passenger parties divided by offered passenger parties | daily mean | 0.79355398 fraction | — | 8 | E2 |
| exploratory_followup | ive2 | Fleet distance across all leg purposes | daily mean | 1,947.6974 vehicle mi | — | 8 | E2 |
| exploratory_followup | ive2 | Modeled completed revenue less fleet and handling costs | daily mean | 2,681.1124 assumed USD | — | 8 | E2 |
| exploratory_followup | ive2 | Parcels completed by the modeled fleet | daily mean | 10.375 orders | — | 8 | E2 |
| exploratory_followup | ive2 | Mean time to passenger pickup or expiry across all offers | daily mean | 552.11565 seconds | — | 8 | E2 |
| exploratory_followup | ive2 | Distance with no passenger or cargo | daily mean | 834.03994 vehicle mi | — | 8 | E2 |
| exploratory_followup | ive2 | Battery traction energy, excluding upstream electricity losses | daily mean | 662.21712 kWh | — | 8 | E2 |
| exploratory_followup | ive2 | Daily P95 pickup time among served requests only | daily mean | 877.39375 seconds | — | 8 | E2 |
| exploratory_followup | ive2 | Completed passenger parties | daily mean | 374.5 party requests | — | 8 | E2 |
| exploratory_followup | ive2 | Passenger requests that reached pickup expiry | daily mean | 100.375 party requests | — | 8 | E2 |
| exploratory_followup | ive2 | Average pickup time among served requests only | daily mean | 462.28659 seconds | — | 8 | E2 |
| exploratory_followup | stay | Completed passenger parties divided by offered passenger parties | daily mean | 0.78028882 fraction | — | 8 | E2 |
| exploratory_followup | stay | Fleet distance across all leg purposes | daily mean | 1,798.3867 vehicle mi | — | 8 | E2 |
| exploratory_followup | stay | Modeled completed revenue less fleet and handling costs | daily mean | 2,571.7402 assumed USD | — | 8 | E2 |
| exploratory_followup | stay | Parcels completed by the modeled fleet | daily mean | 0 orders | — | 8 | E2 |
| exploratory_followup | stay | Mean time to passenger pickup or expiry across all offers | daily mean | 570.62151 seconds | — | 8 | E2 |
| exploratory_followup | stay | Distance with no passenger or cargo | daily mean | 735.73568 vehicle mi | — | 8 | E2 |
| exploratory_followup | stay | Battery traction energy, excluding upstream electricity losses | daily mean | 611.45149 kWh | — | 8 | E2 |
| exploratory_followup | stay | Daily P95 pickup time among served requests only | daily mean | 879.5125 seconds | — | 8 | E2 |
| exploratory_followup | stay | Completed passenger parties | daily mean | 368.5 party requests | — | 8 | E2 |
| exploratory_followup | stay | Passenger requests that reached pickup expiry | daily mean | 106.375 party requests | — | 8 | E2 |
| exploratory_followup | stay | Average pickup time among served requests only | daily mean | 478.12286 seconds | — | 8 | E2 |
| exploratory_followup | ive1 vs stay | Completed passenger parties divided by offered passenger parties | paired daily mean difference | -0.0048420523 fraction | -0.0124196 to 0.00342153 | 8 | E2 |
| exploratory_followup | ive1 vs stay | Fleet distance across all leg purposes | paired daily mean difference | 68.876749 vehicle mi | 38.9411 to 102.27 | 8 | E2 |
| exploratory_followup | ive1 vs stay | Modeled completed revenue less fleet and handling costs | paired daily mean difference | 88.578145 assumed USD | 45.7529 to 134.154 | 8 | E2 |
| exploratory_followup | ive1 vs stay | Parcels completed by the modeled fleet | paired daily mean difference | 15.25 orders | 12.625 to 17.875 | 8 | E2 |
| exploratory_followup | ive1 vs stay | Mean time to passenger pickup or expiry across all offers | paired daily mean difference | 0.097978199 seconds | -3.03111 to 3.63513 | 8 | E2 |
| exploratory_followup | ive1 vs stay | Distance with no passenger or cargo | paired daily mean difference | 32.813915 vehicle mi | 18.3361 to 50.7487 | 8 | E2 |
| exploratory_followup | ive1 vs stay | Battery traction energy, excluding upstream electricity losses | paired daily mean difference | 23.418095 kWh | 13.24 to 34.7717 | 8 | E2 |
| exploratory_followup | ive1 vs stay | Daily P95 pickup time among served requests only | paired daily mean difference | 0.28125 seconds | -2.5375 to 3.225 | 8 | E2 |
| exploratory_followup | ive2 vs stay | Completed passenger parties divided by offered passenger parties | paired daily mean difference | 0.013265154 fraction | 0.00148501 to 0.0248362 | 8 | E2 |
| exploratory_followup | ive2 vs stay | Fleet distance across all leg purposes | paired daily mean difference | 149.3107 vehicle mi | 118.26 to 178.889 | 8 | E2 |
| exploratory_followup | ive2 vs stay | Modeled completed revenue less fleet and handling costs | paired daily mean difference | 109.37219 assumed USD | 56.6948 to 160.914 | 8 | E2 |
| exploratory_followup | ive2 vs stay | Parcels completed by the modeled fleet | paired daily mean difference | 10.375 orders | 8.75 to 12 | 8 | E2 |
| exploratory_followup | ive2 vs stay | Mean time to passenger pickup or expiry across all offers | paired daily mean difference | -18.505855 seconds | -31.4865 to -5.83981 | 8 | E2 |
| exploratory_followup | ive2 vs stay | Distance with no passenger or cargo | paired daily mean difference | 98.30426 vehicle mi | 82.3359 to 113.729 | 8 | E2 |
| exploratory_followup | ive2 vs stay | Battery traction energy, excluding upstream electricity losses | paired daily mean difference | 50.765636 kWh | 40.2082 to 60.8224 | 8 | E2 |
| exploratory_followup | ive2 vs stay | Daily P95 pickup time among served requests only | paired daily mean difference | -2.11875 seconds | -7.525 to 2.71875 | 8 | E2 |
| exploratory_followup | ive2 vs ive1 | Completed passenger parties divided by offered passenger parties | paired daily mean difference | 0.018107207 fraction | 0.00330553 to 0.0318324 | 8 | E2 |
| exploratory_followup | ive2 vs ive1 | Fleet distance across all leg purposes | paired daily mean difference | 80.433946 vehicle mi | 44.5903 to 109.881 | 8 | E2 |
| exploratory_followup | ive2 vs ive1 | Modeled completed revenue less fleet and handling costs | paired daily mean difference | 20.794049 assumed USD | -46.3147 to 77.2583 | 8 | E2 |
| exploratory_followup | ive2 vs ive1 | Parcels completed by the modeled fleet | paired daily mean difference | -4.875 orders | -7.125 to -2.875 | 8 | E2 |
| exploratory_followup | ive2 vs ive1 | Mean time to passenger pickup or expiry across all offers | paired daily mean difference | -18.603833 seconds | -31.0737 to -7.64803 | 8 | E2 |
| exploratory_followup | ive2 vs ive1 | Distance with no passenger or cargo | paired daily mean difference | 65.490345 vehicle mi | 45.7479 to 81.8884 | 8 | E2 |
| exploratory_followup | ive2 vs ive1 | Battery traction energy, excluding upstream electricity losses | paired daily mean difference | 27.347542 kWh | 15.1607 to 37.3596 | 8 | E2 |
| exploratory_followup | ive2 vs ive1 | Daily P95 pickup time among served requests only | paired daily mean difference | -2.4 seconds | -7.36875 to 2.6625 | 8 | E2 |
| exploratory_followup | ive1 vs stay | Days above one-pp completion loss or 30-s resolution increase | observed threshold rate | 0.375 fraction of days | 0.136844 to 0.694258 | 8 | E2 |
| exploratory_followup | ive2 vs stay | Days above one-pp completion loss or 30-s resolution increase | observed threshold rate | 0.25 fraction of days | 0.0714792 to 0.590725 | 8 | E2 |
| exploratory_followup | ive1 vs stay | Fixed-policy fee threshold for external fulfillment | fixed-policy displaced-order threshold | 7.1915971 assumed USD/order | — | — | E2 |
| exploratory_followup | ive1 vs stay | Fixed-policy distance threshold for outside fulfillment | fixed-policy displaced-order threshold | 4.5165082 vehicle mi/order | — | — | E2 |
| exploratory_followup | ive2 vs stay | Fixed-policy fee threshold for external fulfillment | fixed-policy displaced-order threshold | 2.4581018 assumed USD/order | — | — | E2 |
| exploratory_followup | ive2 vs stay | Fixed-policy distance threshold for outside fulfillment | fixed-policy displaced-order threshold | 14.391392 vehicle mi/order | — | — | E2 |

Intervals are nominal. Paired effects use a percentile bootstrap over independent days. Violation probabilities use Wilson intervals. Break-even values hold policy decisions fixed.

## Operational trade-offs, economics and conditional recommendations

- Compare absolute mileage, service and contribution jointly\.
- Any operating recommendation is conditional on the tested assumptions\.
- The directly paired IVE 2\.0 versus IVE 1\.0 contribution interval includes zero\.
- At least one evaluated policy breached the daily passenger threshold\. Reliable protection is not established\.

## Data sources and evidence references

- **E1** `1e039d983e029d4e2fb4614e318487224ae16b2753aa15dbd909112553a00b0c` (simulate, primary). Case: surge.
  - `configs/phase3/west-la.json` SHA-256 `3dd428188be8861e3d922e0ffd34959907b8408eb87b5eb148d0280b1c7b4711`
  - `configs/phase4/benchmark.json` SHA-256 `9440c0926ef2ab789f8ba7eb9b622b728e50b9f71351cbf640af8d26286122c7`
  - `configs/phase45/design.json` SHA-256 `7d4d4d26c44e22cf16343abec5bc780e23271d5c9f4c70a4fedf39e93eaf9240`
  - `data/derived/phase3/od-miles.json` SHA-256 `18e59c5d0b79dbc07ef5e4172600e0b2495fd0531a6219da80d3b3a42f466a26`
- **E2** `0aed6290b261c3f8e893885e821bfd1f4bc14eb45bd3421e96279296515caed1` (simulate, exploratory_followup). Case: base.
  - `configs/phase3/west-la.json` SHA-256 `3dd428188be8861e3d922e0ffd34959907b8408eb87b5eb148d0280b1c7b4711`
  - `configs/phase4/benchmark.json` SHA-256 `9440c0926ef2ab789f8ba7eb9b622b728e50b9f71351cbf640af8d26286122c7`
  - `configs/phase45/design.json` SHA-256 `7d4d4d26c44e22cf16343abec5bc780e23271d5c9f4c70a4fedf39e93eaf9240`
  - `data/derived/phase3/od-miles.json` SHA-256 `18e59c5d0b79dbc07ef5e4172600e0b2495fd0531a6219da80d3b3a42f466a26`

## Limitations and reproduction

Synthetic results are conditional on demand, road and economic proxies. They are not actual Waymo dispatch or emissions results. Historical CPUC observations are descriptive. See the JSON report for complete evidence fingerprints.
Run the same research question with the pinned repository, local data and interpreter. The agent reuses compatible evidence from the registry, or runs the bounded experiment again.
