# GhostMiles V1.1 · owner review build

Development branch: `feature/product-redesign`. The local V1.0 reference is `v1.0.0-rc.1` at `9ab774b`. This review build remains separate from the stable branch. See the [acceptance matrix](../reports/V11_DESIGN_ACCEPTANCE.md) for outstanding requirements.

## Local launch

From an existing GhostMiles workspace with the pinned Phase 7 data:

```sh
cd /Users/jackgao/Desktop/GhostMiles
.venv/bin/python -m ghostmiles.web
```

Open [the research terminal](http://127.0.0.1:8766/). Stop the service with Ctrl+C. Data preparation and worker recovery remain documented in the [V1.0 runbook](RELEASE_V1.md). No frontend build, map credentials or external model key is required.

The frontend uses the existing native ES modules and local Python service. New JSON fields on historical responses expose reported P1/P2 mileage and geographic reference metadata. The separate registry endpoint `GET /api/v1/jobs/history` accepts `q`, `status`, `order` and `offset`. Each page contains at most 15 records. Previously supported routes and the Phase 7 worker lifecycle are retained.

## Evidence and asset boundary

County names, identifiers and internal points are derived from the U.S. Census Bureau TIGERweb California county table. The projection distinguishes rows in the selected filings from baseline county reference points. West LA continues to use existing modeled zone centers and simulated time-stamped movements. No street basemap or road geometry was added. [Census TIGERweb ACS26 source](https://tigerweb.geo.census.gov/tigerwebmain/Files/acs26/tigerweb_acs26_county_ca.html)

The design archive, runtime data, screenshots, browser binaries and experiment records remain local. Public redistribution and credential/history review are separate release gates. The Agent still uses offline rules. Both IVE versions retain their original mechanisms and experiment outputs.

## Verification commands

```sh
.venv/bin/python -m unittest discover -s tests
node tests/web_browser.cjs
```

With the server running, the browser test requires Playwright and a compatible browser. Set `GHOSTMILES_BROWSER=firefox` for Firefox. Set `GHOSTMILES_SCREENSHOTS` to a local output directory to preserve separate captures.

## Geographic update after the owner-review checkpoint

The Command Center, Fleet Simulation and Idle Value Lab now use a common local West LA street basemap. The upgrade is documented separately with the data, renderer, fallback, reproduction procedure and browser checks. See [West Los Angeles basemap](WEST_LA_BASEMAP.md).
