# West Los Angeles basemap

Command Center, Fleet Simulation, and Idle Value Lab share one map component. The map displays named physical streets using latitude/longitude from U.S. Census Bureau 2025 TIGER/Line Roads for Los Angeles County. The underlying model still uses the unchanged Phase 3 routing cache and study-zone coordinates. Place labels are anchored at existing study centers and show approximate neighborhood context. They do not describe study-zone boundaries.

## Technology and data choice

- Leaflet 1.9.4 provides coordinate projection, camera controls, canvas road paths, SVG research overlays, keyboard markers and attribution. The BSD-2-Clause license is included beside the pinned distribution. Vendored text line endings and trailing whitespace are normalized. MapLibre GL JS is a viable option for a future tile-backed regional map. This bounded, static vector extract permits a smaller Leaflet integration with no WebGL or tile infrastructure. [Leaflet reference](https://leafletjs.com/reference-1.9.4.html) · [MapLibre GL JS](https://maplibre.org/maplibre-gl-js/docs/)
- The OpenStreetMap Foundation prohibits bulk downloads of public tiles for offline use and requires visible attribution when its tile service is used. This application uses Census roads and makes no OpenStreetMap tile or data requests. [OSMF tile policy](https://operations.osmfoundation.org/policies/tiles/)
- LA County CAMS provides authoritative geocoding centerlines and remains the pinned input for the simulation routing proxy. The inspected CAMS item identifies the provider and omits explicit redistribution terms. Its cache was left local and is absent from the new basemap assets. [CAMS portal](https://cams-lacounty.hub.arcgis.com/) · [Existing CAMS documentation](PHASE3_GEOGRAPHY.md)
- The displayed dataset is a geographically bounded derivative of U.S. Census Bureau roads. The national catalog identifies Census TIGER/Line road data as CC0. The map retains visible Census attribution and identifies the vintage. The extract is a research display with centerlines only. It contains no transit, building, live traffic, service coverage, or authoritative routing data. [Census source](https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.2025.html) · [Public-domain catalog record](https://catalog.data.gov/dataset/census-tiger-line-roads)

## Loading and controls

The pinned Leaflet files and both street assets are served by the loopback application. On first mount the map draws the bundled **245** arterial and highway paths immediately. A single same-origin request supplies **5,446** detail paths. The request has a 4.5-second limit. A failed detail request retains the major street map and updates the map status. No tile service, network basemap dependency, API key, or WebGL context is needed. The app itself still needs its local process.

The default view spans the West LA study context. Reset restores that default. Fit study region fits the modeled zone centers. Leaflet supports drag, touch/pinch, keyboard pan and zoom controls. The map uses theme-specific road and overlay styling.

The fleet view shows a map before a run is submitted. Playback places vehicles by linear interpolation between modeled zone centers, using the ledger's times and purposes. A dashed active-leg connection is an illustration of the simulation between its modeled endpoints. It does not follow the street lines. The selected vehicle displays recent passenger and parcel events where those movements exist in the ledger. Parcel arrival represents arrival at the modeled destination. Follow mode keeps the selected vehicle within the map viewport. The Idle Value Lab uses the published IVE exports, with a hollow marker for missing values and a filled marker for a numeric zero.

## Reproduce the street extract

Source archive SHA-256: `242425987631ce0edb0a41d447e73e6dca31432a9168f322fb55c1d00cf34871`.

```sh
mkdir -p data/derived/map-upgrade
curl -fL https://www2.census.gov/geo/tiger/TIGER2025/ROADS/tl_2025_06037_roads.zip \
  -o data/derived/map-upgrade/tiger-roads.zip
.venv/bin/python -m pip install --target data/derived/map-upgrade/build pyshp==2.3.1
PYTHONPATH=data/derived/map-upgrade/build .venv/bin/python scripts/build_west_la_map.py \
  data/derived/map-upgrade/tiger-roads.zip --output data/derived/map-upgrade/rebuilt
cmp web/geography/west-la-streets.json.gz data/derived/map-upgrade/rebuilt/west-la-streets.json.gz
cmp web/geography/west-la-fallback.js data/derived/map-upgrade/rebuilt/west-la-fallback.js
```

The parser retains the selected TIGER road classes and actual line segments within the documented bounding envelope, with edge connectors. Coordinates are rounded to five decimal places for display. The unmodified source archive is local. The rebuild reproduced both shipped assets byte for byte on the validated workstation.

## Validation

- Python: 85 tests passed. The added HTTP test decodes the fixed local asset, verifies route access and checks the sampled I-405 geometry near Westwood.
- Chromium and Firefox each passed `tests/web_geography.cjs`. Covered actual road pixels on all three pages, zoom, drag, reset, fit, pre-run rendering, selected marker clicks, event-ledger passenger and cargo movements, playback controls, IVE layers, keyboard zone selection, theme switching, narrow viewport, blocked detail and zero external requests.
- Chromium passed all nine existing browser workflow groups after integration. Safari WebDriver refused a session with remote automation disabled. No workstation setting was changed.

Local screenshots are under `data/derived/map-upgrade/chromium/` and `data/derived/map-upgrade/firefox/`. The automated test uses Playwright with optional `GHOSTMILES_BROWSER`, `BROWSER_BINARY`, `PLAYWRIGHT_MODULE`, `GHOSTMILES_BASE_URL` and `GHOSTMILES_SCREENSHOTS` settings.
