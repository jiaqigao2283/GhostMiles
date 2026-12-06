# Editorial redesign · Phase 1

The Overview follows one question through observed mileage, the simulated alternative, a distinct geographic reference, and paired findings. The author is **Jiaqi Gao**. The page describes an independent UCLA student's research interests and acknowledges AI assistance. The author block has room for verified profile links when they are supplied.

The design references informed three choices: a sequential narrative with interactive evidence, an automotive lead photograph with a restrained masthead, and figures that carry units, sources, denominators and limitations. [The Pudding](https://pudding.cool/) · [Porsche Newsroom](https://newsroom.porsche.com/) · [Our World in Data](https://ourworldindata.org/)

Newsreader provides expressive headlines and a compact wordmark. The system sans-serif supports interface and text. The light default uses warm paper, near-black ink and forest green. The alternate mode uses dark olive neutrals with lighter chart accents. Main text, muted text and links were checked against the canvas and figure backgrounds. The minimum ratios among these sampled pairs were 7.27:1 in light mode and 7.79:1 in dark mode. This limited contrast check is separate from a comprehensive accessibility audit.

## Photographs and font

| Asset | Use and attribution | Redistribution basis |
| --- | --- | --- |
| `westwood.webp` | Alexis Doine, Westwood Boulevard, 2024. Hero. | [Original and CC0 declaration](https://commons.wikimedia.org/wiki/File:Jaguar_I-Pace_(Waymo)_on_Westwood_Boulevard_(2024).jpg) |
| `century.webp` | Alexis Doine, Century City, 2024. Streets and empty-mile discussion. | [Original and CC0 declaration](https://commons.wikimedia.org/wiki/File:Jaguar_I-Pace_Waymo_driverless_car_in_Century_City_(August_2024).jpg) |
| `technology.webp` | TaurusEmerald, Waymo Jaguar I-Pace at the Petersen Automotive Museum, 2024. Technology context. | [Original and CC BY-SA 4.0](https://commons.wikimedia.org/wiki/File:Waymo_Jaguar_I-Pace_Petersen_Automotive_Museum.jpg). The resized local image and its mobile version are available under the same license. |
| `ucla.webp` | Alfred Twu, aerial view of UCLA and Westwood, 2014. Geographic context. | [Original and CC0 declaration](https://commons.wikimedia.org/wiki/File:Los-Angeles-UCLA-and-Westwood-Aerial-view-from-south-August-2014.jpg) |
| `newsreader.woff2` | Newsreader Project Authors. Google Fonts Latin subset. | [Newsreader and SIL OFL 1.1](https://github.com/google/fonts/tree/main/ofl/newsreader). License retained beside the font. |

The photos were resized, encoded as local WebP files, and may be cropped in the browser for layout. The image bytes do not retain EXIF metadata. Every photo has its own source/author link, license link and alternate text. Passenger occupancy in the photographs is unknown. The gallery serves the images from the local process. The hero uses a responsive source set with high-priority loading and later photographs load lazily.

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
- The street basemap remains a bounded extract. Airport access, network reachability for a full 8-mile model, and street-level trajectories are outside the evidence shown. Detailed redesigns for the three following chapters await owner review. Whole-site assistive technology validation and Safari rendering are outside the current test set.
