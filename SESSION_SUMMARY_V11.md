# V1.1 owner review session

The V1.1 review build lives on `feature/product-redesign`. The stable local reference remains `v1.0.0-rc.1` at `9ab774b`. The local annotated tag `v1.1.0-rc.1` identifies the review candidate. Ownership and acceptance remain with the project owner.

## Work and results

The native frontend now has compact layouts and shared accessible chart primitives. The eight pages integrate filed data analysis, real simulation playback, frozen IVE layer and sensitivity analysis, paired policy benchmarks, offline research activity, durable experiment browsing, and the approved research corpus. The main implementation is in `web/`, with bounded data additions in `ghostmiles/web/`, registry pagination in `ghostmiles/agent/registry.py`, and the TIGERweb geographic reference in `configs/v11/`.

84 Python tests passed. Chromium and Firefox passed 9 workflow groups each. Safari WebDriver is disabled. Before-and-after images, browser workflow captures, and verification logs are under `data/derived/v11/`. Open the [acceptance and traceability matrix](reports/V11_DESIGN_ACCEPTANCE.md) for screenshot pairs and outstanding requirements.

## Start and review

Follow the [local release notes](docs/V11_RELEASE_NOTES.md) for launch and verification. Review the [findings](reports/V11_REDESIGN_FINDINGS.md) and the page-by-page commits between `v1.0.0-rc.1` and `v1.1.0-rc.1`. Original research and the 36-file design archive were preserved. Public redistribution and the remaining fidelity and accessibility gaps require a separate review before merge.
