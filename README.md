# GhostMiles V1.0

**Live website:** [ghostmiles.onrender.com](https://ghostmiles.onrender.com/) · [Overview](https://ghostmiles.onrender.com/#overview) · [Data Analysis](https://ghostmiles.onrender.com/#data)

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

Open [http://127.0.0.1:8766/](http://127.0.0.1:8766/). The local command binds to loopback; Render uses its assigned port and public hostname. Node is not needed to run the website.

## Directory guide

| Path | Purpose |
| --- | --- |
| `web/` | Overview, Data Analysis, SVG charts, styles, fonts and display images |
| `ghostmiles/` | Source validation, cleaning, analytical calculations and local API |
| `data/real/sources.json` | Original source URLs and file fingerprints |
| `data/derived/ghostmiles.sqlite` | Verified analytical database used by both pages |
| `sql/` | Schema and reproducible analytical queries |
| `configs/` | Geographic reference metadata |

| `docs/` | Data dictionary, database documentation and local test instructions |


| `scripts/` | Source audit, display-image preparation and local verification tools |

## Reproduce and verify

```sh
# Download missing originals from pinned URLs, then verify and rebuild
.venv/bin/python scripts/audit_cpuc.py --download
.venv/bin/python -m ghostmiles.ingest
.venv/bin/python -m ghostmiles.analysis --skip-figures
sqlite3 data/derived/ghostmiles.sqlite < sql/research.sql
```

Browser tests, development tooling and previous verification reports are preserved outside the active project in `~/Desktop/Ghost Miles Archive/cleanup-2026-12-16/`. Optional static figures use `requirements-viz.txt`.

## Rights and repository preparation

See `THIRD_PARTY_NOTICES.md` for data, photographs and font terms. Original datasets and the analytical database remain available locally. `.gitignore` excludes credentials, machine configuration and generated artifacts. No upload or deployment is performed by cleanup.

## Current folders

- `web/`: the two active pages, shared chart rendering, styles and necessary media.
- `ghostmiles/`: cleaning, reproducible analysis, statistics and local server.
- `data/`: original releases, source manifest and verified SQLite database.
- `sql/` and `configs/`: analytical queries, schema and geographic references.
- `docs/`: analytical database and field definitions.
- `scripts/`: source audit, upload checks, display-image preparation and the local server configuration.
- `.venv/`: the working local Python environment.
- `.git/`: original branches, tags, checkpoints and complete version history.

Obsolete implementations, tests, generated reports and development records are moved to the separate desktop archive. Checkpoints remain reachable in Git; an additional `git-history.bundle` in that archive allows recovery without rewriting the repository.

## Render Free Web Service

`render.yaml` specifies a Free Python web service, branch `main`, automatic deployment on commit, and a health check. Build: `pip install -r requirements-analysis.txt`. Start: `python -B -m ghostmiles.web`. Python: `3.12.14`. No paid database or persistent disk is needed: the verified read-only SQLite snapshot is included in Git. Connect the private repository through Render's GitHub integration. Keep the service instance type **Free**. Render may spin the free service down after inactivity.

Deployment verification (2026-12-16): the live service uses **Auto-Deploy: On Commit**, confirmed in Render Settings → Build & Deploy by the account owner. The repository tracks `main`. Successful pushes trigger a new build; the site may briefly show a startup screen when the Free instance wakes from inactivity.
