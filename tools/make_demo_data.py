#!/usr/bin/env python3
"""Generate the fictional INFINITI dealer-sales table used by DWA42's Demo button.

One row = one dealer x one model x one month (a flow: it adds up across months).
Every dealer, figure and trend is made up; market names are only used to give the
demo a US shape. Deterministic (fixed seed), so the demo is the same on every build.

Stories built into the data, for workshop exercises:
  * QX80: the redesigned model arrives in August 2024 - units and prices step up.
  * Q50: run-out from early 2025, gone after June 2025.
  * Atlanta: QX80 shoppers convert well but the store gets few QX80 leads
    (a visibility problem, as in the QX80 Atlanta marketing plan).
  * Southeast spends more incentive per unit than the other regions.
  * Seasonality: March and December peaks, a September model-year changeover.

Fiscal years follow Nissan's April-March calendar (FY2025 = April 2025 to March 2026).

Writes src/samples/infiniti-dealer-sales.csv and src/samples/demo-data.js.
"""
import csv
import io
import json
import math
import random
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "src" / "samples"
NAME = "infiniti-dealer-sales.csv"
random.seed(42)

FIRST = (2023, 11)   # November 2023
MONTHS = 36          # to October 2026
QX80_LAUNCH = date(2024, 8, 1)

# market -> (region, state, demand weight, fictional dealers)
MARKETS = {
    "New York":      ("Northeast", "NY", 1.5, ["Aldermere INFINITI", "Bellcourt INFINITI"]),
    "Boston":        ("Northeast", "MA", 1.0, ["Carrow INFINITI"]),
    "Philadelphia":  ("Northeast", "PA", 0.9, ["Dunmore INFINITI"]),
    "Washington DC": ("Northeast", "VA", 1.1, ["Everly INFINITI"]),
    "Atlanta":       ("Southeast", "GA", 1.2, ["Fairhaven INFINITI", "Glenwick INFINITI"]),
    "Miami":         ("Southeast", "FL", 1.3, ["Hallowell INFINITI", "Ivory Gate INFINITI"]),
    "Charlotte":     ("Southeast", "NC", 0.8, ["Juniper Hill INFINITI"]),
    "Nashville":     ("Southeast", "TN", 0.7, ["Kestrel Point INFINITI"]),
    "Chicago":       ("Central", "IL", 1.2, ["Larkspur INFINITI", "Marlowe INFINITI"]),
    "Detroit":       ("Central", "MI", 0.7, ["Northgate INFINITI"]),
    "Dallas":        ("Central", "TX", 1.3, ["Oakhurst INFINITI", "Pemberton INFINITI"]),
    "Houston":       ("Central", "TX", 1.3, ["Quillon INFINITI"]),
    "Los Angeles":   ("West", "CA", 1.6, ["Ravensworth INFINITI", "Silverleaf INFINITI"]),
    "San Francisco": ("West", "CA", 1.0, ["Thornbury INFINITI"]),
    "Phoenix":       ("West", "AZ", 0.9, ["Upland Vista INFINITI"]),
    "Seattle":       ("West", "WA", 0.8, ["Whitcombe INFINITI"]),
    "Denver":        ("West", "CO", 0.7, ["Yarrow INFINITI"]),
}

# model -> (segment, base MSRP $, monthly units for an average store, close rate, lease share)
MODELS = {
    "Q50":  ("Sedan",          45500, 6.0, 0.115, 0.62),
    "QX50": ("Compact SUV",    44800, 8.0, 0.120, 0.58),
    "QX55": ("Compact SUV",    50700, 3.0, 0.100, 0.55),
    "QX60": ("Midsize SUV",    51900, 12.0, 0.130, 0.52),
    "QX80": ("Full-size SUV",  84500, 4.5, 0.125, 0.38),
}
GROSS_MARGIN = {"Q50": 0.045, "QX50": 0.050, "QX55": 0.048, "QX60": 0.060, "QX80": 0.085}
INCENTIVE = {"Q50": 5200, "QX50": 3800, "QX55": 4200, "QX60": 2600, "QX80": 1800}


def month(i):
    y, m = FIRST[0] + (FIRST[1] - 1 + i) // 12, (FIRST[1] - 1 + i) % 12 + 1
    return date(y, m, 1)


def fiscal_year(d):
    return f"FY{d.year if d.month >= 4 else d.year - 1}"


def season(d):
    return {1: 0.82, 2: 0.9, 3: 1.18, 4: 1.0, 5: 1.06, 6: 1.02, 7: 0.98,
            8: 1.04, 9: 0.9, 10: 0.97, 11: 1.0, 12: 1.2}[d.month]


