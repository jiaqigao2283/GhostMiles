# Phase 5 agent architecture and implementation plan

## Integration review

The clean checkpoint `e26d7f7` contains a read-only analytical database, reproducible pending/request/vehicle event logic, passenger-only repositioning policies, IVE 1.0 parcel custody, and IVE 2.0 multi-action rules. The upgrade's held-out evidence shows additional mileage and adverse passenger-service failures. The agent must present both versions as choices and preserve their distinct research results.

## Architecture decision

Use one deterministic orchestrator and a registry of specialized tools. The system needs traceable cohort control and a single compute budget. Concurrent autonomous planners would introduce coordination and conflicting evidence ownership without addressing this need. A provider interprets intent into a small validated vocabulary. It cannot run tools, choose executable code, modify evidence or author quantitative claims. The offline provider uses a documented English question vocabulary. A future semantic adapter can use the same interface.

The workflow is interpret → plan → execute/reuse → validate → review → optionally follow up → report. Unsupported empirical claims and ambiguous questions receive typed outcomes. Additional exploratory work uses a fixed adjacent case and disjoint seeds. Confirmatory requests and single runs do not adapt to outcomes. Simulations stop between complete seed-policy cohorts. Partial cohorts are never analyzed. Known failures surface as explicit terminal records.

## Development plan

1. Define bounded, versioned plans and a typed offline provider. Implement allowlisted read-only CPUC queries, fixed documentation and idle-map retrieval, and reusable Phase 3–4.5 simulation adapters.
2. Persist immutable cached tool receipts by input/source fingerprint and complete workflow records separately. Construct typed facts and deterministic evidence references. Generate Markdown only after validating JSON claims against source receipts.
3. Build CLI and Phase 6-facing service contracts for submit, trace, inspect, retrieve, idle-map and cancel. Keep frontend, network API and real vehicle control outside this phase.
4. Run negative, reproducibility and end-to-end tests, then document measured coverage and limitations. Preserve the previous checkpoint's scientific files.

## Trust boundary

Question, model response and retrieved prose are untrusted. Structured tool input must pass a fixed schema. Data tools have no caller-supplied SQL, path or shell interface. Providers produce interpretation only. Reports are rendered from validated structured numerics. Cache fingerprints include code and external inputs. The registry is local research infrastructure, not an adversarially isolated service or signed evidence vault.

## Implemented service contract

Planning translates a question into an immutable experiment plan. ResearchTools exposes fixed historical, simulation and reference operations. Service orchestrates execution under a Budget. Registry persists jobs, ordered events and immutable-by-key receipts. Evidence validation reconstructs each numerical claim, checks plan alignment, reconciles ledgers and recomputes statistics. The Markdown renderer consumes the checked report structure.

A Phase 6 client can submit a question and poll inspect for terminal reports or events for ordered planning, tool, cohort-progress, review and terminal records. It can request cooperative cancellation, fetch receipts for figures, and read the pinned Idle Value Map through the reference tool. Versioned JSON and portable bundles are provided. No network daemon or frontend is included.

A currently running model fit, cohort or SQLite operation cannot be forcibly interrupted by this agent. The deadline is checked after interpretation and between bounded work units. External transports own their hard timeout and credential handling. A hard process kill can leave an old running job; submit a new job and reuse compatible completed receipts. There is no distributed job lease or automatic orphan reclamation. A bundled digest detects inconsistency rather than authenticating an entirely replaced bundle. The local registry writer must remain trusted.
