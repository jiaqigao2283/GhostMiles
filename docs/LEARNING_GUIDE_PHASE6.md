# Learning guide · Build a research interface

## Follow one request

The browser displays the document served from `web/index.html`. ES modules provide components and chart rendering. A user event in `web/app.js` calls the `api` helper in `web/workspace.js`. It submits HTTP GET or POST to the Python handler in `ghostmiles/web/__main__.py`. A response has a status code, headers, and a body. A success returns the requested data or a job ID. A rejection returns a structured error.

Open browser developer tools and filter the Network panel to `/api/v1/history`. Apply a quarter filter and inspect the JSON. Follow that GET into `ghostmiles/web/data.py`. The query binds date arguments. It sums mileage in integer centimiles before division. Compare the quarter's empty-mile share with the mean of the three monthly shares. Explain why weighting by total mileage changes the answer.

## Trace an asynchronous job

The HTTP handler validates the scenario using a frozen dataclass. The worker thread runs the simulation while HTTP can respond to polling. `Platform.enqueue` schedules the work. The browser uses `watchJob` to poll status and activity. The engine produces vehicle legs and state transitions. In playback, elapsed leg time determines an interpolation between two model centers. The resulting screen position illustrates time progress and uses a zone approximation. The mileage quantity still comes from the simulator ledger.

The offline agent builds a research plan and calls approved Python tools. The interface previews assumptions and displays persisted evidence receipts. Open two simulations with identical inputs and compare their receipt IDs. Then change the seed and examine the exogenous cohort digest.

## Modify and debug a page

1. Run the server using the web reproduction guide.
2. Change a metric label in `web/workspace.js`.
3. Reload and use the console to inspect exceptions.
4. Change one chart label and confirm the chart and table retain their units.
5. Run the Python tests and then the browser workflow.

This interface uses native ES modules. In React, the corresponding responsibility would move into components and application state. TypeScript could enforce shared contract types at build time. The current app relies on typed Python input models, centralized serializers and end-to-end contract tests.

## Interview questions

- How does SQLite read-only mode help when an endpoint already uses parameterized queries?
- Why does POST return 202 for a queued simulation?
- What is the difference between local job ID and evidence digest?
- How would a job recover after a worker restart?
- Which outputs are real, proxy, synthetic or economic assumptions?
- Why compare policies on paired seeds and retain absolute outcomes beside differences?