def lifecycle(model, d, i):
    """Demand multiplier for a model in a month (0 = not on sale)."""
    if model == "Q50":
        if d >= date(2025, 7, 1):
            return 0.0
        return 1.0 if d < date(2025, 1, 1) else 0.55
    if model == "QX55":
        return max(0.35, 1.0 - 0.018 * i)
    if model == "QX80":
        return 1.0 if d < QX80_LAUNCH else 1.55
    if model == "QX60":
        return 1.0 + 0.006 * i
    return 1.0


def poisson(lam):
    if lam <= 0:
        return 0
    if lam > 30:
        return max(0, round(random.gauss(lam, math.sqrt(lam))))
    L, k, p = math.exp(-lam), 0, 1.0
    while True:
        p *= random.random()
        if p <= L:
            return k
        k += 1


def main():
    rows = []
    dealers = []
    for market, (region, state, weight, names) in MARKETS.items():
        for name in names:
            dealers.append(dict(name=name, market=market, region=region, state=state,
                                size=weight / len(names) * random.uniform(1.2, 1.7),
                                skill=random.uniform(0.85, 1.15), csi=random.gauss(86, 3)))
    for i in range(MONTHS):
        d = month(i)
        for dl in dealers:
            for model, (segment, msrp0, base, close0, lease0) in MODELS.items():
                life = lifecycle(model, d, i)
                if life == 0:
                    continue
                close = close0 * dl["skill"] * random.uniform(0.9, 1.1)
                lead_mult = 1.0
                if model == "QX80" and dl["market"] == "Atlanta":
                    lead_mult, close = 0.5, close * 1.12   # few leads, good conversion
                if model == "QX80" and dl["market"] in ("Dallas", "Houston"):
                    lead_mult = 1.35                         # big-SUV country
                expected_units = base * dl["size"] * life * season(d)
                leads = poisson(expected_units / close0 * lead_mult)
                units = min(leads, poisson(leads * close))
                test_drives = min(leads, max(units, round(leads * random.uniform(0.28, 0.4))))
                year_step = 1 + 0.025 * (d.year - 2024) + (0.06 if model == "QX80" and d >= QX80_LAUNCH else 0)
                msrp = msrp0 * year_step * random.uniform(0.97, 1.05)
                inc = INCENTIVE[model] * random.uniform(0.75, 1.25)
                if dl["region"] == "Southeast":
                    inc *= 1.3
                if model == "Q50" and d >= date(2025, 1, 1):
                    inc *= 1.6                               # run-out money
                if model == "QX80" and d >= QX80_LAUNCH:
                    inc *= 0.45                              # fresh product, little support
                atp = msrp * random.uniform(0.95, 0.99) - inc * 0.6
                days = random.gauss(48, 9) * (1.45 if model == "Q50" and d >= date(2025, 1, 1) else 1) \
                    * (0.6 if model == "QX80" and d >= QX80_LAUNCH else 1)
                row = {
                    "Month": d.isoformat(),
                    "Fiscal Year": fiscal_year(d),
                    "Region": dl["region"],
                    "State": dl["state"],
                    "Market": dl["market"],
                    "Dealer": dl["name"],
                    "Model": model,
                    "Segment": segment,
                    "Units Sold": units,
                    "Leads": leads,
                    "Test Drives": test_drives,
                    "Close Rate (%)": round(100 * units / leads, 1) if leads else "",
                    "Revenue ($)": round(units * atp),
                    "Gross Profit ($)": round(units * atp * GROSS_MARGIN[model] * random.uniform(0.85, 1.15)),
                    "Incentive Spend ($)": round(units * inc),
                    "MSRP ($)": round(msrp) if units else "",
                    "Transaction Price ($)": round(atp) if units else "",
                    "Incentive per Unit ($)": round(inc) if units else "",
                    "Days to Turn": max(5, round(days)) if units else "",
                    "Lease Share (%)": round(100 * min(0.95, max(0.0, random.gauss(lease0, 0.08))), 1) if units else "",
                    "Conquest Share (%)": round(100 * min(0.9, max(0.05, random.gauss(0.34 if model == "QX80" and d >= QX80_LAUNCH else 0.27, 0.07))), 1) if units else "",
                    "CSI Score": round(min(99.0, random.gauss(dl["csi"], 2.0)), 1),
                }
                rows.append(row)
    rows.sort(key=lambda r: (r["Month"], r["Region"], r["Market"], r["Dealer"], r["Model"]))

    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(rows[0].keys()), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    text = buf.getvalue()

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / NAME).write_text(text, encoding="utf-8")
    (OUT / "demo-data.js").write_text(
        "/* Generated by tools/make_demo_data.py - fictional data for the Demo button. */\n"
        "window.DWA42_DEMO_CSV = " + json.dumps(text) + ";\n",
        encoding="utf-8",
    )
    print(f"{len(rows)} demo rows, {len(dealers)} dealers -> {OUT / NAME}")


if __name__ == "__main__":
    main()
