# Phase 5 · Offline GhostMiles research agent

## Executive summary

A bounded local research agent now runs historical queries and independently paired GhostMiles simulation studies. It interprets a controlled English question vocabulary, assembles an explicit plan, executes or reuses verified tool receipts, checks evidence, and writes a deterministic report. It can select a single disjoint exploratory follow-up while preserving the original study. It does not use a live LLM. The acceptance suite passed 12 of 12 specified workflow cases and the repository's 74 automated tests passed. A fresh replay reproduced the report bundles and normalized traces byte-for-byte, apart from timing logs.

## Architecture and authority

A single orchestrator owns budgets and evidence. The provider returns one typed intent and a confirmatory toggle, with no execution permissions. Historical queries use SQLite read-only mode and bind reporting dates. Simulation calls existing Phase 3, IVE 1.0 or IVE 2.0 components with bounded seed and scenario controls. Statistical analysis produces descriptive metrics, paired day estimates, bootstrap intervals, Wilson risk intervals, Pareto membership and fixed-policy outside fulfillment thresholds when applicable.

The registry records policy settings, fingerprints, seeds, runtimes and complete source outputs with immutable-by-key receipts. Progress is observable per completed cohort. Cancellation is cooperative. For each final report, the validator checks that receipts match the research plan, checks ledger identities and pairing, recalculates simulated statistics, and reconstructs every quantitative claim. It refuses changed values, units, interval, comparison baseline or unsupported review text under the report contract. This pipeline does not sign receipts or claim isolation against an attacker with the ability to rewrite the local project or registry. [Architecture](../docs/AGENT_ARCHITECTURE.md) · [Tool contracts](../docs/AGENT_TOOL_REGISTRY.md)

## Demonstration evidence

| Study | Actual checked finding | Status |
| --- | --- | --- |
| Historical CPUC | Reproduced 22,686,943 completed trips and mileage-weighted empty share 44.6012% across 21 reported months | Descriptive filing result |
| Single IVE 2.0 | One synthetic day with 83.54% passenger completion and 1,767.18 fleet miles | Insufficient for policy comparison |
| Demand shock | On 16 matched primary days, IVE 2.0 added 54.70 fleet mi/day versus IVE 1.0 (nominal 95% paired interval +17.84 to +90.74). Contribution changed by −$10.99/day (−$77.66 to +$58.59). | No clear overall policy winner |
| Baseline economics | IVE 2.0 added 135.33 fleet mi/day and +$69.60 modeled contribution/day versus Stay. Passenger threshold breaches occurred on 3 of 16 days. The fixed-policy outside fee threshold was $6.60 per displaced order. | Conditional synthetic outcome; no profit or service assurance claim |

The demand shock workflow added a separately labeled base-condition follow-up with eight new seeds. The report does not pool them or update the primary policy. A confirmatory intent disabled follow-ups. Some economic comparisons combine favorable receipts with unfavorable resource outcomes. The review refuses to infer operational superiority, real demand or emissions savings from those data. These are new agent-seed demonstrations and should not replace the locked Phase 4.5 estimates.

[Historical report](phase5/historical.md) · [Single-day report](phase5/single.md) · [Demand shock report](phase5/demand_shock.md) · [Economics report](phase5/economics.md)

## Verification and failure handling

The prespecified twelve cases comprised nine successful workflows and three expected rejections (ambiguity, unsupported real-world demand and manipulation). Each case was checked for intent, status, tool family and bundle validation. Additional automated tests verified missing input recovery, insufficient compute budget, cancellation before execution and after a complete cohort, stale cache detection, retry of a failed dependency, retention of primary results after a failed exploratory follow-up, reference/path/SQL boundary enforcement, and provider error redaction. All accessible local inputs and historical research remained unchanged.

The final executable workflows were replayed from a fresh registry. The accepted bundles, structured reports and normalized events matched. Timing logs are separated. A direct historical query took about 20 ms in the recorded evaluation, while simulation and validation workloads took seconds. These are stand-alone local measurements and not concurrent throughput claims. [Evaluation results](phase5/evaluation.json) · [Traces](phase5/example_traces.json) · [Method](../docs/AGENT_EVALUATION.md)

## Limitations and next boundary

Natural-language coverage is governed by a finite interpreter vocabulary. No local model runner was found on the command path, and no live endpoint was exercised. The injectable transport contract and redaction were verified with a mock. Concurrency leases, authenticated multi-user service, hard process interruption and unrestricted scientific planning are outside this implementation. Existing road, synthetic demand and cost limitations remain in force.

Phase 6 can build a UI against versioned job status, traces, receipts, reports and the existing Idle Value Map. Treat this as a local research service contract. Keep execution budgets, data transfer, signer identity and cancellation behavior explicit when adding network access. [Reproduction](../docs/AGENT_REPRODUCTION.md) · [Learning guide](../docs/LEARNING_GUIDE_PHASE5.md)
