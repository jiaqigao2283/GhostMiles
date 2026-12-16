# Local browser verification

The webpage still uses native JavaScript and SVG. `package.json` contains development tools only: Playwright 1.66.0 and Lighthouse 13.8.0, pinned with `pnpm-lock.yaml`. Node 22.19 or newer is required. Lighthouse's transitive axe-core engine is used only inside automated tests; none of these packages is served to visitors.

## Setup

From the project directory, with pnpm available:

```sh
pnpm install --ignore-scripts --store-dir .tools/pnpm-store
pnpm run test:install-browsers
```

Browsers are stored in `.tools/browsers`. Start the existing local server separately if it is not already running:

```sh
.venv/bin/python -B -m ghostmiles.web --port 8766
```

## Tests

```sh
.venv/bin/python -B -m unittest discover -s tests -q
node tests/analysis_charts.cjs
pnpm run test:browser
pnpm run test:filters
GHOSTMILES_BROWSER=firefox pnpm run test:filters
GHOSTMILES_BROWSER=webkit pnpm run test:filters
```

`test:browser` covers both pages in Chromium, Firefox and WebKit, 320/390/768/1440px widths, both themes, 200% text enlargement, automated WCAG A/AA checks, keyboard activation, hover versus locked selection, touch selection, range controls, native dialog behavior, focus restoration, and CSV downloads. Browser UI may receive Tab focus from a native modal; the test rejects focus entering background page controls while the dialog is open. OS-level Safari tab-to-links preferences are not simulated.

`test:filters` checks all 231 monthly and 28 quarterly ranges, all four historical metrics, shortcuts, mode transitions, delayed responses, failed-request recovery, and insufficient observations for regression. Python tests independently verify exact sums and weighted ratios against SQLite and original release files.

Reports and failure screenshots stay in `reports/browser/` and are ignored by Git. Full browser binaries are development artifacts, not website dependencies. Mobile viewports and WebKit do not substitute for real iPhone/Safari or assistive-technology testing.

## Lighthouse

```sh
pnpm run audit:local
```

The runner audits Overview and Data Analysis in mobile and desktop configurations, using performance, accessibility, best-practices and SEO categories. Reports remain in `reports/lighthouse/final/` as JSON and HTML; `summary.json` contains scores and findings. Set `GHOSTMILES_AUDIT_PHASE=before` to create a distinct baseline. The runner rejects non-local hostnames and does not use LHCI, authentication headers, or upload reports.

Use a quiet machine for performance measurements. Scores vary between runs, and local hash-route SEO audits do not establish public search indexing. Automated accessibility checks do not prove full accessibility. Do not change research calculations or visual design just to increase scores.

## Photograph derivatives

Original photographs remain in their existing locations. `scripts/prepare_web_images.py` produces the four smaller WebP display assets without cropping. It uses Pillow already pinned in the optional `requirements-viz.txt`; Pillow is not required to serve the site or run browser tests.
