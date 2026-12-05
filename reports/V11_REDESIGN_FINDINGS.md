# V1.1 redesign findings

## Scope

This branch implements the eight local research workspaces in the V1.1 design handoff. Both interactive prototype files and all reference screenshots were opened or inspected, including the owner-approved Statistical Research Lab. Production inputs come from the GhostMiles database and research service. See the [design matrix](V11_DESIGN_ACCEPTANCE.md) for the remaining gaps and the screenshot pairs. Owner acceptance is pending.

## Research checks

- The default Statistical Research Lab selection is January through September 2025. Independent Python standard-library calculations on the read-only SQLite sample give 9 observations, Pearson r = −0.6427677788 and R² = 0.4131504175. Slope is −1.3519033138 × 10⁻⁷ empty-share fraction per additional trip with intercept 0.5632507946. These are descriptive monthly associations under one selection.
- The coverage projection displays published California county internal points and indicates which county has reported tract-month rows in the chosen filing period. It establishes geography for the report, with no inference about vehicle-level activity. [Census TIGERweb ACS26](https://tigerweb.geo.census.gov/tigerwebmain/Files/acs26/tigerweb_acs26_county_ca.html)
- The Phase 4.5 Base case contributes the stored IVE 2.0 minus IVE 1.0 difference of about +71.39 mi/day. Both policies register 9 violations out of 32 paired simulated days against Stay and Wait under the published service rule. The new plots preserve the per-row comparator and nominal interval interpretation.
- The frozen outside-carrier mileage threshold is about 12.55 mi per displaced order. The contribution fee threshold is about $7.65 per order. The interpolation computes conditional means along each exact affine sensitivity curve. It preserves frozen policy decisions and enables no new optimization.
- Actual simulated legs and transitions support zone-level playback. The reference browser could run and scrub outputs. The reported prior map symptom remains unconfirmed. No street-level GPS or geographic road geometry was introduced.

## Validation

- The full Python test suite passed 84 tests. New release tests reconcile P1/P2/P3 mileage components, county reference metadata, and filtered registry pagination. The stable CSV header is covered by an HTTP assertion.
- Chromium 158 and Firefox 153 each passed 9 end-to-end workflow groups at the tested desktop and mobile sizes. Tests covered real historical CSV and statistical recomputation, independent correlation and edge-case fixtures, simulation playback, IVE maps and break-even, published benchmark risk and effect values, offline reports, persistent registry, cancellation and reproduce-form population, library table rendering, local Markdown download and unsafe HTML/link handling.
- Safari WebDriver refused a session because Allow Remote Automation is disabled. Safari rendering remains unverified. No macOS configuration was changed.
- The browser suite initially inherited the Phase 7 scratch screenshot location. V1.1 now routes its captures into a separate directory. The Git-tracked Phase 6 evidence and V1.0 commit and tag were untouched.
- The package remained unchanged across all 36 file paths and SHA-256 digests. Historical research files, simulation engines, IVE implementations and frozen data retain their baseline fingerprints in Git.

## Status

The local owner-review candidate is suitable for testing the integrated workflows. Some design targets remain partial, including browser-rendered TeX, granular service/energy history, full table exploration, and public release readiness. See the [acceptance matrix](V11_DESIGN_ACCEPTANCE.md). No merge, GitHub push, public login or deployment is part of the candidate.
