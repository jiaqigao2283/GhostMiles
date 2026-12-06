# V1.2 local acceptance evidence

## Owner-facing runtime

The branch started at `604c0ea` and was tested against the actual application running on port 8766. The existing geographic endpoint returned HTTP 200 before work began. The product and basemap suites confirmed the running UI uses the upgraded local TIGER street paths on all three map pages. The index returned `Cache-Control: no-store`.

| Check | Actual result |
| --- | --- |
| Product suite | Chromium and Firefox each passed. Four sidebar entries, primary navigation, 4 Idle Value sections, Stats Lab, economic results reconciled against the frozen backend row, passenger breach figures, strategy plots, defaults and mobile controls. |
| Existing browser suite | 9 workflow groups passed in Chromium and 9 in Firefox. Includes filtered CSV, OLS fixtures and controls, real simulation and playback, decision trace, legacy benchmark, offline research report downloads, persistent experiment records, cancellation, and approved documentation. |
| Geography suite | Chromium and Firefox each passed. Map pixels after data load, drag, zoom, fit, reset, initial map, clickable vehicles, passenger and cargo replay, theme, narrow viewport and blocked-detail fallback. |
| Python | 85 tests passed. Includes scientific, API, safety boundary, worker recovery and capacity tests. The injected worker failure log is expected for its test. |
| Reproduction | Eight pinned CPUC files and the CAMS/OD digests verified. SQLite SQL digest matched the Phase 7 rebuild. Both IVE policies reproduced their earlier output hashes on the shared cohort. |
| Safari | Remote automation is disabled. Safari rendering remains unverified. |
| Research assets | The 36 design-package file digests matched the Phase 7 reference. Data, model, API service, and prior research files match the eight-page baseline. |

## Screenshots

Chromium captures at desktop size: [Command Center](../data/derived/v12/chromium/command-center.png), [Data Intelligence](../data/derived/v12/chromium/data-intelligence.png), [Fleet Simulation](../data/derived/v12/chromium/fleet-simulation.png), [Idle Value Lab](../data/derived/v12/chromium/idle-value-lab.png). Supporting captures include the [economic analysis](../data/derived/v12/chromium/idle-economic-analysis.png), [strategy comparison](../data/derived/v12/chromium/idle-strategy-comparison.png), and [mobile overview](../data/derived/v12/chromium/command-center-mobile.png). Local browser and test logs are under `data/derived/v12/`.

The verification gates support a **local** release candidate. Public distribution and owner review remain open. [Release gates](../docs/V12_RELEASE_NOTES.md)
