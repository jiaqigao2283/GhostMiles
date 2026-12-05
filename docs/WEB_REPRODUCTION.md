# Reproduce the local application

From the project directory, start the existing validated workspace with:

```sh
cd /Users/jackgao/Desktop/GhostMiles
.venv/bin/python -m ghostmiles.web
```

Open [the local research terminal](http://127.0.0.1:8766/). Stop the service with Ctrl+C in its terminal. A port conflict can be resolved by passing `--port 8767` and opening that port. Standard operation uses Python 3.12 and bundled web modules, with no frontend build step. To prepare a fresh checkout with the original research inputs:

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-viz.txt
.venv/bin/python scripts/audit_cpuc.py --download
.venv/bin/python -m ghostmiles.ingest
.venv/bin/python -m ghostmiles.phase3.fetch_roads data/derived/phase3/cams-west-la.json.gz
.venv/bin/python -m ghostmiles.phase3.routing data/derived/phase3/cams-west-la.json.gz configs/phase3/west-la.json data/derived/phase3/od-miles.json
.venv/bin/python -m ghostmiles.web
```

The data audit can download roughly 304 MB of pinned public CPUC files. Use the existing cache whenever available. The CAMS source changes independently, so a fresh snapshot can yield different OD values. Keep the validated road cache local. The agent and UI use the local Phase 5 registry under `data/derived`. If history or simulation fails with missing inputs, build the relevant database or OD cache before retrying. Pinned charts, benchmarks and opportunity tables are versioned research artifacts.

Suggested verification: filter Data Intelligence to 2025-Q1 and save the CSV. Run a six-hour Stay and Wait scenario, inspect the timeline and reset it. Select IVE 1.0 and IVE 2.0 in Idle Value Lab to browse published maps and an action trace. Open Research Agent, choose **Use example**, review the plan, and run it. Follow a receipt from the report and retrieve the same job in Experiment Studio.

```sh
.venv/bin/python -m unittest discover -s tests
node tests/web_browser.cjs
```

The second command assumes the loopback server is running and Node can resolve Playwright with Chromium installed. For an existing installation, set `PLAYWRIGHT_MODULE` to its module path and `CHROME_BINARY` to an installed Chromium executable. The run records local jobs and overwrites the Phase 6 screenshot examples.
