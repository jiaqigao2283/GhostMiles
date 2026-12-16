# GhostMiles V1.0

An undergraduate data cleaning and analysis project investigating Waymo’s passenger-empty mileage, service growth, and fleet efficiency in California.

The website contains **Overview** and **Data Analysis**. It uses native JavaScript and SVG; Python and Pandas calculate period totals, weighted mileage ratios, Pearson correlation, and linear regression from a verified SQLite database. Correlation does not establish causation.

## Data and scope

The dataset contains 21 reporting months, January 2025–September 2026. Completed-trip counts cover completed rides. Vehicle mileage includes driving before accepting a ride, driving to pickup, and driving with a passenger.

Sources are [Waymo Driverless Deployment filings published by the CPUC](https://www.cpuc.ca.gov/regulatory-services/licensing/transportation-licensing-and-analysis-branch/autonomous-vehicle-programs/quarterly-reporting). Original URLs and SHA-256 fingerprints are pinned in [`data/real/sources.json`](data/real/sources.json). The analytical SQLite snapshot is included; large original ZIP files remain local and can be downloaded from the pinned manifest.

## Run locally

Python 3.11 or newer is recommended. From the repository directory:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-analysis.txt
.venv/bin/python -B -m ghostmiles.web --port 8766
```

Open [http://127.0.0.1:8766/](http://127.0.0.1:8766/). The server is local-only. Node is not needed to run the website.

## Directory guide

| Path | Purpose |
| --- | --- |
| `web/` | Overview, Data Analysis, SVG charts, styles, fonts and display images |
| `ghostmiles/` | Source validation, cleaning, analytical calculations and local API |
| `data/real/sources.json` | Original source URLs and file fingerprints |
| `data/derived/ghostmiles.sqlite` | Verified analytical database used by both pages |
| `sql/` | Schema and reproducible analytical queries |
| `configs/` | Geographic reference metadata |
| `tests/` | Cleaning, calculation, chart and browser verification |
| `docs/` | Data dictionary, database documentation and local test instructions |
| `reports/` | Research outputs and concise verification reports |
| `archive/` | Earlier page and map implementations retained for future work |
| `scripts/` | Source audit, display-image preparation and local verification tools |

## Reproduce and verify

```sh
# Download missing originals from pinned URLs, then verify and rebuild
.venv/bin/python scripts/audit_cpuc.py --download
.venv/bin/python -m ghostmiles.ingest
.venv/bin/python -m ghostmiles.analysis --skip-figures
sqlite3 data/derived/ghostmiles.sqlite < sql/research.sql
.venv/bin/python -B -m unittest discover -s tests -q
node tests/analysis_charts.cjs
```

Browser tests and local Lighthouse audits use development dependencies only. See [`docs/LOCAL_VERIFICATION.md`](docs/LOCAL_VERIFICATION.md) for setup and [`reports/LOCAL_VERIFICATION.md`](reports/LOCAL_VERIFICATION.md) for results and limitations. Optional static figures use `requirements-viz.txt`.

## Rights and privacy

This repository is private. It does not apply an open-source license to all contents. Data, photographs, fonts and geographic resources retain their respective terms; see [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md). Waymo media is used for this educational project with source credit. Public redistribution or commercial reuse requires a separate review.

Secrets, local server configuration, virtual environments, browser binaries, dependency caches, raw source ZIPs and generated browser/Lighthouse reports are excluded from Git. Exclusion does not delete local files. No GitHub Pages deployment is configured.
