# Reproducing the offline agent

Use the Python 3.12 virtual environment and the pinned Phase 1 SQLite and Phase 3 OD cache. If missing, follow the prior phase reproduction documents. A live CAMS fetch may return different geography.

```sh
.venv/bin/python -m ghostmiles.agent run 'Quarterly CPUC results 2025-01 to 2025-06'
.venv/bin/python -m ghostmiles.agent run 'Compare IVE 1 and IVE 2 under a demand shock' --format json
.venv/bin/python -m ghostmiles.agent.evaluation
.venv/bin/python -m unittest discover -s tests -v
```

Use the research job printed to stderr with inspect, trace, verify, bundle or cancel after the agent command. For a worker, use submit QUESTION and execute JOB separately. History returns recent jobs, receipt RECEIPT returns scientific evidence and reference idle_map retrieves the current synthetic map. Use explicit YYYY-MM month bounds in historical questions. A Confirmatory keyword freezes the primary study with no adaptive follow-up.

```sh
.venv/bin/python -m ghostmiles.agent simulation surge --policies stay ive1 ive2 --seeds 65080 65081 --vehicles 9
gzip -dc reports/phase5/demand_shock.bundle.json.gz | .venv/bin/python -m ghostmiles.agent verify-bundle
```

For a fresh replay, run the evaluation command with an alternate --output directory. It uses a fresh scratch registry. Report digests, normalized traces and portable bundles are reproducible with fixed inputs, code and runtime. Timing, UUIDs and live timestamps are not deterministic. No provider endpoint or external service is needed.
