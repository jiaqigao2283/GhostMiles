# Third-party data and resource notices

Reviewed 2026-12-15 for the private GhostMiles V1.0 repository. This is a source-and-terms record, not a blanket license grant. The project does not claim endorsement by Waymo, the CPUC, or UCLA.

## CPUC / Waymo deployment data

- [Original quarterly reporting page](https://www.cpuc.ca.gov/regulatory-services/licensing/transportation-licensing-and-analysis-branch/autonomous-vehicle-programs/quarterly-reporting)
- [CPUC Conditions of Use, Ownership](https://www.cpuc.ca.gov/about-cpuc/conditions-of-use)
- Pinned downloads and checksums: `data/real/sources.json`.

The CPUC says its information is generally public domain unless otherwise indicated, while explicitly distinguishing copyrighted third-party material. Waymo filings are third-party submissions; no specific MIT, CC, or other open-data license was identified for these files. Do not relabel all filings as public domain or MIT-licensed.

The private repository contains aggregate analytical data and derived summaries with provenance. Original ZIP releases stay local and are retrieved from the official pinned URLs when reproducing source validation. SQLite schema review found aggregate periods, tract counts, disclosure profiles and source metadata, not passenger names, contact details, credentials or individual trip routes.

## Wikimedia photographs

Author: **9yz**. License: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

- [Front Quarter View 01](https://commons.wikimedia.org/wiki/File:Waymo_Jaguar_I-Pace_-_Front_Quarter_View_01.jpg): original `hero-quarter-01.jpg` and its resized WebP display derivatives. Full composition retained.
- [Front Quarter View 03](https://commons.wikimedia.org/wiki/File:Waymo_Jaguar_I-Pace_-_Front_Quarter_View_03.jpg): `front.webp` and `front-small.webp`; resized, encoded as WebP and cropped by the page where used.

Keep author, original source, license link and modification notices in the page credits and alongside redistributed assets.

## Waymo media

The interior photograph and its WebP display derivatives originate from [Waymo Media Resources](https://waymo.com/media-resources/). The page permits press and educational use with the credit **Source: Waymo** and directs commercial-use inquiries to Waymo. This is not a CC BY or MIT license. Source credit remains visible in Overview. The large downloaded original stays local; educational display derivatives are included.

## Font

The Newsreader font uses the SIL Open Font License 1.1. Preserve `web/editorial/media/NEWSREADER-OFL.txt` with the font file.

## Geographic and archived assets

Census geographic references retain links in `configs/v11/california-counties.json` and the archived implementation. Archived map/study assets preserve their original attribution context where available; this review does not grant new rights to unidentified archived assets. Keep this repository private and review these assets individually before any public redistribution.

## Development dependencies

Playwright is Apache-2.0 licensed and Lighthouse is Apache-2.0 licensed. Their transitive dependencies retain their own notices, including Lighthouse's MPL-2.0 axe-core testing engine. They are development tools and are not served by the website. Exact versions and integrity hashes are pinned in `pnpm-lock.yaml`.

## Project code

No new blanket software license is granted by this private upload. Third-party rights are unaffected by repository privacy. A future public release needs an explicit project-code license decision and a renewed data/media review.
