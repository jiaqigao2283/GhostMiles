# Phase 1 · Waymo operating performance in California

**Observation window:** January 2025–September 2026. **Data class:** observed regulatory filing. The scope is Waymo’s California driverless commercial passenger deployment under the 2025 CPUC reporting format.

## Independent Phase 0 verification

A second implementation streamed the pinned ZIP members directly, verified all eight source fingerprints, applied explicit schemas, and wrote typed SQLite records plus disclosure counts. It reproduced the 21 monthly records, 27 trip shards, 23,872,536 trip rows, 22,686,943 completed trips, 49,422 tract-months, 6,298 tract GEOIDs, 18 California counties, and all published per-member field tallies. The 18 fully redacted trip fields include request and ride timestamps, vehicle identity, locations, and stage VMT. Both tract trip counts are fully redacted. The July 2026 jump in declared tracts from 1,796 to 6,298 is an operating-domain reporting change. Actual ride coverage cannot be inferred from it.

Reported VMT summed to **154.51 million miles**. P1 accounted for 47.12 million, P2 for 21.79 million, and P3 for 85.60 million. **44.60%** of reported VMT was empty, or **3.04 empty miles per completed trip** across the full period. All seven release-level completed-trip counts reconcile exactly to fulfilled trip rows. The monthly zero-emission VMT series differs from P1+P2+P3 by at most one centimile.

The ZIPs also contain supporting tables that remain outside this audit, including incidents and charging. The pipeline checks observed identity and values in the selected tables and verifies file fingerprints. It cannot externally validate carrier reporting or reconstruct individual travel.

## Quarterly results

| Quarter | Completed trips | P3 occupied miles (M) | P1+P2 empty miles (M) | Empty share | Empty mi/trip |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2025 Q1 | 1,818,206 | 5.63 | 5.60 | 49.86% | 3.08 |
| 2025 Q2 | 2,234,912 | 7.54 | 6.15 | 44.94% | 2.75 |
| 2025 Q3 | 2,676,001 | 9.57 | 7.45 | 43.79% | 2.78 |
| 2025 Q4 | 3,748,532 | 13.90 | 10.84 | 43.82% | 2.89 |
| 2026 Q1 | 3,905,934 | 15.03 | 11.36 | 43.06% | 2.91 |
| 2026 Q2 | 4,220,075 | 16.58 | 11.56 | 41.09% | 2.74 |
| 2026 Q3 | 4,083,283 | 17.36 | 15.94 | 47.87% | 3.90 |

From 2025 Q1 to 2026 Q2, trips more than doubled while the empty share fell 8.77 percentage points. Absolute empty mileage still roughly doubled. In 2026 Q3, trips fell 3.2% quarter over quarter as empty mileage rose 37.9%. The quarter-to-quarter P1 increase was 3.72 million miles and the P2 increase was 0.66 million. The P1 increase accounted for about 85% of the increase in empty mileage. The filing also expanded its declared operating domain in that quarter. Inferring that the domain change caused the mileage change requires geographic and operational controls absent from these data.

[Monthly time series](phase1/monthly_operations.png) · [Quarterly metrics](phase1/quarterly_metrics.csv)

## Volume and efficiency

The analysis adjusts monthly completion volume for calendar days, takes its natural log, and compares it with empty share and empty miles per trip. Pearson describes linear association and Spearman checks monotonic association. Adjacent-month first differences reduce sensitivity to shared trending levels. A second window ends before July 2026 and a leave-one-out check quantifies sensitivity to single observations. Quarterly and multi-month ratios use summed numerators and denominators.

| Window | Outcome | Level Pearson / Spearman | First-difference Pearson / Spearman |
| --- | --- | ---: | ---: |
| Full, 21 months | Empty share | −0.51 / −0.47 | −0.08 / −0.08 |
| Full, 21 months | Empty mi/trip | +0.21 / +0.06 | −0.10 / −0.01 |
| Before July 2026, 18 months | Empty share | −0.76 / −0.75 | +0.05 / +0.05 |
| Before July 2026, 18 months | Empty mi/trip | −0.31 / −0.20 | +0.07 / +0.09 |

All first-difference Pearson leave-one-out ranges cross zero. Trip counts also appear in the empty-miles-per-trip denominator, so associations involving that measure can partly reflect ratio construction. The series is short and sequential, with incomplete control for seasonality, geography, fare policy, network changes, utilization, and fleet composition. First differences are still susceptible to joint shocks and lagged effects. Findings are descriptive. Classical independent-observation confidence intervals and p-values would give misleading precision here.

[Volume and efficiency figure](phase1/volume_efficiency.png) · [Statistics and sensitivity ranges](phase1/statistics.json)

## Research implications

1. Separate repositioning from pickup improvements. P1 drove most of the late-sample increase, but aggregate P1 cannot distinguish repositioning, circulation, charging trips within scope, or other operational movements.
2. Evaluate both absolute VMT and empty miles per completed trip alongside service quality. A policy can improve the share while fleet miles still rise.
3. Investigate where and when idle capacity overlaps with logistics demand. Empirical evaluation would need independently observed time windows, OD, stop service times, cargo constraints, and policy or fleet change histories. This study motivates measuring those variables in a scenario model and does not estimate their real distribution.

[CPUC release archive](https://www.cpuc.ca.gov/regulatory-services/licensing/transportation-licensing-and-analysis-branch/autonomous-vehicle-programs/quarterly-reporting) · [Pinned inputs](../data/real/sources.json)
