# Offline research agent evaluation

The versioned suite in [evaluation.json](../configs/phase5/evaluation.json) covers nine successful named workflows and three intended rejections. It uses a fresh SQLite registry and calls the real CPUC database and simulation adapters. A case passes when it produces the expected status and intent, executes only the expected tool family, and its evidence bundle validates. The suite is a bounded acceptance specification, not a random sample of natural-language requests. The scenarios share fixed simulation seed families by design.

| Evaluation aspect | Measured evidence |
| --- | --- |
| Planning and tool choice | Historical and quarterly filters, single selected IVE, fleet policies, contribution/break-even, risk, demand shock, admission and version comparison |
| Numerical integrity | 22,686,943 filed completions and exact weighted share checked independently; ledger conservation, matched cohorts, analytical interval and direct policy re-evaluation |
| Scientific interpretation | Synthetic/observed labeling, insufficient one-day comparative evidence, paired version contrast, inconclusive claims, penalty and service risk trade-offs |
| Guardrails | Ambiguous and unsupported requests terminate without tool execution; fabricated results request rejected; report value/unit/baseline mutations and corrupted receipts fail checks |
| Recovery and persistence | Test for missing data, successful retry, failure after usable primary evidence, stale source fingerprint, before-run cancellation and cancellation after a cohort |
| Reproducibility | Two complete fresh evaluations compare portable bundle, Markdown, JSON, scientific digests and timestamp-normalized traces; timings excluded |
| Provider | Offline rules and injected mock transport validation only. Live/local LLM reasoning, multi-tenant security, and real fleet control were outside this evaluation. |

The agent asks no routine confirmation. Ambiguous intent returns guidance about the topic that must be specified. Existing question parsing is intentionally narrow and English-language. It is not designed to infer arbitrary custom experiments from ambiguous prose. The direct operator simulation command gives an explicit alternative with range-checked fields.

Performance logs are host-dependent and include cold feature preparation on the first simulation. Time results should not be used as server throughput. The maximum planned step, replication and policy counts are enforced by the service. Host scheduler, model timeouts and malicious file access are not security boundaries supplied by this prototype. [Actual case outcomes](../reports/phase5/evaluation.json) · [Operator reproduction](AGENT_REPRODUCTION.md)
