# GhostMiles research report

**Status** completed  
**Provider** offline\_rules\_v1

## Executive summary

No clear overall policy winner on the tested evidence

## Research question

Estimate delivery break-even and modeled contribution

## Research plan

Estimate conditional contribution and outside fulfillment break-even

- Data requirements: CAMS-derived OD proxy, frozen policy and demand settings
- Policies: stay, dedicated, ive1, ive2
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

Primary replications planned: 16 independent synthetic days.
Exploratory follow-up is reported separately and never pooled.

## Quantitative results and statistical uncertainty

| Scope | Policy and baseline | Metric | Statistic | Estimate | Interval | n | Evidence |
| --- | --- | --- | --- | ---: | --- | ---: | --- |
| primary | dedicated | Completed passenger parties divided by offered passenger parties | daily mean | 0.75019435 fraction | — | 16 | E1 |
| primary | dedicated | Fleet distance across all leg purposes | daily mean | 1,854.2809 vehicle mi | — | 16 | E1 |
| primary | dedicated | Modeled completed revenue less fleet and handling costs | daily mean | 2,367.1977 assumed USD | — | 16 | E1 |
| primary | dedicated | Parcels completed by the modeled fleet | daily mean | 28.3125 orders | — | 16 | E1 |
| primary | dedicated | Mean time to passenger pickup or expiry across all offers | daily mean | 595.04279 seconds | — | 16 | E1 |
| primary | dedicated | Distance with no passenger or cargo | daily mean | 781.96655 vehicle mi | — | 16 | E1 |
| primary | dedicated | Battery traction energy, excluding upstream electricity losses | daily mean | 630.45549 kWh | — | 16 | E1 |
| primary | dedicated | Daily P95 pickup time among served requests only | daily mean | 877.25625 seconds | — | 16 | E1 |
| primary | dedicated | Completed passenger parties | daily mean | 338.4375 party requests | — | 16 | E1 |
| primary | dedicated | Passenger requests that reached pickup expiry | daily mean | 114.75 party requests | — | 16 | E1 |
| primary | dedicated | Average pickup time among served requests only | daily mean | 494.34341 seconds | — | 16 | E1 |
| primary | ive1 | Completed passenger parties divided by offered passenger parties | daily mean | 0.78679764 fraction | — | 16 | E1 |
| primary | ive1 | Fleet distance across all leg purposes | daily mean | 1,830.3195 vehicle mi | — | 16 | E1 |
| primary | ive1 | Modeled completed revenue less fleet and handling costs | daily mean | 2,484.7795 assumed USD | — | 16 | E1 |
| primary | ive1 | Parcels completed by the modeled fleet | daily mean | 15 orders | — | 16 | E1 |
| primary | ive1 | Mean time to passenger pickup or expiry across all offers | daily mean | 560.16906 seconds | — | 16 | E1 |
| primary | ive1 | Distance with no passenger or cargo | daily mean | 750.95308 vehicle mi | — | 16 | E1 |
| primary | ive1 | Battery traction energy, excluding upstream electricity losses | daily mean | 622.30864 kWh | — | 16 | E1 |
| primary | ive1 | Daily P95 pickup time among served requests only | daily mean | 869.91875 seconds | — | 16 | E1 |
| primary | ive1 | Completed passenger parties | daily mean | 354.75 party requests | — | 16 | E1 |
| primary | ive1 | Passenger requests that reached pickup expiry | daily mean | 98.4375 party requests | — | 16 | E1 |
| primary | ive1 | Average pickup time among served requests only | daily mean | 469.61685 seconds | — | 16 | E1 |
| primary | ive2 | Completed passenger parties divided by offered passenger parties | daily mean | 0.7881194 fraction | — | 16 | E1 |
| primary | ive2 | Fleet distance across all leg purposes | daily mean | 1,881.3829 vehicle mi | — | 16 | E1 |
| primary | ive2 | Modeled completed revenue less fleet and handling costs | daily mean | 2,453.967 assumed USD | — | 16 | E1 |
| primary | ive2 | Parcels completed by the modeled fleet | daily mean | 10.875 orders | — | 16 | E1 |
| primary | ive2 | Mean time to passenger pickup or expiry across all offers | daily mean | 543.59849 seconds | — | 16 | E1 |
| primary | ive2 | Distance with no passenger or cargo | daily mean | 805.23365 vehicle mi | — | 16 | E1 |
| primary | ive2 | Battery traction energy, excluding upstream electricity losses | daily mean | 639.67018 kWh | — | 16 | E1 |
| primary | ive2 | Daily P95 pickup time among served requests only | daily mean | 872.1 seconds | — | 16 | E1 |
| primary | ive2 | Completed passenger parties | daily mean | 355.5 party requests | — | 16 | E1 |
| primary | ive2 | Passenger requests that reached pickup expiry | daily mean | 97.6875 party requests | — | 16 | E1 |
| primary | ive2 | Average pickup time among served requests only | daily mean | 449.22634 seconds | — | 16 | E1 |
| primary | stay | Completed passenger parties divided by offered passenger parties | daily mean | 0.78288557 fraction | — | 16 | E1 |
| primary | stay | Fleet distance across all leg purposes | daily mean | 1,746.0547 vehicle mi | — | 16 | E1 |
| primary | stay | Modeled completed revenue less fleet and handling costs | daily mean | 2,384.3683 assumed USD | — | 16 | E1 |
| primary | stay | Parcels completed by the modeled fleet | daily mean | 0 orders | — | 16 | E1 |
| primary | stay | Mean time to passenger pickup or expiry across all offers | daily mean | 562.13163 seconds | — | 16 | E1 |
| primary | stay | Distance with no passenger or cargo | daily mean | 711.01091 vehicle mi | — | 16 | E1 |
| primary | stay | Battery traction energy, excluding upstream electricity losses | daily mean | 593.6586 kWh | — | 16 | E1 |
| primary | stay | Daily P95 pickup time among served requests only | daily mean | 874.44687 seconds | — | 16 | E1 |
| primary | stay | Completed passenger parties | daily mean | 353 party requests | — | 16 | E1 |
| primary | stay | Passenger requests that reached pickup expiry | daily mean | 100.1875 party requests | — | 16 | E1 |
| primary | stay | Average pickup time among served requests only | daily mean | 469.84832 seconds | — | 16 | E1 |
| primary | dedicated vs stay | Completed passenger parties divided by offered passenger parties | paired daily mean difference | -0.032691226 fraction | -0.0399939 to -0.0251509 | 16 | E1 |
| primary | dedicated vs stay | Fleet distance across all leg purposes | paired daily mean difference | 108.22616 vehicle mi | 85.2075 to 130.012 | 16 | E1 |
| primary | dedicated vs stay | Modeled completed revenue less fleet and handling costs | paired daily mean difference | -17.170581 assumed USD | -69.2025 to 32.1524 | 16 | E1 |
| primary | dedicated vs stay | Parcels completed by the modeled fleet | paired daily mean difference | 28.3125 orders | 26.1875 to 30.5 | 16 | E1 |
| primary | dedicated vs stay | Mean time to passenger pickup or expiry across all offers | paired daily mean difference | 32.911152 seconds | 24.6968 to 41.5078 | 16 | E1 |
| primary | dedicated vs stay | Distance with no passenger or cargo | paired daily mean difference | 70.955641 vehicle mi | 55.7579 to 88.0337 | 16 | E1 |
| primary | dedicated vs stay | Battery traction energy, excluding upstream electricity losses | paired daily mean difference | 36.796895 kWh | 28.9705 to 44.204 | 16 | E1 |
| primary | dedicated vs stay | Daily P95 pickup time among served requests only | paired daily mean difference | 2.809375 seconds | -0.196875 to 5.80625 | 16 | E1 |
| primary | ive1 vs stay | Completed passenger parties divided by offered passenger parties | paired daily mean difference | 0.0039120653 fraction | -0.000685651 to 0.00816229 | 16 | E1 |
| primary | ive1 vs stay | Fleet distance across all leg purposes | paired daily mean difference | 84.264832 vehicle mi | 69.2362 to 100.064 | 16 | E1 |
| primary | ive1 vs stay | Modeled completed revenue less fleet and handling costs | paired daily mean difference | 100.41123 assumed USD | 64.4761 to 136.057 | 16 | E1 |
| primary | ive1 vs stay | Parcels completed by the modeled fleet | paired daily mean difference | 15 orders | 13.1875 to 16.75 | 16 | E1 |
| primary | ive1 vs stay | Mean time to passenger pickup or expiry across all offers | paired daily mean difference | -1.9625781 seconds | -6.20071 to 2.31179 | 16 | E1 |
| primary | ive1 vs stay | Distance with no passenger or cargo | paired daily mean difference | 39.942169 vehicle mi | 31.5199 to 49.8278 | 16 | E1 |
| primary | ive1 vs stay | Battery traction energy, excluding upstream electricity losses | paired daily mean difference | 28.650043 kWh | 23.5403 to 34.0218 | 16 | E1 |
| primary | ive1 vs stay | Daily P95 pickup time among served requests only | paired daily mean difference | -4.528125 seconds | -9.625 to -0.040625 | 16 | E1 |
| primary | ive2 vs stay | Completed passenger parties divided by offered passenger parties | paired daily mean difference | 0.0052338231 fraction | -0.00147902 to 0.0119976 | 16 | E1 |
| primary | ive2 vs stay | Fleet distance across all leg purposes | paired daily mean difference | 135.32818 vehicle mi | 115.754 to 154.107 | 16 | E1 |
| primary | ive2 vs stay | Modeled completed revenue less fleet and handling costs | paired daily mean difference | 69.598645 assumed USD | 35.3173 to 102.023 | 16 | E1 |
| primary | ive2 vs stay | Parcels completed by the modeled fleet | paired daily mean difference | 10.875 orders | 9.75 to 12.0625 | 16 | E1 |
| primary | ive2 vs stay | Mean time to passenger pickup or expiry across all offers | paired daily mean difference | -18.533145 seconds | -24.8683 to -12.1053 | 16 | E1 |
| primary | ive2 vs stay | Distance with no passenger or cargo | paired daily mean difference | 94.222737 vehicle mi | 83.5911 to 104.89 | 16 | E1 |
| primary | ive2 vs stay | Battery traction energy, excluding upstream electricity losses | paired daily mean difference | 46.011582 kWh | 39.3562 to 52.3964 | 16 | E1 |
| primary | ive2 vs stay | Daily P95 pickup time among served requests only | paired daily mean difference | -2.346875 seconds | -5.80625 to 0.86875 | 16 | E1 |
| primary | ive2 vs ive1 | Completed passenger parties divided by offered passenger parties | paired daily mean difference | 0.0013217578 fraction | -0.00600127 to 0.00935323 | 16 | E1 |
| primary | ive2 vs ive1 | Fleet distance across all leg purposes | paired daily mean difference | 51.06335 vehicle mi | 33.1838 to 68.4086 | 16 | E1 |
| primary | ive2 vs ive1 | Modeled completed revenue less fleet and handling costs | paired daily mean difference | -30.812583 assumed USD | -71.3629 to 6.65551 | 16 | E1 |
| primary | ive2 vs ive1 | Parcels completed by the modeled fleet | paired daily mean difference | -4.125 orders | -5.25 to -2.9375 | 16 | E1 |
| primary | ive2 vs ive1 | Mean time to passenger pickup or expiry across all offers | paired daily mean difference | -16.570567 seconds | -20.6527 to -12.5536 | 16 | E1 |
| primary | ive2 vs ive1 | Distance with no passenger or cargo | paired daily mean difference | 54.280568 vehicle mi | 43.0648 to 64.7901 | 16 | E1 |
| primary | ive2 vs ive1 | Battery traction energy, excluding upstream electricity losses | paired daily mean difference | 17.361539 kWh | 11.2825 to 23.2589 | 16 | E1 |
| primary | ive2 vs ive1 | Daily P95 pickup time among served requests only | paired daily mean difference | 2.18125 seconds | -0.5875 to 5.12812 | 16 | E1 |
| primary | dedicated vs stay | Days above one-pp completion loss or 30-s resolution increase | observed threshold rate | 0.9375 fraction of days | 0.716713 to 0.988881 | 16 | E1 |
| primary | ive1 vs stay | Days above one-pp completion loss or 30-s resolution increase | observed threshold rate | 0.0625 fraction of days | 0.0111193 to 0.283287 | 16 | E1 |
| primary | ive2 vs stay | Days above one-pp completion loss or 30-s resolution increase | observed threshold rate | 0.1875 fraction of days | 0.065916 to 0.430089 | 16 | E1 |
| primary | dedicated vs stay | Fixed-policy fee threshold for external fulfillment | fixed-policy displaced-order threshold | 13.606466 assumed USD/order | — | — | E1 |
| primary | dedicated vs stay | Fixed-policy distance threshold for outside fulfillment | fixed-policy displaced-order threshold | 3.8225576 vehicle mi/order | — | — | E1 |
| primary | ive1 vs stay | Fixed-policy fee threshold for external fulfillment | fixed-policy displaced-order threshold | 6.3059181 assumed USD/order | — | — | E1 |
| primary | ive1 vs stay | Fixed-policy distance threshold for outside fulfillment | fixed-policy displaced-order threshold | 5.6176555 vehicle mi/order | — | — | E1 |
| primary | ive2 vs stay | Fixed-policy fee threshold for external fulfillment | fixed-policy displaced-order threshold | 6.6001246 assumed USD/order | — | — | E1 |
| primary | ive2 vs stay | Fixed-policy distance threshold for outside fulfillment | fixed-policy displaced-order threshold | 12.443971 vehicle mi/order | — | — | E1 |
| exploratory_followup | dedicated | Completed passenger parties divided by offered passenger parties | daily mean | 0.6421289 fraction | — | 8 | E2 |
| exploratory_followup | dedicated | Fleet distance across all leg purposes | daily mean | 2,141.8153 vehicle mi | — | 8 | E2 |
| exploratory_followup | dedicated | Modeled completed revenue less fleet and handling costs | daily mean | 3,115.1476 assumed USD | — | 8 | E2 |
| exploratory_followup | dedicated | Parcels completed by the modeled fleet | daily mean | 29.625 orders | — | 8 | E2 |
| exploratory_followup | dedicated | Mean time to passenger pickup or expiry across all offers | daily mean | 657.13302 seconds | — | 8 | E2 |
| exploratory_followup | dedicated | Distance with no passenger or cargo | daily mean | 904.29714 vehicle mi | — | 8 | E2 |
| exploratory_followup | dedicated | Battery traction energy, excluding upstream electricity losses | daily mean | 728.2172 kWh | — | 8 | E2 |
| exploratory_followup | dedicated | Daily P95 pickup time among served requests only | daily mean | 882.53125 seconds | — | 8 | E2 |
| exploratory_followup | dedicated | Completed passenger parties | daily mean | 402.125 party requests | — | 8 | E2 |
| exploratory_followup | dedicated | Passenger requests that reached pickup expiry | daily mean | 228.375 party requests | — | 8 | E2 |
| exploratory_followup | dedicated | Average pickup time among served requests only | daily mean | 522.37498 seconds | — | 8 | E2 |
| exploratory_followup | ive1 | Completed passenger parties divided by offered passenger parties | daily mean | 0.68186049 fraction | — | 8 | E2 |
| exploratory_followup | ive1 | Fleet distance across all leg purposes | daily mean | 2,176.0311 vehicle mi | — | 8 | E2 |
| exploratory_followup | ive1 | Modeled completed revenue less fleet and handling costs | daily mean | 3,345.5776 assumed USD | — | 8 | E2 |
| exploratory_followup | ive1 | Parcels completed by the modeled fleet | daily mean | 12.875 orders | — | 8 | E2 |
| exploratory_followup | ive1 | Mean time to passenger pickup or expiry across all offers | daily mean | 626.53368 seconds | — | 8 | E2 |
| exploratory_followup | ive1 | Distance with no passenger or cargo | daily mean | 912.78081 vehicle mi | — | 8 | E2 |
| exploratory_followup | ive1 | Battery traction energy, excluding upstream electricity losses | daily mean | 739.85059 kWh | — | 8 | E2 |
| exploratory_followup | ive1 | Daily P95 pickup time among served requests only | daily mean | 879.73125 seconds | — | 8 | E2 |
| exploratory_followup | ive1 | Completed passenger parties | daily mean | 428.125 party requests | — | 8 | E2 |
| exploratory_followup | ive1 | Passenger requests that reached pickup expiry | daily mean | 202.375 party requests | — | 8 | E2 |
| exploratory_followup | ive1 | Average pickup time among served requests only | daily mean | 498.65634 seconds | — | 8 | E2 |
| exploratory_followup | ive2 | Completed passenger parties divided by offered passenger parties | daily mean | 0.68885008 fraction | — | 8 | E2 |
| exploratory_followup | ive2 | Fleet distance across all leg purposes | daily mean | 2,221.1895 vehicle mi | — | 8 | E2 |
| exploratory_followup | ive2 | Modeled completed revenue less fleet and handling costs | daily mean | 3,332.9477 assumed USD | — | 8 | E2 |
| exploratory_followup | ive2 | Parcels completed by the modeled fleet | daily mean | 8.125 orders | — | 8 | E2 |
| exploratory_followup | ive2 | Mean time to passenger pickup or expiry across all offers | daily mean | 613.44536 seconds | — | 8 | E2 |
| exploratory_followup | ive2 | Distance with no passenger or cargo | daily mean | 950.4118 vehicle mi | — | 8 | E2 |
| exploratory_followup | ive2 | Battery traction energy, excluding upstream electricity losses | daily mean | 755.20442 kWh | — | 8 | E2 |
| exploratory_followup | ive2 | Daily P95 pickup time among served requests only | daily mean | 880.6375 seconds | — | 8 | E2 |
| exploratory_followup | ive2 | Completed passenger parties | daily mean | 432.375 party requests | — | 8 | E2 |
| exploratory_followup | ive2 | Passenger requests that reached pickup expiry | daily mean | 198.125 party requests | — | 8 | E2 |
| exploratory_followup | ive2 | Average pickup time among served requests only | daily mean | 483.76287 seconds | — | 8 | E2 |
| exploratory_followup | stay | Completed passenger parties divided by offered passenger parties | daily mean | 0.68367026 fraction | — | 8 | E2 |
| exploratory_followup | stay | Fleet distance across all leg purposes | daily mean | 2,105.0356 vehicle mi | — | 8 | E2 |
| exploratory_followup | stay | Modeled completed revenue less fleet and handling costs | daily mean | 3,274.106 assumed USD | — | 8 | E2 |
| exploratory_followup | stay | Parcels completed by the modeled fleet | daily mean | 0 orders | — | 8 | E2 |
| exploratory_followup | stay | Mean time to passenger pickup or expiry across all offers | daily mean | 626.77591 seconds | — | 8 | E2 |
| exploratory_followup | stay | Distance with no passenger or cargo | daily mean | 873.86722 vehicle mi | — | 8 | E2 |
| exploratory_followup | stay | Battery traction energy, excluding upstream electricity losses | daily mean | 715.7121 kWh | — | 8 | E2 |
| exploratory_followup | stay | Daily P95 pickup time among served requests only | daily mean | 880.53125 seconds | — | 8 | E2 |
| exploratory_followup | stay | Completed passenger parties | daily mean | 428.875 party requests | — | 8 | E2 |
| exploratory_followup | stay | Passenger requests that reached pickup expiry | daily mean | 201.625 party requests | — | 8 | E2 |
| exploratory_followup | stay | Average pickup time among served requests only | daily mean | 500.26856 seconds | — | 8 | E2 |
| exploratory_followup | dedicated vs stay | Completed passenger parties divided by offered passenger parties | paired daily mean difference | -0.04154136 fraction | -0.0538144 to -0.0279966 | 8 | E2 |
| exploratory_followup | dedicated vs stay | Fleet distance across all leg purposes | paired daily mean difference | 36.779714 vehicle mi | -15.3444 to 91.8184 | 8 | E2 |
| exploratory_followup | dedicated vs stay | Modeled completed revenue less fleet and handling costs | paired daily mean difference | -158.9584 assumed USD | -265.629 to -45.0961 | 8 | E2 |
| exploratory_followup | dedicated vs stay | Parcels completed by the modeled fleet | paired daily mean difference | 29.625 orders | 28.5 to 30.75 | 8 | E2 |
| exploratory_followup | dedicated vs stay | Mean time to passenger pickup or expiry across all offers | paired daily mean difference | 30.357112 seconds | 21.6587 to 39.1807 | 8 | E2 |
| exploratory_followup | dedicated vs stay | Distance with no passenger or cargo | paired daily mean difference | 30.429912 vehicle mi | -1.13618 to 61.2585 | 8 | E2 |
| exploratory_followup | dedicated vs stay | Battery traction energy, excluding upstream electricity losses | paired daily mean difference | 12.505103 kWh | -5.2171 to 31.2183 | 8 | E2 |
| exploratory_followup | dedicated vs stay | Daily P95 pickup time among served requests only | paired daily mean difference | 2 seconds | -3.49375 to 6.6125 | 8 | E2 |
| exploratory_followup | ive1 vs stay | Completed passenger parties divided by offered passenger parties | paired daily mean difference | -0.0018097762 fraction | -0.0126775 to 0.00856996 | 8 | E2 |
| exploratory_followup | ive1 vs stay | Fleet distance across all leg purposes | paired daily mean difference | 70.995557 vehicle mi | 38.547 to 105.886 | 8 | E2 |
| exploratory_followup | ive1 vs stay | Modeled completed revenue less fleet and handling costs | paired daily mean difference | 71.471649 assumed USD | -7.48471 to 155.367 | 8 | E2 |
| exploratory_followup | ive1 vs stay | Parcels completed by the modeled fleet | paired daily mean difference | 12.875 orders | 10.125 to 15.75 | 8 | E2 |
| exploratory_followup | ive1 vs stay | Mean time to passenger pickup or expiry across all offers | paired daily mean difference | -0.242232 seconds | -4.9326 to 3.76614 | 8 | E2 |
| exploratory_followup | ive1 vs stay | Distance with no passenger or cargo | paired daily mean difference | 38.913583 vehicle mi | 19.2856 to 58.4527 | 8 | E2 |
| exploratory_followup | ive1 vs stay | Battery traction energy, excluding upstream electricity losses | paired daily mean difference | 24.138489 kWh | 13.106 to 36.0014 | 8 | E2 |
| exploratory_followup | ive1 vs stay | Daily P95 pickup time among served requests only | paired daily mean difference | -0.8 seconds | -5.8875 to 4.65625 | 8 | E2 |
| exploratory_followup | ive2 vs stay | Completed passenger parties divided by offered passenger parties | paired daily mean difference | 0.0051798211 fraction | -0.00206535 to 0.0123909 | 8 | E2 |
| exploratory_followup | ive2 vs stay | Fleet distance across all leg purposes | paired daily mean difference | 116.15388 vehicle mi | 86.0025 to 144.843 | 8 | E2 |
| exploratory_followup | ive2 vs stay | Modeled completed revenue less fleet and handling costs | paired daily mean difference | 58.841777 assumed USD | -2.69329 to 119.891 | 8 | E2 |
| exploratory_followup | ive2 vs stay | Parcels completed by the modeled fleet | paired daily mean difference | 8.125 orders | 6.375 to 9.75 | 8 | E2 |
| exploratory_followup | ive2 vs stay | Mean time to passenger pickup or expiry across all offers | paired daily mean difference | -13.330551 seconds | -21.1282 to -5.75406 | 8 | E2 |
| exploratory_followup | ive2 vs stay | Distance with no passenger or cargo | paired daily mean difference | 76.544575 vehicle mi | 54.1761 to 96.1032 | 8 | E2 |
| exploratory_followup | ive2 vs stay | Battery traction energy, excluding upstream electricity losses | paired daily mean difference | 39.492321 kWh | 29.2408 to 49.2467 | 8 | E2 |
| exploratory_followup | ive2 vs stay | Daily P95 pickup time among served requests only | paired daily mean difference | 0.10625 seconds | -4.0875 to 4.875 | 8 | E2 |
| exploratory_followup | ive2 vs ive1 | Completed passenger parties divided by offered passenger parties | paired daily mean difference | 0.0069895973 fraction | -0.00242832 to 0.0176186 | 8 | E2 |
| exploratory_followup | ive2 vs ive1 | Fleet distance across all leg purposes | paired daily mean difference | 45.158328 vehicle mi | 19.9935 to 75.0758 | 8 | E2 |
| exploratory_followup | ive2 vs ive1 | Modeled completed revenue less fleet and handling costs | paired daily mean difference | -12.629872 assumed USD | -87.0279 to 67.1133 | 8 | E2 |
| exploratory_followup | ive2 vs ive1 | Parcels completed by the modeled fleet | paired daily mean difference | -4.75 orders | -6.25 to -3.25 | 8 | E2 |
| exploratory_followup | ive2 vs ive1 | Mean time to passenger pickup or expiry across all offers | paired daily mean difference | -13.088319 seconds | -17.4802 to -8.17784 | 8 | E2 |
| exploratory_followup | ive2 vs ive1 | Distance with no passenger or cargo | paired daily mean difference | 37.630992 vehicle mi | 19.2101 to 58.5392 | 8 | E2 |
| exploratory_followup | ive2 vs ive1 | Battery traction energy, excluding upstream electricity losses | paired daily mean difference | 15.353832 kWh | 6.79778 to 25.5258 | 8 | E2 |
| exploratory_followup | ive2 vs ive1 | Daily P95 pickup time among served requests only | paired daily mean difference | 0.90625 seconds | -2.91875 to 4.80625 | 8 | E2 |
| exploratory_followup | dedicated vs stay | Days above one-pp completion loss or 30-s resolution increase | observed threshold rate | 0.875 fraction of days | 0.529112 to 0.977583 | 8 | E2 |
| exploratory_followup | ive1 vs stay | Days above one-pp completion loss or 30-s resolution increase | observed threshold rate | 0.125 fraction of days | 0.0224175 to 0.470888 | 8 | E2 |
| exploratory_followup | ive2 vs stay | Days above one-pp completion loss or 30-s resolution increase | observed threshold rate | 0.125 fraction of days | 0.0224175 to 0.470888 | 8 | E2 |
| exploratory_followup | dedicated vs stay | Fixed-policy fee threshold for external fulfillment | fixed-policy displaced-order threshold | 18.365684 assumed USD/order | — | — | E2 |
| exploratory_followup | dedicated vs stay | Fixed-policy distance threshold for outside fulfillment | fixed-policy displaced-order threshold | 1.2415093 vehicle mi/order | — | — | E2 |
| exploratory_followup | ive1 vs stay | Fixed-policy fee threshold for external fulfillment | fixed-policy displaced-order threshold | 7.4488039 assumed USD/order | — | — | E2 |
| exploratory_followup | ive1 vs stay | Fixed-policy distance threshold for outside fulfillment | fixed-policy displaced-order threshold | 5.514218 vehicle mi/order | — | — | E2 |
| exploratory_followup | ive2 vs stay | Fixed-policy fee threshold for external fulfillment | fixed-policy displaced-order threshold | 5.7579351 assumed USD/order | — | — | E2 |
| exploratory_followup | ive2 vs stay | Fixed-policy distance threshold for outside fulfillment | fixed-policy displaced-order threshold | 14.295863 vehicle mi/order | — | — | E2 |

