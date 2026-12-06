# GhostMiles progress

## 2026-12-05

- **Phase 0 checkpointed** in local Git. The source ZIPs, release template, original audit and findings were preserved.
- **Phase 1 verified** with an independent build from raw archives, equal field disclosure profiles, all seven quarterly completed-trip tie-outs, and a byte-identical SQLite rebuild across worker counts. Seven tests passed in the Phase 1 development checkpoint.
- **Phase 2 verified** with a discrete-event engine, configurable geography and resources, a CLI and seeded paired-seed experiments. Five variants ran on 12 synthetic days each. The full data and simulation suite passed. See [session details](SESSION_SUMMARY.md).

- **Phase 3.1** independently audited the Phase 2 checkpoint and added drained-cohort measurement, expiry-aware resolution, and warm-up boundary tests. See [scientific audit](reports/PHASE3_AUDIT.md).

- **Phase 3.2** built a ten-zone LA County street-distance cache with snap and connectivity validation. Public OSM endpoints were unavailable for this extract. See [geographic methods and limitations](docs/PHASE3_GEOGRAPHY.md).

- **Phase 3.3** implemented gamma-Poisson demand scenarios and a fit/tune/test forecasting split. The held-out test favors a seasonal model and a modest causal adjustment. See [demand and forecast methods](docs/PHASE3_DEMAND.md).

- **Phases 3.4–3.5** implemented independent idle controls, nearest-pickup dispatch retained for all policies, and exact small min-cost flow with a bounded fallback. Verified policy admission and checked solver optimality against exhaustive tiny cases. The legacy 60-run suite reproduced byte-for-byte. See [formulation and architecture](docs/PHASE3_OPTIMIZATION.md).

- **Phase 3.6** evaluated 2,160 locked synthetic runs, with independently paired-day confidence intervals and a bounded scaling probe. Rebuilt the route matrix and repeated the complete scientific benchmark with byte-identical results.
- **Phase 3.7** delivered the integrated research paper, scientific audit, methodology documents, results, and publication-ready figures. The full automated validation suite passed. [Phase 3 session summary](SESSION_SUMMARY_PHASE3.md)

- **Phase 4 IVE research checkpoint:** Built sequential parcel custody, empirical idle-window estimation, risk and valuation screens, matched system accounts and a versioned Idle Value Map. Reviewed 1,200 simulations. Measured route/traffic validation, best-action opportunity estimation and external carrier counterfactuals remain open. See [Phase 4 summary](SESSION_SUMMARY_PHASE4.md).

- **Phase 4.5 development freeze:** preserved original Phase 4, ran two six-day development passes, and added a $1.20 minimum modeled nonparcel gain to reduce one-step relocation churn. Primary service tolerances and evaluation seeds were unchanged. Frozen evaluation follows.

- **Phase 4.5 evaluation and falsification:** reproduced the locked 1,600-run outputs and audited 320 paired case-days. Full IVE 2.0 improved some passenger metrics but added miles in every tested cell. Compound stress increased threshold breaches. The positioning ablation exposed a simpler candidate for future study, held apart from promotion or tuning.

- **Phase 5** integrated typed local tools, bounded research planning, receipt-backed reports and an offline interpreter. Preserved the Phase 0–4.5 research files and both IVE policy implementations. See [session summary](SESSION_SUMMARY_PHASE5.md).

## Phase 6 · Local research terminal

Connected eight pages to the analytical database, frozen research outputs, simulator, and offline agent. Reviewed desktop and mobile screens in Chromium. Verified a filtered CSV download, event-backed playback, IVE map and trace review, plan approval, evidence outputs, a paired experiment, persisted job retrieval, and cooperative cancellation. See the Phase 6 findings for limits of this release.

## Phase 7 · V1.0 local release candidate

Added web-worker recovery and exclusivity, stricter HTTP parsing, readiness reporting and bounded retries for browser polling. Rebuilt CPUC and routing outputs in isolated paths and reproduced IVE results on a shared cohort. The evidence, browser coverage and remaining limitations are in the Phase 7 report.

## V1.1 · Product redesign owner review

Implemented eight research workspaces on `feature/product-redesign` and preserved the V1.0 tag and original design package. See the V1.1 traceability matrix for checked behavior, visual references and outstanding acceptance items.

## V1.2 · Local release candidate

The four-page interface and all four Idle Value Lab sections were verified at the owner-facing loopback address. Chromium and Firefox passed the product, geographic, and existing end-to-end suites. The scientific corpus, engine, and backend remain unchanged. See [acceptance](reports/V12_ACCEPTANCE.md).
