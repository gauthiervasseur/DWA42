# DWA42

Drag-and-drop business intelligence for a single CSV file, in the DataWise Academy look
from `../../styles/dwa.css`. Named after Douglas Adams' 42: the answer to all known questions.

**To use it, open `DWA42.html`.** It is one self-contained file (about 6 MB) with Plotly, the
demo data, the DWA marks, the Montserrat font and the app code inlined. Double-click it on Windows
or Mac and it opens in Chrome, Edge, Firefox or Safari. Nothing to install, no internet needed,
and data never leaves the computer. To share it, send that one file.

DWA42 is the Crossfoot engine (`AFP-Workshop/3. Transform_Interrogate/Crossfoot/app`), formerly
skinned as QX42 for INFINITI, with the DWA skin and calculated measures added. The 12 chart types,
pivot engine, filters, sheets, theme CSS, save/open and PNG/SVG/CSV export are unchanged.

## Look

- Brand orange `#FF9100` is the main colour: the rule under the top bar, the call to action,
  measure pills, focus marks. Deep orange `#B85C00` is the orange for text on white.
- Black and greys carry the structure: the black top bar with the DWA bridge emblem, ink,
  charcoal dimension pills, lines. No blue.
- The DWA tints are the only other colours: cream `#FFF3E6` (cards, measures, totals), green
  `#E6F4EC` (dates, valid states), rose `#FBE9E7` (warnings, errors).
- Montserrat, embedded as a Latin subset (`src/css/fonts.css`, made by `tools/make_fonts.py`).
- Chart themes DWA and DWA Night. Both categorical palettes lead with orange and the DWA green,
  carry no blue, and pass the dataviz validator (lightness band, chroma floor, adjacent CVD
  separation, normal-vision floor, 3:1 contrast). The heat ramp is one orange hue.

## Calculated measures (OLAP formulas)

Click **f(x) New calculation** (under the measures, or next to the Values shelf).

- **Guided**: pick a template (Ratio, Rate %, Difference, Product, Share of total, Per record),
  then the aggregate and field for A and B and the operator (÷ × + − %). A sentence spells out
  what will be computed.
- **Formula**: type freely, with buttons for operators, aggregates and functions, and field chips
  that insert `SUM([Field])`. Errors are explained and the culprit is highlighted.
- A live preview shows the result in total and per member of a dimension. Format as Number,
  Percent, Currency $ or Currency €, with 0 to 2 decimals.

Grammar: `SUM AVG MEDIAN MIN MAX COUNT COUNTD` over one `[Field]` (or `COUNT(*)`), the operators
`+ - * / ^ ( )`, and `TOTAL(x)` (x over every row in view, for shares of total), `ROUND(x, n)`,
`ABS(x)` and `SQRT(x)`. `[Another calculation]` reuses a calculation by name.

Every field sits inside an aggregate, so a formula is evaluated per group from that group's
aggregates: each pivot cell, bar, subtotal and grand total. A margin is total profit over total
revenue, never an average of row margins. Division by zero gives an empty cell.

Calculations are saved with the layout (autosave per file, and `.dwa42.json` workbooks).
Renaming one updates the pills and the formulas that use it. The demo ships with four examples:
Profit Margin %, Avg Order Value, Return Rate % and Share of Sales.

Engine: `src/js/calc.js` parses and compiles the formula into aggregate slots. A calculated field
has type `calc`; its measure spec brings its own accumulator (`makeAcc`) and computes its
`TOTAL()` slots once per view (`prepare`), which `groupBy` and the pivot call.

## Demo data

`src/samples/retail-sales.csv` (also on the Demo button), made by `tools/make_demo_data.py`: a
classic retail teaching table. One row is one order line of a fictional US retailer selling in
stores, online and in a mobile app, January 2023 to December 2025: about 6,500 lines, 3,500 orders,
1,400 customers, 21 cities in four regions, five categories and 18 sub-categories. Fields: Order ID,
Order Date, Ship Date, Ship Mode, Days to Ship, Channel, Customer ID, Segment, Region, State, City,
Category, Sub-Category, Product, Quantity, Unit Price ($), Discount (%), Sales ($), Profit ($),
Returned, Returned Units. Every customer, product and figure is made up.

Stories to find: the November-December peak and Black Friday week for Electronics, the January
dip and Apparel clearance (margin falls from about 42 % to 14 %), Furniture losing money in the
Central region because of 35-45 % discounts, Online and Mobile App growing every year while
Store shrinks, Shoes bought online coming back about 30 % of the time, summer Cycling, and bulk
Corporate and Small Business orders. The demo ships with four calculations: Profit Margin %,
Avg Order Value, Return Rate % and Share of Sales.

## Folder layout

```
DWA42/
├── DWA42.html           the app: the only file users need
├── themes/              example theme CSS files (dwa, dwa-night, corporate, arcade)
├── website/             download page (index.html, css/, assets/ with screenshots and icon)
├── src/                 sources: index.html, css/ (dwa42.css, fonts.css), js/, vendor/, samples/
└── tools/
    ├── build.py         regenerates demo data and themes, then inlines src/ into DWA42.html
    ├── pages.py         build.py, then assembles the download site in _site/
    ├── make_fonts.py    subsets the installed Montserrat into src/css/fonts.css (run once)
    └── make_demo_data.py
```

## Build

```sh
python3 tools/build.py            # demo data + themes + DWA42.html
python3 tools/build.py --no-data  # rebuild DWA42.html only
```

Edit files in `src/`, then rebuild. `src/index.html` also runs on its own for development.

## Compatibility

Old QX42 and Crossfoot files keep working: `.qx42.json` and `.crossfoot.json` workbooks open, and
theme files with `--qx42-*` or `--crossfoot-*` variables load (they are read as `--dwa42-*`).

## Download page (GitHub Pages)

`website/` is the DWA-style page where colleagues download the app, the example CSV, or a
starter kit (zip with the app, the CSV, themes and a read-me). `.github/workflows/pages.yml`
runs `tools/pages.py` on every push to `main` and publishes it with GitHub Pages. The page links
to the repository named by `GITHUB_REPOSITORY` (locally: `gauthiervasseur/DWA42`). One-time
setup: repo Settings › Pages › Build and deployment › Source: **GitHub Actions**.

Preview locally:

```sh
python3 tools/pages.py && python3 -m http.server 8642 -d _site   # http://127.0.0.1:8642
```

Share the page link rather than the file: mail filters often block HTML attachments.
The repository and the page are public; the example data is fictional.

## Deep links

`DWA42.html#demo&preset=table|bar|line|scatter|treemap|kpi|calc&theme=dwa|dwa-night|corporate|arcade&dark|light&mute`
