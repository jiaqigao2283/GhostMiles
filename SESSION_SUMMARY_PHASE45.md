# GhostMiles Phase 4.5 · Research session summary

**Workspace:** `/Users/jackgao/Desktop/GhostMiles`
**Date:** December 5, 2026

## Scope and milestones

- Completed the read-only audit before implementation. Verified the CPUC aggregate in read-only SQLite and independently reproduced 22 representative Phase 4 scientific rows. Froze the old implementation and evidence at tag `phase4-reference-0b3b3ed`.
- Implemented a separate IVE 2.0 package. It fits a capped residual idle model, scores six action families against stay, enforces operational feasibility, uses a conservative zonal reserve screen and publishes explainable trace records.
- Ran two separate six-day development passes. Added an anti-churn margin after the first pass. Froze the upgraded implementation before evaluating independent seeds.
- Evaluated 1,600 locked runs across ten cases and 32 days per case, with fixed exogenous fingerprints. Published daily effects, risk and calibration, six ablation arms, Pareto outcomes and a service-equivalent outside carrier sensitivity.
- Audited all 1,600 ledgers and 320 case/seed groups. Replayed the entire evaluation and compared deterministic reports and trace bit-for-bit. Scientific outputs exclude host-dependent timings.

## Findings and falsification

IVE 2.0 increased base passenger completion by 0.84 percentage points and reduced mean all-request resolution by 24.37 seconds versus IVE 1.0. It added 71.39 fleet miles/day and 24.27 traction kWh/day, while delivering 3.84 fewer parcels. The paired contribution difference was −$4.46/day with a nominal 95% interval of −$36.51 to +$30.96. Both systems had 9/32 base service breaches. Combined stress yielded 10/32 v2 breaches, versus 1/32 for v1. The destination passenger positioning ablation outperformed the full v2 controller in both base contribution and mileage, and was not promoted after seeing the held-out data. The findings do not support a blanket policy upgrade.

Matching outside fulfillment in the base requires more than 12.55 hypothetically displaced outside miles per delivered order before the total-mileage point estimate turns favorable. This is a conditional threshold, not a real external network estimate. Real travel, legal curbs, environmental effects, enterprise costs, and service guarantees remain outside the evidence. A field-calibrated alternative with stable passenger protection has not been validated.

## Files

| File or directory | Purpose |
| --- | --- |
| `reports/PHASE45_AUDIT.md` and `reports/PHASE45_FINDINGS.md` | Frozen-reference audit, mechanisms, evaluation results and limitations |
| `ghostmiles/ive_v2/` and `configs/phase45/design.json` | Forecast model, policies, clock integration, benchmarks, diagnostics and static figures |
| `reports/phase45/` | Scientific replay artifacts, Wilson and bootstrap results, map, traces, charts, timings and receipts |
| `tests/test_ive_v2.py` | Empirical support, reserve, feasibility, fail-closed scoring and split checks |
| `docs/IVE_V2_*.md`, `docs/PHASE45_EXPERIMENTS.md`, `docs/RESEARCH_DIFFERENTIATION.md`, `docs/VALIDATION_AND_LIMITATIONS.md` | Formulation, architecture, reproduction, evidence and critical evaluation |
| `docs/LEARNING_GUIDE_PHASE45.md` | Foundations, core formulas, code reading, exercises and interview prompts |
| Root project documentation | Updated status, motivated decisions and unresolved scope |

## Verification and checkpoints

All **58 automated tests passed**. Independent checks verified passenger and parcel conservation, decomposed mileage, realized financial identities, matched demand and trace-choice optimality over the shortlist. The historical code, inputs and Phase 0–4 reports were preserved.

Local checkpoints: `16a5a70` audit and legacy freeze, `492071c` prespecified design, `9ca09a7` frozen implementation. The subsequent local delivery commit contains this summary and the held-out reports. No publication, paid API, production frontend or Phase 5 implementation occurred.

## Open work

Actual directed and turn-aware routing, hour-specific speed and curb validation, empirical external carrier substitution, and an independently calibrated service-level controller remain unvalidated. Longer distinct replications would be needed to certify rare service failure. Investigate a simpler charging-only or destination-value-free variant on a genuinely new evaluation split before using it to make decisions. Preserve the trace interface for future offline advisory agent research.
