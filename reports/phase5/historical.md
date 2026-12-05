# GhostMiles research report

**Status** completed  
**Provider** offline\_rules\_v1

## Executive summary

Descriptive regulatory findings

## Research question

Summarize CPUC monthly empty mileage

## Research plan

Summarize reported driverless passenger operations

- Data requirements: CPUC analytical SQLite, pinned release manifest
- Policies: Descriptive data query
- Primary case: Reported months
- Independent variables: reporting period
- Stopping rule: One validated analytical query

## Methodology and assumptions

- Public California reports do not identify local demand or causal effects.
- published SQL aggregate and source fingerprints

## Quantitative results and statistical uncertainty

| Scope | Policy and baseline | Metric | Statistic | Estimate | Interval | n | Evidence |
| --- | --- | --- | --- | ---: | --- | ---: | --- |
| primary | — | Completed passenger parties | filed aggregate | 22,686,943 party requests | — | 21 | E1 |
| primary | — | Filed pre-acceptance and pickup VMT | filed aggregate | 68,911,919 vehicle mi | — | 21 | E1 |
| primary | — | Empty VMT divided by total filed VMT | filed aggregate | 0.44601177 fraction | — | 21 | E1 |
| primary | — | Fleet distance across all leg purposes | filed aggregate | 1.5450695e+08 vehicle mi | — | 21 | E1 |

Intervals are nominal. Paired effects use a percentile bootstrap over independent days. Violation probabilities use Wilson intervals. Break-even values hold policy decisions fixed.

## Operational trade-offs, economics and conditional recommendations

- Use the filed aggregates as a historical reference\.

## Data sources and evidence references

- **E1** `77176f18b17431a546ac50197b5d9da1fbd658be645a508969589e973c63b38e` (historical, primary). Case: filed periods.
  - `data/derived/ghostmiles.sqlite` SHA-256 `19105d5667e48dab70459f39c925c01b825fda7fe03cad1231d97ad64437e840`
  - `data/real/sources.json` SHA-256 `d5d629c0b81f6ff78d4c3d4eddc66115d8567d2764b62b44819a2ed1e4f61a48`

## Limitations and reproduction

Synthetic results are conditional on demand, road and economic proxies. They are not actual Waymo dispatch or emissions results. Historical CPUC observations are descriptive. See the JSON report for complete evidence fingerprints.
Run the same research question with the pinned repository, local data and interpreter. The agent reuses compatible evidence from the registry, or runs the bounded experiment again.
