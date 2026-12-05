# GhostMiles research report

**Status** completed  
**Provider** offline\_rules\_v1

## Executive summary

One synthetic day; comparative evidence is insufficient

## Research question

Run a single IVE 2 simulation

## Research plan

Describe one synthetic reference day

- Data requirements: CAMS-derived OD proxy, frozen policy and demand settings
- Policies: ive2
- Primary case: base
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

Primary replications planned: 1 independent synthetic days.
Exploratory follow-up is reported separately and never pooled.

## Quantitative results and statistical uncertainty

| Scope | Policy and baseline | Metric | Statistic | Estimate | Interval | n | Evidence |
| --- | --- | --- | --- | ---: | --- | ---: | --- |
| primary | ive2 | Completed passenger parties divided by offered passenger parties | daily mean | 0.83544304 fraction | — | 1 | E1 |
| primary | ive2 | Fleet distance across all leg purposes | daily mean | 1,767.1828 vehicle mi | — | 1 | E1 |
| primary | ive2 | Modeled completed revenue less fleet and handling costs | daily mean | 2,160.7967 assumed USD | — | 1 | E1 |
| primary | ive2 | Parcels completed by the modeled fleet | daily mean | 11 orders | — | 1 | E1 |
| primary | ive2 | Mean time to passenger pickup or expiry across all offers | daily mean | 520.67089 seconds | — | 1 | E1 |
| primary | ive2 | Distance with no passenger or cargo | daily mean | 769.0633 vehicle mi | — | 1 | E1 |
| primary | ive2 | Battery traction energy, excluding upstream electricity losses | daily mean | 600.84214 kWh | — | 1 | E1 |
| primary | ive2 | Daily P95 pickup time among served requests only | daily mean | 873.55 seconds | — | 1 | E1 |
| primary | ive2 | Completed passenger parties | daily mean | 330 party requests | — | 1 | E1 |
| primary | ive2 | Passenger requests that reached pickup expiry | daily mean | 65 party requests | — | 1 | E1 |
| primary | ive2 | Average pickup time among served requests only | daily mean | 445.95455 seconds | — | 1 | E1 |

Intervals are nominal. Paired effects use a percentile bootstrap over independent days. Violation probabilities use Wilson intervals. Break-even values hold policy decisions fixed.

## Operational trade-offs, economics and conditional recommendations

- Use paired independent days before comparing policies\.

## Data sources and evidence references

- **E1** `15910d6dae2eab3631aa85aab9e556abc660caab942943d8977ac1df1d9a41cc` (simulate, primary). Case: base.
  - `configs/phase3/west-la.json` SHA-256 `3dd428188be8861e3d922e0ffd34959907b8408eb87b5eb148d0280b1c7b4711`
  - `configs/phase4/benchmark.json` SHA-256 `9440c0926ef2ab789f8ba7eb9b622b728e50b9f71351cbf640af8d26286122c7`
  - `configs/phase45/design.json` SHA-256 `7d4d4d26c44e22cf16343abec5bc780e23271d5c9f4c70a4fedf39e93eaf9240`
  - `data/derived/phase3/od-miles.json` SHA-256 `18e59c5d0b79dbc07ef5e4172600e0b2495fd0531a6219da80d3b3a42f466a26`

## Limitations and reproduction

Synthetic results are conditional on demand, road and economic proxies. They are not actual Waymo dispatch or emissions results. Historical CPUC observations are descriptive. See the JSON report for complete evidence fingerprints.
Run the same research question with the pinned repository, local data and interpreter. The agent reuses compatible evidence from the registry, or runs the bounded experiment again.
