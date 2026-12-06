# GhostMiles V1.2 local release candidate

Branch: `feature/simplified-product`. The local annotated tag `v1.2.0-rc.1` marks the verified four-page portfolio candidate. The eight-page geographic baseline is preserved at `v1.1-eight-page-map` (`604c0ea`). Existing release tags remain intact.

## Start locally

```sh
cd /Users/jackgao/Desktop/GhostMiles
.venv/bin/python -m ghostmiles.web
```

Open [the local application](http://127.0.0.1:8766/). Use Ctrl+C to stop the server. The [V1.0 runbook](RELEASE_V1.md) covers Python 3.12, analytical data preparation, worker recovery and verification. The default UI still uses local Leaflet and TIGER roads. The live localhost check returned HTTP 200 and `Cache-Control: no-store`. [Basemap provenance and rebuild](WEST_LA_BASEMAP.md)

## Public release gates

- **Project and third-party rights.** Choose an owner-approved project license. The bundled Leaflet license and TIGER attribution are present. Review third-party notices and rights for all remaining release assets before publication. [Basemap notices](WEST_LA_BASEMAP.md)
- **Data redistribution.** The source archive and derived SQLite remain local. Confirm redistribution terms for any CPUC report payload, derived release, and CAMS or derived routing payload before packaging. The current CAMS service provides access to centerlines. Its reuse wording remains unresolved for this release. [CPUC reporting](https://www.cpuc.ca.gov/regulatory-services/licensing/transportation-licensing-and-analysis-branch/autonomous-vehicle-programs/quarterly-reporting) · [CAMS](https://cams-lacounty.hub.arcgis.com/)
- **Sensitive information.** A limited pattern scan covered 322 unique historical blobs reachable at the audit point and reported no matches for the tested private-key markers and provider token formats. This scan is not a comprehensive secrets or privacy audit. Review tracked personal filesystem paths, Git author metadata, screenshots, and all refs before publishing.
- **Artifact size.** The largest reachable blobs in the audit were the Phase 4.5 and Phase 3 run CSVs, about 1.12 MB and 1.06 MB. No raw CPUC downloads, derived SQLite, CAMS caches or local job registries are tracked. Recheck the final publication bundle and retain source manifests.
- **Installation reproducibility.** The local pinned data, SQLite content and deterministic IVE replays verified successfully. Rehearse installation on a clean supported OS with no pre-existing data or credentials and finish a rights-reviewed reproducible demo bundle.
- **Scientific claims and acceptance.** Keep the filed data, modeled travel and simulated outcome distinctions. The published paired evidence includes uncertainty, trade-offs and conditions where advanced policies fail. Review portfolio wording and complete owner acceptance before release.

[Product scope and advanced routes](V12_PRODUCT_SCOPE.md) · [Acceptance evidence](../reports/V12_ACCEPTANCE.md)
