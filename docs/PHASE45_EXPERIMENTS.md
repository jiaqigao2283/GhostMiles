# Reproducing IVE 2.0

Use the same Python 3.12 environment and retained Phase 3 road snapshot. The benchmark uses only the standard library. In the repository root run:

```sh
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python -m ghostmiles.ive_v2.benchmark --development --output data/derived/phase45-dev
.venv/bin/python -m ghostmiles.ive_v2.benchmark
.venv/bin/python -m ghostmiles.ive_v2.diagnostics
.venv/bin/python -m ghostmiles.ive_v2.plots
```

Development never writes to the default report folder. Training seeds are 61000–61023, development seeds 62000–62005 and evaluation seeds 63000–63031. Passenger count forecasting retains distinct Phase 3 training and tuning splits. The fixed-grid stopping criterion is completion of all 32 days in ten conditions. At a 50% event rate, a Wilson 95% half-width with 32 days is around 16 percentage points. Even zero violations would leave a roughly 11% upper bound. This is enough to test large differences and expose failures, insufficient to certify a low operational breach probability. Daily differences use 1,500 shared-seed bootstrap resamples, nominal and unadjusted. Do not treat an interval crossing zero as proof of equivalence.

The preregistered daily threshold is more than 1 percentage point lost passenger completion or more than 30 seconds worse all-request resolution versus Stay. Tabs for 0.5 and 2 pp change only the completion tolerance for descriptive sensitivity. Resource changes apply to all policies within a scenario. Passenger and parcel fingerprints cover complete pre-generated orders and handling outcomes. Across scenarios, altered distributions can change draw alignment. Whole-day replications, not individual orders or availability landmarks, are the inference units.

The basic fleet boundary counts all modeled movements and reports unmet offers. A wider sensitivity assumes a first-order external replacement for every internally unserved parcel. Both policies provide equal nominal fulfillment in that sensitivity. Costs and external mileage are swept; no hidden assumption is added to the base result. Energy figures remain modeled traction within the robotaxi fleet. No external emissions model is applied.

Use `--output` to direct a replay into a fresh local path. Compare deterministic reports and compressed trace. Timings are machine dependent. The source fingerprint is from the original local road snapshot; a new fetch may drift. For the old experiment use the documented Phase 4 CLI or the freeze tag. Historical Phase 4 files are unchanged.
