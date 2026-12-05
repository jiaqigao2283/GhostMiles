# Local API contracts

Base URL is `http://127.0.0.1:8766/api/v1`. Mutating requests use JSON objects and accept only local origins. Errors use `{"error":{"status":422,"message":"..."}}`. A queued job responds with status 202 and an ID. IDs are local registry identifiers.

| Method and path | Input | Response |
| --- | --- | --- |
| GET /health | None | Local readiness and active offline provider |
| GET /overview | None | Historical aggregates, policy labels, paired IVE effects, and recent jobs |
| GET /history and /history.csv | Optional `grain=month\|quarter`, `start`, `end` as inclusive YYYY-MM | Totals, series, and reporting coverage as JSON, or period rows as CSV |
| GET /provenance | None | Pinned CPUC source manifest |
| GET /benchmark | `phase=3\|45` | Frozen policy summaries, paired effects, and available violation estimates |
| GET /idle | None | Frozen IVE 1.0 and 2.0 opportunity tables, zone proxies, and outside-fulfillment sensitivity |
| GET /decisions and /decisions/{index} | Published tick index | Tick list and individual IVE 2.0 action trace |
| GET /library and /library/{id} | Approved document ID | Catalog or Markdown source |
| POST /plan and /agent | `{"question":"…"}` | Preview plan or enqueue offline research |
| POST /playback | `PlaybackRequest` fields | Enqueue a seeded simulation with event output |
| POST /experiment | `SimulationInput` fields | Enqueue a paired experiment |
| GET /jobs and /jobs/{id} | Optional job ID in path | Recent jobs or a persisted job with status and report |
| GET /jobs/{id}/events | Job ID | Ordered activity with sequence, state, and payload |
| POST /jobs/{id}/cancel | Empty JSON object | Cancellation acknowledgement |
| GET /jobs/{id}/report.json and /jobs/{id}/report.md | Terminal job ID | Manifest or report download |
| GET /receipts/{id} | Evidence digest | Recorded inputs, source hashes, payload and output digest |

Playback fields are `case`, `policy`, `vehicles` (6–24), `passenger_scale` (0.4–1.8), `delivery_scale` (0–1.8), `battery_kwh` (45–85), `chargers` (1–5), `mile_cost` (0.10–1.50 USD/mi), `hours` (6, 12, or 24), and `seed` (65000–99999). Scenario demand scales multiply the chosen preset. Fleet size, battery, plugs and non-energy cost take the submitted values. Parcel offers begin at the model's 08:00 window. Report drain can extend beyond the configured request horizon.

Paired experiments follow the existing Phase 5 `SimulationInput` contract and enforce at most 96 policy-days. The browser provides two policies, 1–32 independent days, consecutive seeds, and one scenario per submission. The first policy is the reference. Receipts separate run-level means and paired confidence intervals. Rates in JSON are fractions unless a metric explicitly identifies percentage-point units. Time fields carrying an `_s` suffix are seconds.

Terminal statuses include completed, canceled, incomplete and failed. An HTTP acknowledgement of cancellation means it was requested. CPU-heavy simulator work stops at a checkpoint shared with the scientific runner. Job IDs and receipt hashes can be saved for later retrieval. The web layer does not trust arbitrary path or SQL input.

### V1.0 readiness and recovery

`GET /readiness` returns HTTP 200 with `{"ready":true,"missing":[]}` when the required model and analytical files are present. Missing inputs return HTTP 503 and logical identifiers. `/health` remains a liveness endpoint. POST body framing requires a single Content-Length and UTF-8 JSON with unique keys and finite numbers. POST Origin, if present, must match the local Host exactly. Interrupted web jobs reach a durable terminal state on restart. Their activity trace records `worker_restarted`.
