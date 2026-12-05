# GhostMiles V1.0 release candidate

## Scope

This is a single-user local research release. It integrates the Phase 6 terminal with the pinned Phase 0–5 research and keeps both Idle Value Engines available. Keep the Python service bound to loopback. The `redesign/` directory is reserved for V1.1 and is outside the V1.0 candidate.

## Run on an existing workspace

```sh
cd /Users/jackgao/Desktop/GhostMiles
.venv/bin/python -m ghostmiles.web
```

Open [the local terminal](http://127.0.0.1:8766/). Stop the terminal process with Ctrl+C. Pass `--port 8767` if the default port is occupied by an unrelated process. A second web worker using the same registry is rejected even on a different port. Stop the first GhostMiles worker before restarting.

Run the following check to distinguish a listening server from required data presence.

```sh
curl --fail --show-error http://127.0.0.1:8766/api/v1/readiness
```

`/api/v1/health` checks liveness and identifies the configured offline provider. `/api/v1/readiness` checks file presence for the analytical DB, road cache and model configurations. The standalone release verifier tests integrity and reproduction. See the [source setup](WEB_REPRODUCTION.md) for a fresh environment. The original CAMS snapshot and exact OD cache must stay local. The public endpoint may return a newer snapshot.

## Rebuild without replacing existing research data

```sh
mkdir -p data/derived/phase7
.venv/bin/python -m ghostmiles.ingest --db data/derived/phase7/rebuilt.sqlite
.venv/bin/python -m ghostmiles.phase3.routing data/derived/phase3/cams-west-la.json.gz configs/phase3/west-la.json data/derived/phase7/od-miles.json
cmp data/derived/phase3/od-miles.json data/derived/phase7/od-miles.json
.venv/bin/python -m scripts.check_release --rebuilt-db data/derived/phase7/rebuilt.sqlite
.venv/bin/python -m unittest discover -s tests
```

The verifier checks the original CPUC manifest files, pinned road digests, SQLite integrity and SQL content, and fresh IVE replays outside the evidence cache. It uses no network. It does not imply that every research result was recalculated in this phase.

## Browser checks

With the server running and a resolved Playwright module, run `node tests/web_browser.cjs`. The default browser engine is Chromium. Set `GHOSTMILES_BROWSER=firefox` to use the Playwright Firefox installation. `CHROME_BINARY` may point to an existing Chrome install for Chromium runs. `PLAYWRIGHT_MODULE` can identify an existing Playwright module. Test screenshots are written under `data/derived/phase7/screenshots` by default. Override them with `GHOSTMILES_SCREENSHOTS`. The browser tests create local experiment records.

## Recovery and security model

A restarted web worker atomically finalizes its abandoned queued and running jobs as incomplete or canceled. It retains their lifecycle records and prior completed reports. Resubmit an interrupted question or scenario if needed. Compatible completed tool receipts may be reused. Jobs submitted by the CLI are outside the web recovery scan. A local advisory file lock prevents simultaneous web workers from claiming the same registry.

The service checks the Host header and validates any POST Origin against the exact local origin. It validates JSON framing, size and content, uses an explicit file catalog and parameterized read-only analytical access, and enforces bounded worker capacity. Local HTTP access is trusted within the workstation. The worker lock relies on POSIX file locking. Windows is outside the validated setup. The service has no user authentication, hard multi-process isolation, remote deployment hardening or guarantee against a malicious local client. A running simulator can cancel only at its existing checkpoints.
