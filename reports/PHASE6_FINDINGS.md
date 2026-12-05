# Phase 6 · Local research platform

## Scope

Phase 6 connects the historical evidence, synthetic simulator, optimization study, Idle Value Engine benchmarks and offline research workflow to a local web terminal. The repository started at `4ec18ac`. The work adds a web layer and leaves Phases 0–5 research records and the underlying models intact.

## Product coverage

| Page | Verified behavior |
| --- | --- |
| Command Center | Shows filed totals, monthly empty-share trend, paired IVE 2.0/1.0 research and local jobs |
| Data Intelligence | Filters monthly or quarterly records, displays the mileage and trip denominators, exports filtered CSV, and shows reported county/tract coverage |
| Fleet Simulation | Executes bounded scenarios, plots zone-level ledger playback, and exposes time, speed, reset, vehicle selection and state inspection |
| Idle Value Lab | Explores both frozen study maps, zone/time observations and sparse cells, carrier substitution assumptions, break-even thresholds and IVE 2.0 action traces |
| Strategy Benchmark | Switches between Phase 3 and 4.5 results with absolute metrics, published reference policies, intervals, available service violations and Pareto flags |
| Research Agent | Previews the offline plan, runs the approved question, and surfaces evidence receipts, recommendations and downloadable reports |
| Experiment Studio | Runs paired cohorts, monitors the local worker, requests cancellation and reopens a retained job |
| Research Library | Filters the approved research corpus and renders text from a document allowlist |

## Evidence and interpretation

The interface reproduced the analytical database total of 22,686,943 completed driverless trips and 154,506,949.97 aggregate vehicle miles across 21 filed months from January 2025 through September 2026. Empty mileage was 68,911,918.8 miles, or 44.60% of fleet mileage. The UI and CSV use the underlying filing definitions. Geographic tables count filed tract rows, and the period aggregation uses mileage-weighted ratios. See the [data dictionary](../docs/DATA_DICTIONARY.md) and [Phase 1 report](PHASE1_FINDINGS.md).

The published Phase 4.5 base comparison shows IVE 2.0 versus IVE 1.0 added 71.4 fleet miles per independent simulation day (95% interval 56.1 to 85.5). Estimated contribution changed by −$4.5/day (95% interval −$36.5 to $31.0) and passenger completion by +0.84 percentage points (95% interval +0.36 to +1.33). These estimates are conditional on modeled demand, geography, cost and service assumptions. The profit and service interpretations are restricted to the study boundary and tested conditions. See the [Phase 4.5 report](PHASE45_FINDINGS.md).

A held-constant 12-hour scenario at seed 65000 executed all eleven playback policies. Each run produced the same exogenous cohort digest prefix `086fa31d6a`. Stay and Wait recorded 252 legs, IVE 1.0 recorded 254 legs and completed one parcel, and IVE 2.0 recorded 298 legs and completed two parcels. These are functionality and accounting checks on one synthetic cohort with no inference about comparative performance.

## Validation

- The Python suite passed 78 tests, including 74 pre-existing scientific and Phase 5 tests and four HTTP integration tests. The new tests cover raw historical totals, filtering and CSV, local request restrictions, malformed input, deterministic receipt reuse, genuine movement/state outputs, and both benchmark sources.
- The Playwright Chromium suite passed nine workflow groups, including real simulation playback, both IVE maps and a trace, historical CSV download, offline plan and report, controlled cancellation, and API validation from the browser. Browser errors were monitored. Screenshots were captured at 1440 × 1000 and 390 × 844. The mobile check verified that the viewport does not overflow and that the theme switch works.
- Simulator policies and prior reports remain at their previous research definitions. Repeated playback reuses compatible evidence through the existing registries and source fingerprint checks.

The screenshots are under [phase6/screenshots](phase6/screenshots). The [reproduction guide](../docs/WEB_REPRODUCTION.md) gives launch, source preparation and test commands.

## Limits and next scope

Phase 6 delivers a verified local research release. Playback interpolates between model centers using true timestamps and purposes. It has no commercial map, inferred street trajectories, live data or road overlay. Published Idle Value Maps and trace exploration do not regenerate policy maps on demand. The Studio supports one condition and a bounded policy comparison per submission. Automated scenario sweeps and alternative metric dashboards remain open. Cooperative cancellation takes effect at supported checkpoints. The local worker does not reconstruct in-flight work interrupted by process termination. Browser checking covered Chromium and two viewport sizes. Cross-browser, assistive technology, load testing and long-term process recovery remain unverified. LLM-backed research remains future work.

A Phase 7 scope should identify which next improvements are research decisions and which are deployment engineering. Formal accessibility validation, verified job recovery, shared contract schemas, and rights-reviewed geographic assets are reasonable prerequisites for broader use. Keep live model claims subject to independent evidence.
