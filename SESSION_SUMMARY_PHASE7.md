# GhostMiles Phase 7 session summary

The Phase 6 baseline was `fdc5127`. The Phase 7 engineering checkpoints are `20fc5ed` for worker and HTTP reliability and `36503e4` for keyboard navigation and polling. The local annotated tag `v1.0.0-rc.1` identifies the final release verification commit.

- Backend: exclusive web-worker ownership, durable interrupted-job recovery, queued cancellation, unexpected-error finalization, stricter loopback HTTP handling, and a readiness endpoint.
- Browser: one polling chain per view with bounded retries, end-to-end recovery coverage, and screenshot output outside the tracked Phase 6 research evidence.
- Reproduction: eight verified source files, seven quarters independently rebuilt, identical SQLite and OD artifacts, and fresh deterministic outputs for both IVE versions on the same synthetic cohort.
- Verification: 82 passed Python tests, nine passed workflow groups each in Chromium and Firefox, and passing Python dependency checks. See the [verification report](reports/PHASE7_FINDINGS.md) for environment, metrics and limitations.

Key files are `ghostmiles/agent/registry.py`, `ghostmiles/web/service.py`, `ghostmiles/web/__main__.py`, `web/workspace.js`, `scripts/check_release.py`, `tests/test_release.py` and `tests/web_browser.cjs`. The [release runbook](docs/RELEASE_V1.md) contains launch, integrity and rebuild commands. The original research, IVE implementations and all contents of the reserved redesign directory were preserved. The V1.1 redesign remains deferred.
