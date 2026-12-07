#!/usr/bin/env python3
"""Assemble the DWA42 download site into _site/ (stdlib only; runs on GitHub Actions too).

    python3 tools/pages.py            # rebuild DWA42.html, then assemble _site/
    python3 -m http.server 8642 -d _site    # preview at http://127.0.0.1:8642

_site/
  index.html, css/, assets/       from website/, with sizes, version and date filled in
  download/DWA42.html              the app
  download/datawise-academy-sales.csv
  download/DWA42-starter-kit.zip   DWA42/ folder: app, CSV, themes/, READ ME.txt
"""
import datetime
import os
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_site"
CSV = ROOT / "src" / "samples" / "datawise-academy-sales.csv"
REPO = os.environ.get("GITHUB_REPOSITORY", "gauthiervasseur/DWA42")


def version():
    return re.search(r"VERSION = '([^']+)'", (ROOT / "src" / "js" / "app.js").read_text()).group(1)


def size(p):
    n = p.stat().st_size
    return f"{n / 1e6:.1f} MB" if n >= 1e6 else f"{round(n / 1e3)} KB"


README = """DWA42 {v} - business intelligence for CSV files, by DataWise Academy
====================================================================

START
  Double-click DWA42.html. It opens in your web browser (Edge, Chrome,
  Safari or Firefox). Nothing to install, no internet needed, and your data
  never leaves your computer.
  Windows: if asked which app to use, choose Microsoft Edge or Chrome.

FIRST CHART
  1. Click Load CSV and pick datawise-academy-sales.csv (or click Demo).
  2. Drag fields from the left onto Columns, Rows and Values.
  3. Leave the chart on Auto, or pick one of the twelve chart types.
  4. Drop a field on Filters to filter. Click a pill to change Sum/Average
     or Year/Month.

EXAMPLE DATA
  datawise-academy-sales.csv: DataWise Academy's own training sales, one row
  per deal line (programme, format, channel, learners, revenue, margin,
  satisfaction), Jan 2023 to Dec 2025. Every client, deal and figure is
  fictional, made for practice.

THEMES
  The themes folder holds example theme files. Load one with Theme CSS, or
  copy one and change its colours and fonts.

SAVE / OPEN
  Save writes a .dwa42.json file with your sheets, filters and theme (not the
  data). Open it, then load the matching CSV.

NEWER VERSION
  https://{owner}.github.io/{name}/

Charts: plotly.js (MIT licence).
"""


def starter_kit(dest, v):
    owner, name = REPO.split("/")
    with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.write(ROOT / "DWA42.html", "DWA42/DWA42.html")
        z.write(CSV, "DWA42/" + CSV.name)
        for t in sorted((ROOT / "themes").glob("*.css")):
            z.write(t, f"DWA42/themes/{t.name}")
        z.writestr("DWA42/READ ME.txt", README.format(v=v, owner=owner, name=name).replace("\n", "\r\n"))


def main():
    subprocess.run([sys.executable, str(ROOT / "tools" / "build.py")], check=True)
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / "website", OUT, ignore=shutil.ignore_patterns(".DS_Store"))
    shutil.copy2(ROOT / "src" / "css" / "fonts.css", OUT / "css" / "fonts.css")  # Montserrat, self-hosted
    dl = OUT / "download"
    dl.mkdir()
    shutil.copy2(ROOT / "DWA42.html", dl / "DWA42.html")
    shutil.copy2(CSV, dl / CSV.name)
    v = version()
    starter_kit(dl / "DWA42-starter-kit.zip", v)

    rows = sum(1 for _ in CSV.open(encoding="utf-8")) - 1
    fill = {
        "VERSION": v,
        "APP_SIZE": size(dl / "DWA42.html"),
        "CSV_SIZE": size(dl / CSV.name),
        "KIT_SIZE": size(dl / "DWA42-starter-kit.zip"),
        "ROWS": f"{rows:,}",
        "UPDATED": datetime.date.today().strftime("%-d %B %Y"),
        "REPO": REPO,
    }
    page = OUT / "index.html"
    html = page.read_text(encoding="utf-8")
    for k, val in fill.items():
        html = html.replace("{{" + k + "}}", val)
    left = re.findall(r"\{\{[A-Z_]+\}\}", html)
    assert not left, f"unfilled placeholders: {left}"
    page.write_text(html, encoding="utf-8")
    (OUT / ".nojekyll").touch()
    print("site ->", OUT, "|", ", ".join(f"{k}={val}" for k, val in fill.items()))


if __name__ == "__main__":
    main()