Intervals are nominal. Paired effects use a percentile bootstrap over independent days. Violation probabilities use Wilson intervals. Break-even values hold policy decisions fixed.

## Operational trade-offs, economics and conditional recommendations

- Compare absolute mileage, service and contribution jointly\.
- Any operating recommendation is conditional on the tested assumptions\.
- The directly paired IVE 2\.0 versus IVE 1\.0 contribution interval includes zero\.
- At least one evaluated policy breached the daily passenger threshold\. Reliable protection is not established\.

## Data sources and evidence references

- **E1** `e16ea228e7d9b8d0ca24671964837dac7b032f0d164031ba7db5b94410494741` (simulate, primary). Case: base.
  - `configs/phase3/west-la.json` SHA-256 `3dd428188be8861e3d922e0ffd34959907b8408eb87b5eb148d0280b1c7b4711`
  - `configs/phase4/benchmark.json` SHA-256 `9440c0926ef2ab789f8ba7eb9b622b728e50b9f71351cbf640af8d26286122c7`
  - `configs/phase45/design.json` SHA-256 `7d4d4d26c44e22cf16343abec5bc780e23271d5c9f4c70a4fedf39e93eaf9240`
  - `data/derived/phase3/od-miles.json` SHA-256 `18e59c5d0b79dbc07ef5e4172600e0b2495fd0531a6219da80d3b3a42f466a26`
- **E2** `afa43e829ad8ea17771089a10562f50f083a8d7b6fff7c411c17bfe86f3df776` (simulate, exploratory_followup). Case: surge.
  - `configs/phase3/west-la.json` SHA-256 `3dd428188be8861e3d922e0ffd34959907b8408eb87b5eb148d0280b1c7b4711`
  - `configs/phase4/benchmark.json` SHA-256 `9440c0926ef2ab789f8ba7eb9b622b728e50b9f71351cbf640af8d26286122c7`
  - `configs/phase45/design.json` SHA-256 `7d4d4d26c44e22cf16343abec5bc780e23271d5c9f4c70a4fedf39e93eaf9240`
  - `data/derived/phase3/od-miles.json` SHA-256 `18e59c5d0b79dbc07ef5e4172600e0b2495fd0531a6219da80d3b3a42f466a26`

## Limitations and reproduction

Synthetic results are conditional on demand, road and economic proxies. They are not actual Waymo dispatch or emissions results. Historical CPUC observations are descriptive. See the JSON report for complete evidence fingerprints.
Run the same research question with the pinned repository, local data and interpreter. The agent reuses compatible evidence from the registry, or runs the bounded experiment again.
