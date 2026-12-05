# Reproducing the IVE benchmark

Use the existing Python 3.12 virtual environment. The scientific engine uses the standard library. Install the repository's pinned visualization dependencies to regenerate the plots. Preserve the local Phase 3 CAMS snapshot. Check the fingerprints in the Phase 4 receipt and the Phase 3 road provenance file before reproducing.

```sh
.venv/bin/python -m ghostmiles.phase3.routing data/derived/phase3/cams-west-la.json.gz configs/phase3/west-la.json data/derived/phase3/od-miles.json
.venv/bin/python -m ghostmiles.ive.experiment
.venv/bin/python -m ghostmiles.ive.contrasts
.venv/bin/python -m ghostmiles.ive.plots
.venv/bin/python -m unittest discover -s tests -v
```

Use `--spec`, `--roads`, and `--output` to stage an alternate benchmark or replay. For figure and contrast generation against a replay, set `--folder`. Full scientific replay compares receipt, runs, paired effects, zone service, first quote records and Idle Value Map. Elapsed run time is machine dependent. For provenance, the receipt includes the road cache, effective OD matrix and benchmark config fingerprints. A fresh public CAMS download can change the geographic input. See the [data audit](PHASE4_DATA_AUDIT.md) for restrictions and intended interpretations.

A run or comparison CSV row describes a synthetic day or paired-day estimate. Revenue and costs are stipulated. All replication seeds and scenario changes in the main runs are in [benchmark.json](../configs/phase4/benchmark.json). CPUC observed data are not consumed by the IVE experiments.
