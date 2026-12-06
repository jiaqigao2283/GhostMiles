# Editorial redesign · Phase 1

The Overview follows one question through observed mileage, the simulated alternative, a distinct geographic reference, and paired findings. The author is **Jiaqi Gao**. The page describes an independent UCLA student's research interests and acknowledges AI assistance. The author block has room for verified profile links when they are supplied.

The design references informed three choices: a sequential narrative with interactive evidence, an automotive lead photograph with a restrained masthead, and figures that carry units, sources, denominators and limitations. [The Pudding](https://pudding.cool/) · [Porsche Newsroom](https://newsroom.porsche.com/) · [Our World in Data](https://ourworldindata.org/)

Newsreader provides expressive headlines and a compact wordmark. The system sans-serif supports interface and text. The light default uses warm paper, near-black ink and forest green. The alternate mode uses dark olive neutrals with lighter chart accents. Main text, muted text and links were checked against the canvas and figure backgrounds. The minimum ratios among these sampled pairs were 7.27:1 in light mode and 7.79:1 in dark mode. This limited contrast check is separate from a comprehensive accessibility audit.

## Photographs and font

| Asset | Use and attribution | Redistribution basis |
| --- | --- | --- |
| `westwood.webp` | Alexis Doine, Westwood Boulevard, 2024. Labeled temporary cover retained from the previous version. | [Original and CC0 declaration](https://commons.wikimedia.org/wiki/File:Jaguar_I-Pace_(Waymo)_on_Westwood_Boulevard_(2024).jpg) |
| `side.webp` | 9yz, Potrero Street, San Francisco, May 2025. Empty-mile discussion. | [Exact selected original and CC BY 4.0](https://commons.wikimedia.org/wiki/File:Waymo_Jaguar_I-Pace_-_Side_View_01.jpg) |
| `front.webp` | 9yz, Potrero Street, San Francisco, May 2025. Technology context. | [Exact selected original and CC BY 4.0](https://commons.wikimedia.org/wiki/File:Waymo_Jaguar_I-Pace_-_Front_Quarter_View_03.jpg) |
| `study.webp` | Dicklyon, Los Angeles, 2017. Westwood, Century City and Santa Monica Mountains. | [Exact selected original and CC BY-SA 4.0](https://commons.wikimedia.org/wiki/File:Westwood,_Century_City,_Santa_Monica_Mountains.jpg). Resized WebP and mobile version share the same license. |
| `newsreader.woff2` | Newsreader Project Authors. Google Fonts Latin subset. | [Newsreader and SIL OFL 1.1](https://github.com/google/fonts/tree/main/ofl/newsreader). License retained beside the font. |

The photos were resized, encoded as local WebP files, and may be cropped in the browser for layout. The image bytes do not retain EXIF metadata. Every photo has its own source/author link, license link and alternate text. Passenger occupancy in the photographs is unknown. The gallery serves the images from the local process. The hero uses a responsive source set with high-priority loading and later photographs load lazily.

The requested Waymo hero is the exact `desktop_quote.jpg` URL supplied by the owner. The press page grants press and educational use for assets it provides and requests a “Source: Waymo” credit. The exact rides-page asset or a verified identical press asset was not established within that grant. It was not bundled, hotlinked or served for evaluation. The existing licensed photograph is explicitly temporary until asset-specific use is verified. [Exact requested photograph](https://images.ctfassets.net/e6t5diu0txbw/OaWWghuepjoqsaUPdpLy3/857f19c7dea369e53031e08f2c4af2e3/desktop_quote.jpg) · [Waymo media terms](https://waymo.com/media-resources/)

## Claims checked against the records

- The read-only SQLite trip-member summary yielded **23,872,536** records. The monthly completed count is **22,686,943**.
- P1 **47,118,114.87** miles, P2 **21,793,803.93** miles and P3 **85,595,031.17** miles sum to **154,506,949.97** reported miles over 21 reporting months. P1 and P2 sum to **68,911,918.80** miles or **44.60%** of the total. P2 is pickup mileage, part of providing passenger service. [Data dictionary](DATA_DICTIONARY.md)
- January to September 2025: monthly empty share **53.05% → 44.27%**, while monthly empty mileage increased **1,846,988.03 → 2,907,712.86 mi**. The figure supports keyboard month selection, pointer exploration, and a share/miles change of units.
- The base-case summary uses **32 paired simulated days**, IVE 2.0 minus IVE 1.0. Completion: **+0.84 pp [0.36, 1.33]**. Fleet mileage: **+71.39 mi/day [56.13, 85.51]**. Modeled contribution: **−4.46 USD/day [−36.51, +30.96]**. The intervals are paired 95% intervals. The geographic overlay does not alter that comparison. [Phase 4.5 report](../reports/PHASE45_FINDINGS.md)
- The proposed geographic reference and its actual relationship to the existing simulation are documented independently. [Geographic analysis](EDITORIAL_GEOGRAPHIC_SCOPE.md)

## Local verification

The baseline tag is `v1.2.0-rc.1` at `8139bc5`. The branch is `feature/editorial-research`. Launch with `.venv/bin/python -m ghostmiles.web` and open [the local site](http://127.0.0.1:8766/). The documents and interactive routes for the other chapters and advanced tools remain available. This phase changes their shared navigation and typography.

- **86 Python tests passed**, covering the real database totals, radius metadata, consistent anchors, recovery and existing scientific workflows.
- Opened the homepage in normal headed Chrome. Inspected its desktop and 390 px mobile compositions, the article sequence and maps, and captured full pages in light and dark mode. Chromium and Firefox passed the editorial, product and geographic checks, plus nine existing end-to-end workflow groups in each browser. The geographic checks include the blocked-detail fallback.
- Local artifacts: [before](../data/derived/editorial/before.png), [desktop](../data/derived/editorial/chromium/overview-desktop.png), [mobile](../data/derived/editorial/chromium/overview-mobile.png) and [dark](../data/derived/editorial/chromium/overview-dark.png). Test logs are under `data/derived/editorial/`.
- The cartographic atlas covers the full 5-mile reference plus context. It does not establish continuous simulated service, network reachability or street-level vehicle trajectories. Detailed redesigns for the three following chapters await owner review. Whole-site assistive technology validation and Safari rendering are outside the current test set.

## Final Overview refinement

Removed decorative heading labels, tightened secondary and author typography, placed the trend chart on its own wide row, and labeled zero and the separate scales in the findings figure. The shared serif, light and dark palettes, and four research chapters remain. The finalized geographic scope and coastline, park, terrain and road data are documented in the [5-mile geographic methods](EDITORIAL_GEOGRAPHIC_SCOPE.md).

Validation on port 8766 included the three independently selectable map layers, coastline, parks, relief, default visibility, detailed-road failure, scale, zoom, drag and focus, responsive photographs, figure accuracy and navigation. Chromium and Firefox passed the targeted editorial, geographic and product suites and nine existing end-to-end flows each. The Python suite passed 86 tests. Safari was not verified in this refinement.

[Before refinement](../data/derived/editorial/chromium/overview-desktop.png) · [Refined desktop](../data/derived/editorial-refinement/chromium/overview-desktop.png) · [Refined dark](../data/derived/editorial-refinement/chromium/overview-dark.png) · [Refined mobile](../data/derived/editorial-refinement/chromium/overview-mobile.png) · [Cover treatment](../data/derived/editorial-refinement/chromium/hero.png) · [Interactive atlas capture](../data/derived/editorial-refinement/chromium/atlas.png) · [Mobile atlas capture](../data/derived/editorial-refinement/chromium/atlas-mobile.png) · [Dark atlas capture](../data/derived/editorial-refinement/chromium/atlas-dark.png)
