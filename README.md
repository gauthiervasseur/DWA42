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
aggregates: each pivot cell, bar, subtotal and grand total. A margin is total gross margin over
total revenue, never an average of row margins. Division by zero gives an empty cell.

Calculations are saved with the layout (autosave per file, and `.dwa42.json` workbooks).
Renaming one updates the pills and the formulas that use it. The demo ships with four examples:
Margin %, Revenue per Learner, Revenue per Training Day and Effective Discount % (below).

Engine: `src/js/calc.js` parses and compiles the formula into aggregate slots. A calculated field
has type `calc`; its measure spec brings its own accumulator (`makeAcc`) and computes its
`TOTAL()` slots once per view (`prepare`), which `groupBy` and the pivot call.

## Groups (manual value grouping)

Click **GRP New group** (under the calculations), or right-click a dimension and choose
**Group values…**. Pick the dimension to group, tick values (search, then Enter ticks what the
search found), click **Group** and name the group. **+ Add ticked** moves values into an existing
group; a chip's × takes a value out. The values left in no group go to **Other** (renamable), or
keep their own value.

The result is a new text dimension, listed under **Groups** with a GRP tag: drag it to Columns,
Rows, Color or Filters like any column, in the pivot, the charts and the CSV export. Right-click
it to edit, duplicate or delete it. A new group goes straight to Rows. Groups are saved with the
layout (autosave per file, and `.dwa42.json` workbooks); renaming one updates its pills and
filters, deleting one removes them. Text and numeric dimensions can be grouped; dates cannot (use
their Year, Quarter or Month level instead).

Engine: `syncGroups()` in `src/js/app.js` materializes each grouping as a field of type `string`
with a `group` property holding its definition (`{ name, source, groups: [{ name, values }],
other }`). It is rebuilt from the source column whenever a grouping changes or a file loads, and
is left out of the file's identity, the field count and the saved column list.

## Pick marks: keep only, filter out, drill

