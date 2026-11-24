# QX42

Drag-and-drop business intelligence for a single CSV file, dressed in the INFINITI look
from `../styles/infiniti.css`. Named after Douglas Adams' 42: the answer to all known questions.

**To use it, open `QX42.html`.** It is one self-contained file (about 5 MB) with Plotly, the demo
data, the INFINITI marks and the app code inlined. Double-click it on Windows or Mac and it opens
in Chrome, Edge, Firefox or Safari. Nothing to install, no internet needed, and data never leaves
the computer. To share it, send that one file.

QX42 is the Crossfoot engine (`AFP-Workshop/3. Transform_Interrogate/Crossfoot/app`) with a new
skin, new defaults and a new demo. The 12 chart types, pivot engine, filters, sheets, theme CSS,
save/open and PNG/SVG/CSV export are unchanged.

## What changed from Crossfoot

| Crossfoot (AFP)                                     | QX42 (INFINITI)                                                        |
|-----------------------------------------------------|------------------------------------------------------------------------|
| App folder: index.html + css/ js/ vendor/ assets/   | One file, `QX42.html`                                                 |
| AFP navy bar, palette rule, orange CTA, Libre Franklin | Navy #020B24 bar with the INFINITI logo and a taupe rule, warm grey ground, crisp corners, tracked capitals, square bullets; Infiniti Brand when installed, else Helvetica Neue / Arial |
| AFP / AFP Night chart themes                        | INFINITI / INFINITI Night, both palettes checked with the dataviz validator (lightness band, chroma, CVD separation, contrast) |
| Meridian debt book (month-end stocks, k EUR)        | Fictional INFINITI dealer sales (flows, $): 23 dealers, 17 US markets, Q50 to QX80, Nov 2023 to Oct 2026 |
| Rates and % start as Average                        | Also prices, shares, scores, days, "per unit" and averages            |
| Theme variables `--crossfoot-*`                     | `--qx42-*` (old `--crossfoot-*` theme files still load; so do .crossfoot.json saves) |

## Demo data

`src/samples/infiniti-dealer-sales.csv` (also on the Demo button). One row is one dealer, one
model and one month. Every dealer and figure is made up. Stories to find: the QX80 lift after
its August 2024 redesign, the Q50 run-out in 2025, Atlanta's weak QX80 lead flow (good close
rate, few leads), higher Southeast incentives, and March and December peaks. Fiscal years run
April to March (FY2025 = Apr 2025 to Mar 2026).

## Folder layout

```
QX42/
├── QX42.html            the app: the only file users need
├── themes/              example theme CSS files (infiniti, infiniti-night, corporate, arcade)
├── website/             download page (index.html, css/, assets/ with screenshots and icon)
├── src/                 sources: index.html, css/qx42.css, js/, vendor/plotly.min.js, samples/
└── tools/
    ├── build.py         regenerates demo data and themes, then inlines src/ into QX42.html
    ├── pages.py         build.py, then assembles the download site in _site/
    └── make_demo_data.py
```

## Build

```sh
python3 tools/build.py            # demo data + themes + QX42.html
python3 tools/build.py --no-data  # rebuild QX42.html only
```

Edit files in `src/`, then rebuild. `src/index.html` also runs on its own for development.

## Download page (GitHub Pages)

`website/` is the INFINITI-style page where colleagues download the app, the example CSV, or a
starter kit (zip with the app, the CSV, themes and a read-me). `.github/workflows/pages.yml`
runs `tools/pages.py` on every push to `main` and publishes it to
**https://gauthiervasseur.github.io/QX42/**. One-time setup: repo Settings › Pages › Build and
deployment › Source: **GitHub Actions**.

Preview locally:

```sh
python3 tools/pages.py && python3 -m http.server 8642 -d _site   # http://127.0.0.1:8642
```

Share the page link rather than the file: mail filters often block HTML attachments.
The repository and the page are public; the example data is fictional.

## Deep links

`QX42.html#demo&preset=table|bar|line|scatter|treemap|kpi&theme=infiniti|infiniti-night|corporate|arcade&dark|light&mute`
