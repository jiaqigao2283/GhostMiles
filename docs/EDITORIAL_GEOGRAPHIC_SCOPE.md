# Geographic scope for the Overview

The reference boundary is a **5-mile radius** around the existing UCLA `campus` anchor at **34.071° N, 118.445° W**. Its diameter is 10 miles and its theoretical geometric area is **78.54 mi²**. The geometric area includes ocean and potentially inaccessible land. Continuous simulation coverage is limited to what the existing zone model represents.

## Geometry and modeled coverage

The ring draws 180 WGS84 forward-geodesic points at 2° bearing intervals, each 8,046.72 m from the anchor before rounding. The UCLA marker remains visible. Toggle the ring, extract coverage, and 10 modeled zone centers independently. The zone markers and coverage outline start off. The scale bar follows the map zoom.

| Modeled zone | Latitude | Longitude | WGS84 miles from UCLA |
| --- | ---: | ---: | ---: |
| UCLA campus | 34.071 | −118.445 | 0.000 |
| Westwood medical district | 34.067 | −118.446 | 0.282 |
| Westwood Village | 34.060 | −118.444 | 0.760 |
| Sawtelle | 34.039 | −118.442 | 2.212 |
| Brentwood | 34.053 | −118.471 | 1.940 |
| Century City | 34.058 | −118.415 | 1.940 |
| Westwood/Rancho Park | 34.036 | −118.425 | 2.671 |
| East Santa Monica | 34.028 | −118.478 | 3.517 |
| Beverly Hills civic area | 34.073 | −118.400 | 2.585 |
| Culver City downtown | 34.024 | −118.395 | 4.327 |

All anchors fall inside the circle. The most distant is **4.327 mi** from UCLA. The model keeps aggregate origin-destination distances. The route audit reconstructed one deterministic shortest path for each of 90 directed, distinct-zone pairs from the pinned CAMS data and matched the cached distances. The maximum reconstructed centerline vertex distance is **4.357 mi**. A conservative geodesic segment bound is **4.398 mi**, so the audited polylines and anchor connectors lie within the circle. The wider CAMS input envelope includes geography outside the circle. The reconstructed chains are a model audit. Observed Waymo routes, alternate shortest-path ties, and rendered street-level vehicle motion are outside its scope. [CAMS model inputs](PHASE3_GEOGRAPHY.md)

The scope change is editorial. Existing demand, routing, parking, charge initialization, scenario parameters, and published IVE findings remain attached to the same ten-zone model. Public filings describe reported California operations. The model generates its own synthetic passenger and delivery demand.

## Overview cartography

The Overview uses the existing Leaflet renderer with a larger, separate visual extract spanning **33.90–34.25° N and −118.73 to −118.18° longitude**. The extract covers the full 5-mile ring and the surrounding frame. Simulation and Findings keep their existing map data. Local assets contain **34,313 road paths**, **579 major-road fallback paths**, **165 water polygons**, and **347 park polygons**. The transparent reference overlay, labels and controls are interactive layers. The owner's illustration guided the palette and composition.

- Roads, near-shore geometry, water bodies and parks come from Census 2025 TIGER/Line Roads, Area Hydrography and Area Landmark files. The 2025 California cartographic boundary supplies offshore context beyond county hydrography with a conservative land buffer, retaining the detailed TIGER coastline near shore. Paths are clipped and simplified for display. These geographic layers are separate from the simulation network. [TIGER/Line](https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.2025.html) · [Cartographic boundary files](https://www.census.gov/geographies/mapping-files/time-series/geo/cartographic-boundary.2025.html)
- Relief is a locally shaded extract of two Mapzen Skadi elevation grids. Terrain data courtesy of the U.S. Geological Survey. Labels are positioned for legibility at the default scale, with selected major-road labels suppressed near place labels. Park colors mark published park polygons rather than a comprehensive land-cover classification. [Elevation archive](https://registry.opendata.aws/terrain-tiles/) · [Terrain attribution](https://github.com/tilezen/joerd/blob/master/docs/attribution.md)
- All map requests go to the local application. If the detailed-road response fails, the atlas retains regional major roads, relief, coast and parks. No runtime public tile service is required. Outside the clipped atlas there is no mapped detail.

## Reproduce

The build commands are optional. The app serves the checked-in extracts. The source archives used in the build are local and remain outside Git. GeographicLib, pyshp and Shapely are build dependencies, and NumPy and Pillow render the relief.

```sh
PYTHONPATH=data/derived/editorial/build .venv/bin/python scripts/build_editorial_scope.py
PYTHONPATH=data/derived/editorial/build .venv/bin/python -m scripts.audit_editorial_routes
PYTHONPATH=data/derived/editorial-refinement/build .venv/bin/python -m scripts.build_editorial_atlas \
  data/derived/map-upgrade/tiger-roads.zip data/derived/editorial-refinement/water.zip \
  data/derived/editorial-refinement/parks.zip data/derived/editorial-refinement/land.zip
.venv/bin/python -m scripts.build_editorial_relief data/derived/editorial-refinement
```

The road archive and attribution are documented in [West LA basemap](WEST_LA_BASEMAP.md). The extra inputs are [Los Angeles County area water](https://www2.census.gov/geo/tiger/TIGER2025/AREAWATER/tl_2025_06037_areawater.zip), [California area landmarks](https://www2.census.gov/geo/tiger/TIGER2025/AREALM/tl_2025_06_arealm.zip), [2025 state land geometry](https://www2.census.gov/geo/tiger/GENZ2025/shp/cb_2025_us_state_500k.zip), and the [N33W119](https://s3.amazonaws.com/elevation-tiles-prod/skadi/N33/N33W119.hgt.gz) and [N34W119](https://s3.amazonaws.com/elevation-tiles-prod/skadi/N34/N34W119.hgt.gz) elevation grids.