Click a pivot cell or header, a bar, a point, a donut slice, a heatmap cell or a treemap tile to
select it; **Ctrl**/**⌘**+click adds or removes marks. Right-click opens the menu on the
selection (right-click on an unselected mark selects it alone first; **Ctrl**+right-click, or
Ctrl+click on a Mac, adds it to the selection and opens the menu). Esc clears the selection.

- **Keep only** / **Filter out**: marks on one text or numeric dimension update that field's
  ordinary checkbox filter. Marks that combine dimensions (a pivot cell is row × column, a stacked
  bar is category × color) or a date level (2024, 2024 Q3) make an exact **SEL** filter card
  listing the picked combinations: remove one line with its ×, or switch Keep only / Filter out.
- **Drill down to…**: keeps only the selection and adds the chosen dimension right after the
  deepest dimension the selection uses (rows first, else columns), or shows a finer date level
  (Year → Quarter → Month → Day).
- **Drill up**: undoes the last drill down (its dimension or date level, and its filter). With
  nothing to undo, it removes the innermost dimension, or shows a coarser date level.

These filters apply to the current sheet only, like any new filter (see Filters below). Box, histogram,
KPI and raw scatter points (one dot per row) are not selectable.

## Filters: this sheet or all sheets

A new filter (dropped on Filters, added from a field's menu, or made by Keep only, Filter out or
Drill down) applies to the **current sheet only**. Its **This sheet** button switches it to **All
sheets** (and back, onto the sheet you are on). The Filters tab and shelf show the filters that
apply to the sheet in view; filters set to all sheets are marked ALL on the shelf. **Duplicate**
copies a sheet's own filters to the new sheet; deleting a sheet deletes its own filters; **Clear**
removes the filters in view. Workbooks saved before this change keep their filters on all sheets.

## Demo data: DataWise Academy's own sales

`src/samples/datawise-academy-sales.csv` (also on the Demo button, and next to `DWA42.html`), made
by `tools/make_demo_data.py`. One row is one line of a deal sold by DataWise Academy, January 2023
to December 2025; a deal bundles 1 to 4 lines (a bank buying Data Literacy for All on-site, SQL &
Data Modelling live virtual and GenAI for Business self-paced seats). 6,468 lines, 4,024 deals,
250 named clients plus individual learners, 20 countries in 5 regions, 10 programmes in 4
families, $67.9 M revenue ($20.3 M, $22.8 M, $24.8 M by year) at 36.8 % gross margin. Every
client, deal and figure is invented (fixed seed, the same on every build); country names only give
the demo a world shape.

| Field | Meaning |
|---|---|
| Order Date, Deal ID | date the deal was signed; deal key (`DWA-2024-01234`), shared by its lines |
| Client, Client Type, Industry | invented company, university or agency; Corporate / University & School / Public Sector / Individual (all individuals are "Individual learner") |
| Region, Country | North America, Europe, Middle East, Asia-Pacific, Latin America; 20 countries |
| Programme, Programme Family | Data Literacy for All, Data Storytelling (Foundations); Excel to Python, SQL & Data Modelling, BI & Dashboards (Technical); Machine Learning in Practice, GenAI for Business, AI Agents Bootcamp (AI); Data Strategy for Executives, FAIR Data & Governance (Leadership) |
| Format | On-site, Live virtual, Blended, Self-paced |
| Channel | Direct, University partner, Platform marketplace, Referral |
| Sales Rep | nine invented reps by region, or `Self-serve (online)` |
| Learners | learners (seats) in the line |
| Training Days | instructor-led days delivered (cohorts of up to 20; 0 for self-paced) |
| List Price ($), List Value ($) | list price per learner for the programme and format; list price x learners |
| Discount (%), Revenue ($) | discount granted on the deal; list value after discount |
| Delivery Cost ($) | trainer days, on-site travel and venue, platform hosting, coordination, partner or marketplace commission |
| Gross Margin ($) | revenue minus delivery cost |
| Satisfaction Score (1-5) | end-of-course rating |
| Renewed | Yes if the client bought again within twelve months of the deal |

Stories to find (numbers measured on the generated file):

- **GenAI / AI Agents boom**: the AI family goes from 20.5 % of revenue in 2023 to 31.5 % in 2024
  and 44.7 % in 2025. AI Agents Bootcamp launches in April 2024 ($1.83 M in 2024, $3.18 M in 2025).
- **Budget calendar**: corporates spend their training budget in Q4 (November-December carry
  29.2 % of corporate revenue, against 16.7 % for two average months); universities buy for the
  academic year (September alone is 29.2 % of university revenue, July 1.3 %).
- **On-site costs**: on-site has the highest list price per learner ($1,740 against $1,152 live
  virtual, $989 blended, $219 self-paced) but the lowest margin (24.7 % against 37.2 % live
  virtual, 48.2 % blended, 61.1 % self-paced), because of trainer travel and venues.
- **Discounts eat margin**: Victor Hale (Europe) gives 32.7 % off on average against 5.3 % for
  everyone else; his gross margin is 23.9 % against 38.1 %.
- **Marketplace volume**: the platform marketplace brings 27.9 % of learners but 8.7 % of revenue
  ($219 per learner against $903 for direct sales).
- **Churn**: Kestrel Global Bank, the largest client ($1.07 M in 2023, $1.23 M in 2024), rates its
  H2 2024 courses 2.35 on average (4.31 before), renews none of them and buys nothing in 2025.
- **Satisfaction drives renewal**: deals with an average score of 4.5 or more renew 77.2 % of the
  time, 3.5 to 4.49 42.2 %, below 3.5 only 6.2 %. Renewed lines average 4.40, the others 3.80.
- **Middle East growth**: revenue grows from $0.69 M in 2023 to $1.36 M in 2024 and $2.61 M in 2025
  (x3.8), from 3.4 % to 10.5 % of the total.
- List prices rise about 4 % a year.

The demo ships with four calculations:

| Calculation | Formula |
|---|---|
| Margin % | `SUM([Gross Margin ($)]) / SUM([Revenue ($)])` |
| Revenue per Learner | `SUM([Revenue ($)]) / SUM([Learners])` |
| Revenue per Training Day | `SUM([Revenue ($)]) / SUM([Training Days])` (empty for self-paced: no instructor days) |
| Effective Discount % | `(SUM([List Value ($)]) - SUM([Revenue ($)])) / SUM([List Value ($)])` |

Large test files with the same columns and stories (not part of the build):
`python3 tools/make_demo_data.py --rows 5000000` writes `~/DWA42-test-data/datawise-academy-sales-5M.csv`.

## Folder layout

```
DWA42/
├── DWA42.html           the app: the only file users need
├── datawise-academy-sales.csv   the demo CSV, to try Load CSV (copy of src/samples/)
├── themes/              example theme CSS files (dwa, dwa-night, corporate, arcade)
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

## Download page

This copy has no `website/` folder: the download page (GitHub Pages) belongs to the original app in
`DWA1/applications/DWA42`. `tools/pages.py` is kept so the page can be rebuilt there; here, share
`DWA42.html` with `datawise-academy-sales.csv` next to it.

## Deep links

`DWA42.html#demo&preset=table|bar|line|scatter|treemap|kpi|calc&theme=dwa|dwa-night|corporate|arcade&dark|light&mute`

## Pivot column widths

Drag the right edge of any pivot header to resize that column; double-click the edge to fit it to
its content again. Widths are kept per sheet (saved with the layout and the autosave), and text
that no longer fits ends with an ellipsis (hover for the full label). Code: `applyPivotWidths` and
`bindPivotResize` in `src/js/app.js`, the `<colgroup>` and `.col-resizer` grips in `src/js/pivot.js`.
