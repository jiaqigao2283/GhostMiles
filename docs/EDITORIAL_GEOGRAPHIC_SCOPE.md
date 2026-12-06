# Geographic scope for the Overview

The proposed reference area is a circle with an **8-mile radius** around the simulation's existing `campus` anchor at **34.071° N, 118.445° W**. Its diameter is 16 miles and its theoretical geometric area is π × 8² = **201.0619 mi²**. The area includes ocean and potentially inaccessible land. It describes a geographic reference, with operational coverage limited to the existing model's zones and modeled connections.

## Geometry and coverage

The displayed ring uses 180 WGS84 forward-geodesic vertices at two-degree bearing intervals, each 12,874.752 m from the UCLA anchor. Leaflet projects these vertices and the existing real streets together. The green rectangle shows the TIGER/Line street extract envelope. The dots show the existing modeled zone anchors. Use **Fit modeled zones** to examine their local streets. **Reset view** restores the full reference circle. The local major-street fallback remains available if the detailed data request fails. [Street data and license](WEST_LA_BASEMAP.md)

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

The 10 anchors span latitudes 34.024–34.073 and longitudes −118.478 to −118.395. The street extract envelope spans latitudes 33.981–34.107 and longitudes −118.537 to −118.361. The reference ring reaches about 33.95493–34.18707 and −118.58448 to −118.30552, beyond the street envelope in every cardinal direction. The envelope identifies where display streets were sampled. It is not a street-network completeness measure. The route-proxy CAMS envelope is a separate input covering approximately −118.520 to −118.380 and 33.993 to 34.093. Existing route distances do not establish the locations of actual vehicle movements. [Phase 3 geography](PHASE3_GEOGRAPHY.md)

## Modeling impact

The Phase 3 scenario defines the same ten zones, peak windows, parking allocation, charge settings and depot behavior as before. The seeded demand generator draws synthetic requests across those zone IDs. The experiment tool installs the pinned CAMS-derived origin-destination distances. Playback interpolates movements between the same anchors. The new overlay is independent of demand, routing, vehicle initialization, charging, experiment parameters and historical results. Filed observations cover reported California operations, with no inference about trip activity in the proposed circle.

A future operational model spanning this area would first require a defensible drivable domain and expanded routing coverage, including coverage and connectivity checks. The scenario would then need new zones or a finer demand representation, new origin-destination and travel-time inputs, demand assumptions, validated parking and charger placement, and comparable fleet initialization. Results would require a separate paired experiment suite with new validation targets and baselines. The published Phase 4.5 findings still refer to the existing West LA zone model.

## Reproduce

```sh
.venv/bin/python -m pip install --target data/derived/editorial/build geographiclib==2.1
PYTHONPATH=data/derived/editorial/build .venv/bin/python scripts/build_editorial_scope.py
```

GeographicLib is a build-only dependency. The browser serves the checked-in geometry directly.
