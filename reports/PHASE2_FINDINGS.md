# Phase 2 · Synthetic UCLA and West Los Angeles robotaxi operations

The discrete-event simulator passed targeted analytical tests and a 60-run validation suite. Results describe a deliberately stylized service and its failure modes. They do not measure UCLA or Waymo demand, actual road speeds, or firm profitability.

## Seeded validation

Each variant ran 12 synthetic days. Fleet, charger, and distance variants used the same requests as baseline for each seed, verified with request-stream SHA-256 hashes. The stress variant raises request intensity by 50% under the same marks, windows and seed scheme. Its request streams have different counts and are paired only by seed. The table reports means of daily measures, including the mean of daily served-only P95 waits.

| Scenario | Completion | Served P95 wait (min) | Occupied mi/completed | Empty mi/completed | Empty VMT share | Max charger queue time (min) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Baseline, 12 vehicles and two chargers | 78.9% | 14.32 | 2.63 | 1.74 | 39.8% | 33.6 |
| 18 vehicles | 88.7% | 14.18 | 2.66 | 1.73 | 39.4% | 28.1 |
| 50% higher demand | 67.0% | 14.60 | 2.64 | 1.83 | 41.0% | 151.5 |
| One charger | 76.1% | 14.22 | 2.63 | 1.72 | 39.5% | 148.6 |
| Reference-length sensitivity | 69.3% | 14.32 | 3.24 | 1.96 | 37.8% | 43.1 |

Baseline completion ranged from 75.2% to 88.0%. Across the 12 baseline days, the synthetic 15:00–19:00 request block completed **851 of 1,841 requests (46.2%)**. The 10:00–15:00 block completed **1,479 of 1,483 (99.7%)**. The weak daily completion is concentrated in the imposed directional surge. The served-only P95 sits close to the 15-minute limit and omits customers who expired. In the one-charger variant, served-only P95 falls slightly despite fewer completed trips. The result illustrates why completion must be read alongside wait.

The one-charger variant increased the mean daily maximum charging queue time by 115 minutes, and the high-demand variant increased it by about 118 minutes. These extremes expose a depot bottleneck under fixed charging and a simple threshold policy. They do not predict real queue latency. Enlarging the fleet improves completion by 9.8 percentage points on the paired synthetic days, while mean total mileage increases from about 1,616 to 1,823 miles and modeled cost rises. Fleet sizing should be evaluated jointly with charging access and service quality.

[All seeded runs](phase2/validation_runs.csv) · [Distributions, paired differences and hourly diagnostics](phase2/validation_summary.json)

## Observed reference and simulation mismatch

| Measure | Observed 2025 | Observed 2026 H1 | Synthetic baseline | Synthetic reference-length |
| --- | ---: | ---: | ---: | ---: |
| Occupied miles per completed trip | 3.50 | 3.89 | 2.63 | 3.24 |
| Pickup miles per completed trip | 0.86 | 0.98 | 1.66 | 1.83 |
| Empty miles per completed trip | 2.87 | 2.82 | 1.74 | 1.96 |
| Empty VMT share | 45.1% | 42.0% | 39.8% | 37.8% |

Scaling interzonal circuity from 1.32 to 1.679 moves mean **offered** mileage from 2.76 to 3.50 miles. Observed 2025 P3 per completed trip supplies that distance target. The simulated average for completed requests reaches only 3.24 miles. Expired requests average 4.00 offered miles in the sensitivity case, compared with 3.11 in the baseline. Served trips are a selected subset under time, vehicle and geography constraints. The calibration does not identify real road distances, pickup policy, P1 pre-acceptance movement or local origin and destination frequencies. Those differences should remain visible.

[Observed comparison period aggregates](phase2/observed_references.json) · [Model and data assumptions](../docs/SIMULATION_ASSUMPTIONS.md)

## Verification boundary

Tests exercised exact travel arithmetic, simultaneous arrival and deadline ordering, zero demand, batch reproducibility, seat limits, parking overflow, energy reserve, finite charging capacity, queue order, demand-stream stability, and illegal policy outputs. Every run validates mileage, energy, completed job timing, and request and vehicle accounting. These checks verify code behavior. Field validation requires compatible local OD, travel time, waiting, staging and charging evidence.
