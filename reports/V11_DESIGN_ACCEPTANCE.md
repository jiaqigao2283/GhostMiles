# V1.1 design traceability and owner review

This matrix compares the implementation with the written handoff, the approved visualization reference, the second interactive reference, and the original screenshots. Owner acceptance is pending for every page. Browser tests verify the working application. Requirements listed as partial need separate acceptance or further implementation.

| Design requirement | Implementation and verification | Remaining difference |
| --- | --- | --- |
| Global navigation and evidence system | Persistent desktop sidebar, keyboard-operated mobile menu, skip link, light/dark tokens, compact research layouts and observed/proxy/synthetic labels. Verified navigation, keyboard and theme controls in the browser suite. | No desktop collapse control or formal assistive-technology audit. |
| Shared chart interactions | Responsive plots, axes, keyboard-focus details, selected marks, interval plots and textual fallback. | Review readability on small intermediate viewports and with screen readers. |
| CC · question, KPI and composition | Source-backed 44.60%, 68.9M empty miles, completed trips and months. Composition uses exact total and empty mileage. | Completed trip count appears beneath its compact value. |
| CC · West LA, trend, IVE | Schematic study centers, history plot and real paired IVE estimates with uncertainty. | No live/service polygon layer. |
| CC · recent experiments | Real job title, UTC timestamp, status, ID and durable link. | Recent cards do not embed a numeric result summary. |
| DATA-001 · time-series, growth and moving average | Filed monthly/quarterly series, selectable metrics, exact table/CSV, descriptive growth and trailing three-period weighted empty share. | No dedicated anomaly detection or simultaneous overlaid dual-axis chart. |
| DATA-002 · mileage components | SQLite P1, P2 and P3 components, exact composition and tests for reconciliation. | The overview donut groups P1 and P2. Their individual values appear in Data Intelligence. |
| DATA-003 · period comparison | Two independent ranges, each range's aggregate ratios, difference in percentage points and JSON export. Browser exercises results. | An overlapping-window warning is absent. |
| DATA-004 · geographic coverage | TIGERweb county codes, names and internal points, selected period tract-month coverage, accessible table fallback. | County-point coverage replaces a polygon choropleth. Points indicate filing coverage only. |
| DATA-005 · automated insight | Deterministic first-to-last absolute and share changes with descriptive context. | No automated anomaly score. |
| DATA-006 · signature lab | Variable selectors, dates, three presets, exact plotted inputs, month labels, trend checkbox, r, R², n, relationship, slope/equation, scope export and descriptive caveat. Browser tests compare against an independent raw-sum correlation formula and checked missing/small/constant cases. | Labels are thinned by omitting inline period names at more than 12 points. Exact period remains available by hover or focus. |
| DATA-007 · table/export | Filtered rows, scrollable tables, date fields, historical CSV, data dictionary and source manifest. | Full interactive column sorting/search is open. |
| SIM · map issue and controls | Existing playback reproduces event movements after a successful run. V1.1 adds a pre-run geography preview, map-first layout, collapsible advanced settings and single-step operation. Browser runs actual replay and tests Play, Pause, scrub, selected vehicle and Reset. | Owner's original display issue was not independently reproduced. No street basemap, live GPS or policy routing overlay. |
| SIM · event and battery display | Vehicle position from simulation legs, distinct movement-purpose colors, current state and destination, initial energy and completed-leg traction. | Live simulated state of charge, recharge timeline, and playhead-synchronized aggregate KPIs are unavailable in this interface. |
| IVE-MAP · layers and linked inspection | Value, shortage risk, survival and feasible-support controls, selected zones from map or selector, distinct unavailable marks, intervals and quoted metrics. | Marker colors encode metric family/sign and size encodes magnitude. No polygon surface. |
| IVE-BE · economic and mileage break-even | Sliders, exact stored grid means, affine interpolation justified by the Phase 4.5 frozen-policy equations, zero line, break-even marker and moving selection. | Slider chart displays means. The published interval grid remains in research evidence. |
| IVE · decisions | Frozen ticks, action/vehicle/reason filters, physical and policy checks and recorded model components. | Action visibility depends on what was recorded in the selected tick. |
| BENCH-RISK · protection | Horizontal ranked bars and whiskers, exact rates/denominators, 1 pp or 30 s rule and Stay reference. IVE result reconciles to 9/32. | Rows include published ablations. |
| BENCH-PARETO · trade-off | Selectable mile/completion points, explicit two-objective frontier, exact axis values. | Frontier is a descriptive projection and may differ from the published multimetric frontier. |
| BENCH · forest and ablation | Metric and comparator controls, nominal intervals, zero line, ablation filter, research tables and evidence export. | No separate effect-of-removal calculation where the source comparison lacks that comparator. |
| AGENT-01 · execution workspace | Offline rules disclosure, actual plan with metrics, assumptions, seeds and execution limits, explicit approval, actual tool activity and cancellation. | No live model or elapsed-time tracking. |
| AGENT-02 · report | Verified claim table, paired interval plot by metric, recommendations, evidence receipts and JSON/Markdown export. | No live-language-model report. |
| EXP-01 · registry and workload | Real paginated registry, search/status/order, distinct IDs and timestamps, form budget, validation and preserved Phase 7 recovery. | No grouping by configuration fingerprint or independent scenario selector on the registry. |
| EXP-02 · comparison and reproduction | Means, paired intervals, per-seed difference plot from actual rows, Markdown/JSON evidence, per-day CSV and load-original-config action. | Reproduction form only supports two policies with consecutive seeds. Native manifests remain available for other configurations. |
| LIB-01 · approved corpus and navigation | Categorized searchable allowlist, article/outline panes, original path and Markdown download. Browser verifies Phase 0 table and safe handling of raw HTML and unsafe links. | Title search only. Relative links resolve for documents on the same approved allowlist. |
| LIB-01 · formatted source | Semantic headings, lists, emphasis, tables, blockquotes and code, preserving original source. | Basic inline notation preserves expressions as accessible text. Full TeX, footnotes, nested lists and advanced Markdown remain open. |

## Visual evidence

Screenshots in `data/derived/v11/before/` and `data/derived/v11/after/` use the same 1440 × 1000 browser viewport and page filenames. The before set was captured on the untouched V1.0 reference before modifying application code. Both standalone interactive references were opened locally and captured under `data/derived/v11/`. The workflow outputs additionally include actual playback and report screenshots. These local captures may contain registry identifiers and are outside Git.

| Page | Before | After |
| --- | --- | --- |
| Command Center | [Before](../data/derived/v11/before/overview.png) | [After](../data/derived/v11/after/overview.png) |
| Data Intelligence | [Before](../data/derived/v11/before/data.png) | [After](../data/derived/v11/after/data.png) |
| Fleet Simulation | [Before](../data/derived/v11/before/simulation.png) | [After](../data/derived/v11/after/simulation.png) |
| Idle Value Lab | [Before](../data/derived/v11/before/idle.png) | [After](../data/derived/v11/after/idle.png) |
| Strategy Benchmark | [Before](../data/derived/v11/before/benchmark.png) | [After](../data/derived/v11/after/benchmark.png) |
| Research Agent | [Before](../data/derived/v11/before/agent.png) | [After](../data/derived/v11/after/agent.png) |
| Experiment Studio | [Before](../data/derived/v11/before/experiments.png) | [After](../data/derived/v11/after/experiments.png) |
| Research Library | [Before](../data/derived/v11/before/library.png) | [After](../data/derived/v11/after/library.png) |
