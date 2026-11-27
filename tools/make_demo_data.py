#!/usr/bin/env python3
"""Generate the fictional retail sales table used by DWA42's Demo button.

A classic retail teaching dataset: one row = one order line of a fictional US
retailer selling in stores, online and in a mobile app, January 2023 to
December 2025. Every customer, product and figure is made up; city names only
give the demo a US shape. Deterministic (fixed seed): the same on every build.

Stories built into the data, for workshop exercises:
  * Seasonality: a November-December peak, Black Friday week for Electronics,
    a January dip, Cycling and Outdoor in spring and summer.
  * Discounts eat profit: Furniture carries a thin margin, and the Central
    region discounts it heavily (30-40 %), so Central Furniture loses money.
  * January clearance: Apparel sells at 30-50 % off in January.
  * Channel shift: Online and the Mobile App grow every year, Store shrinks.
  * Returns: Shoes bought online come back far more often than anything else.
  * Corporate and Small Business customers buy in bulk, with volume discounts.
  * Prices rise about 4 % a year.

Writes src/samples/retail-sales.csv and src/samples/demo-data.js.

Large test files (same columns and stories, more customers and orders), streamed
to disk so memory stays flat; they are not part of the build or of Git:

    python3 tools/make_demo_data.py --rows 5000000 [--out path.csv]
    # default: ~/DWA42-test-data/retail-sales-5M.csv
"""
import bisect
import csv
import io
import json
import random
import sys
import time
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "src" / "samples"
NAME = "retail-sales.csv"
random.seed(42)

START, END = date(2023, 1, 1), date(2025, 12, 31)
ORDERS_PER_DAY = 2.45   # at the start; grows about 12 % a year

# city -> (region, state, weight)
CITIES = {
    "New York":      ("East", "New York", 2.2),
    "Philadelphia":  ("East", "Pennsylvania", 1.0),
    "Boston":        ("East", "Massachusetts", 0.9),
    "Washington":    ("East", "District of Columbia", 0.8),
    "Atlanta":       ("South", "Georgia", 1.0),
    "Miami":         ("South", "Florida", 1.0),
    "Houston":       ("South", "Texas", 1.2),
    "Dallas":        ("South", "Texas", 1.1),
    "Charlotte":     ("South", "North Carolina", 0.6),
    "Nashville":     ("South", "Tennessee", 0.5),
    "Chicago":       ("Central", "Illinois", 1.4),
    "Detroit":       ("Central", "Michigan", 0.6),
    "Minneapolis":   ("Central", "Minnesota", 0.6),
    "Columbus":      ("Central", "Ohio", 0.6),
    "Kansas City":   ("Central", "Missouri", 0.5),
    "Los Angeles":   ("West", "California", 2.0),
    "San Francisco": ("West", "California", 1.1),
    "Seattle":       ("West", "Washington", 0.9),
    "Denver":        ("West", "Colorado", 0.7),
    "Phoenix":       ("West", "Arizona", 0.8),
    "Portland":      ("West", "Oregon", 0.5),
}

# category -> (weight, {sub-category: (margin, [(product, list price $)])})
CATALOG = {
    "Electronics": (0.17, {
        "Phones":      (0.20, [("Aurora X Smartphone", 799), ("Aurora Lite Smartphone", 449), ("Volt Rugged Phone", 329)]),
        "Laptops":     (0.17, [("Nimbus 14 Laptop", 1099), ("Nimbus 16 Pro Laptop", 1799), ("Slate 13 Chromebook", 379)]),
        "Audio":       (0.38, [("Echo Wireless Earbuds", 129), ("Studio Over-Ear Headphones", 249), ("Pulse Bluetooth Speaker", 89)]),
        "Accessories": (0.52, [("USB-C Charger 65W", 39), ("Clear Phone Case", 19), ("Wireless Mouse", 29), ("Laptop Sleeve 14in", 35)]),
    }),
    "Home": (0.21, {
        "Furniture":   (0.26, [("Oslo Lounge Chair", 349), ("Fjord Dining Table", 699), ("Birch Bookcase", 189), ("Nordic Desk", 259)]),
        "Kitchen":     (0.35, [("Chef's Knife 8in", 59), ("Cast Iron Skillet", 45), ("Espresso Machine", 299), ("Nonstick Pan Set", 89)]),
        "Decor":       (0.50, [("Linen Throw Pillow", 29), ("Ceramic Vase", 39), ("Round Wall Mirror", 79), ("Scented Candle Set", 24)]),
        "Bedding":     (0.42, [("Percale Sheet Set Queen", 89), ("Down Alternative Duvet", 129), ("Memory Foam Pillow", 49)]),
    }),
    "Apparel": (0.27, {
        "Women":       (0.55, [("Merino Crew Sweater", 79), ("High-Rise Jeans", 69), ("Wrap Dress", 89)]),
        "Men":         (0.52, [("Oxford Shirt", 59), ("Chino Pants", 64), ("Quilted Jacket", 149)]),
        "Kids":        (0.50, [("Kids Hoodie", 32), ("Kids Rain Jacket", 45)]),
        "Shoes":       (0.40, [("Everyday Sneaker", 95), ("Trail Runner", 129), ("Leather Boot", 179)]),
    }),
    "Beauty": (0.19, {
        "Skincare":    (0.62, [("Hydrating Serum", 38), ("Daily SPF 50 Moisturizer", 29), ("Gentle Cleanser", 18)]),
        "Makeup":      (0.60, [("Matte Lipstick", 22), ("Volume Mascara", 19), ("Skin Tint Foundation", 36)]),
        "Fragrance":   (0.55, [("Cedar & Amber Eau de Parfum", 92), ("Citrus Bloom Eau de Toilette", 68)]),
    }),
    "Sports": (0.16, {
        "Fitness":     (0.35, [("Adjustable Dumbbells", 299), ("Yoga Mat Pro", 59), ("Resistance Band Set", 25)]),
        "Outdoor":     (0.40, [("2-Person Tent", 189), ("Insulated Water Bottle", 32), ("Daypack 28L", 79)]),
        "Cycling":     (0.25, [("Commuter Bike", 649), ("Bike Helmet", 59), ("LED Bike Light Set", 35)]),
    }),
}
SEGMENTS = [("Consumer", 0.62), ("Corporate", 0.22), ("Small Business", 0.16)]
SHIP = [("Standard", 0.58, (4, 7)), ("Express", 0.25, (2, 3)), ("Next Day", 0.11, (1, 1)), ("Same Day", 0.06, (0, 0))]
MONTH_SEASON = {1: 0.72, 2: 0.78, 3: 0.92, 4: 0.95, 5: 1.0, 6: 0.98, 7: 0.97, 8: 1.06, 9: 0.94, 10: 1.0, 11: 1.38, 12: 1.62}


def pick(pairs):
    r, acc = random.random() * sum(w for _, w in pairs), 0.0
    for item, w in pairs:
        acc += w
        if r <= acc:
            return item
    return pairs[-1][0]


def black_friday_week(d):
    # Thanksgiving is the fourth Thursday of November; the week runs Thursday to Wednesday.
    first = date(d.year, 11, 1)
    thanksgiving = first + timedelta(days=(3 - first.weekday()) % 7 + 21)
    return thanksgiving <= d < thanksgiving + timedelta(days=7)


def channel_mix(d):
    t = (d - START).days / (END - START).days  # 0 .. 1 over the three years
    return [("Store", 0.56 - 0.16 * t), ("Online", 0.34 + 0.05 * t), ("Mobile App", 0.10 + 0.11 * t)]


def category_weight(cat, sub, d, bf):
    w = 1.0
    if cat == "Electronics" and bf:
        w *= 3.0
    if cat == "Electronics" and d.month == 12:
        w *= 1.4
    if sub in ("Cycling", "Outdoor"):
        w *= {3: 1.3, 4: 1.7, 5: 2.0, 6: 2.1, 7: 1.9, 8: 1.5, 9: 1.1}.get(d.month, 0.55)
    if cat == "Apparel" and d.month in (9, 10):
        w *= 1.2
    if cat == "Beauty" and d.month in (2, 5, 12):
        w *= 1.3   # Valentine's Day, Mother's Day, gifts
    return w


def discount_for(cat, sub, region, segment, d, bf, qty):
    if bf and cat == "Electronics":
        return random.choice([0.2, 0.25, 0.3])
    if d.month == 1 and cat == "Apparel":
        return random.choice([0.3, 0.4, 0.5])
    if sub == "Furniture" and region == "Central" and random.random() < 0.85:
        return random.choice([0.35, 0.4, 0.45])
    if segment != "Consumer" and qty >= 5:
        return random.choice([0.1, 0.15])
    if d.month in (11, 12) and random.random() < 0.35:
        return random.choice([0.1, 0.15, 0.2])
    return random.choice([0.0] * 7 + [0.1, 0.15, 0.2])


def generate(scale=1.0, n_customers=1400):
    """Yield order lines as dicts. scale multiplies orders per day; the demo uses 1."""
    customers = []
    city_pairs = [(c, w) for c, (_, _, w) in CITIES.items()]
    for k in range(n_customers):
        customers.append(dict(id=f"CU-{10001 + k}", city=pick(city_pairs), segment=pick(SEGMENTS),
                              loyalty=random.paretovariate(2.2)))
    # Cumulative weights + bisect: the same draw as pick() over (customer, loyalty), in O(log n).
    cust_cum, acc = [], 0.0
    for c in customers:
        acc += c["loyalty"]
        cust_cum.append(acc)
    id_width = 6 if scale == 1.0 else 8

    n_orders = 0
    d = START
    while d <= END:
        years = (d - START).days / 365.25
        bf = black_friday_week(d)
        lam = scale * ORDERS_PER_DAY * (1.12 ** years) * MONTH_SEASON[d.month] * (1.15 if d.weekday() >= 5 else 1.0) * (2.2 if bf else 1.0)
        n_today = max(0, round(random.gauss(lam, lam ** 0.5)))
        for _ in range(n_today):
            n_orders += 1
            cust = customers[min(len(customers) - 1, bisect.bisect_left(cust_cum, random.random() * cust_cum[-1]))]
            region, state, _ = CITIES[cust["city"]]
            channel = pick(channel_mix(d))
            if channel == "Store":
                ship_mode, days = "In Store", 0
            else:
                ship_mode = pick([(m, w) for m, w, _ in SHIP])
                lo, hi = next(r for m, _, r in SHIP if m == ship_mode)
                days = random.randint(lo, hi)
            order_id = f"R-{d.year}-{n_orders:0{id_width}d}"
            lines = pick([(1, 0.5), (2, 0.28), (3, 0.14), (4, 0.08)])
            for _ in range(lines):
                cat = pick([(c, w) for c, (w, _) in CATALOG.items()])
                subs = CATALOG[cat][1]
                sub = pick([(s, category_weight(cat, s, d, bf)) for s in subs])
                margin, products = subs[sub]
                product, list_price = random.choice(products)
                cheap = list_price < 60
                qty = pick([(1, 0.62), (2, 0.24), (3, 0.09), (4, 0.05)]) if cheap else pick([(1, 0.86), (2, 0.12), (3, 0.02)])
                if cust["segment"] != "Consumer" and random.random() < 0.4:
                    if cheap or sub in ("Accessories", "Kitchen", "Decor"):
                        qty = random.randint(5, 12)   # bulk orders of small items
                    elif sub == "Laptops":
                        qty = random.randint(2, 4)    # a few laptops for the team
                price = round(list_price * (1.04 ** int(years)) * random.uniform(0.98, 1.02), 2)
                disc = discount_for(cat, sub, region, cust["segment"], d, bf, qty)
                sales = round(price * qty * (1 - disc), 2)
                cost = price * qty * (1 - margin) * random.uniform(0.96, 1.04)
                if channel != "Store":
                    cost += {"Standard": 4, "Express": 9, "Next Day": 15, "Same Day": 22}[ship_mode] / lines
                profit = round(sales - cost, 2)
                p_return = 0.04 + (0.03 if channel != "Store" else 0) + (0.2 if sub == "Shoes" and channel != "Store" else 0) \
                    + (0.05 if cat == "Apparel" and channel != "Store" else 0)
                returned = random.random() < p_return
                yield {
                    "Order ID": order_id,
                    "Order Date": d.isoformat(),
                    "Ship Date": (d + timedelta(days=days)).isoformat(),
                    "Ship Mode": ship_mode,
                    "Days to Ship": days,
                    "Channel": channel,
                    "Customer ID": cust["id"],
                    "Segment": cust["segment"],
                    "Region": region,
                    "State": state,
                    "City": cust["city"],
                    "Category": cat,
                    "Sub-Category": sub,
                    "Product": product,
                    "Quantity": qty,
                    "Unit Price ($)": f"{price:.2f}",
                    "Discount (%)": round(disc * 100),
                    "Sales ($)": f"{sales:.2f}",
                    "Profit ($)": f"{profit:.2f}",
                    "Returned": "Yes" if returned else "No",
                    "Returned Units": qty if returned else 0,
                }
        d += timedelta(days=1)


def write_demo():
    rows = list(generate())
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(rows[0].keys()), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    text = buf.getvalue()

    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.csv"):
        if old.name != NAME:
            old.unlink()
    (OUT / NAME).write_text(text, encoding="utf-8")
    (OUT / "demo-data.js").write_text(
        "/* Generated by tools/make_demo_data.py - fictional data for the Demo button. */\n"
        "window.DWA42_DEMO_CSV = " + json.dumps(text) + ";\n",
        encoding="utf-8",
    )
    orders = len({r["Order ID"] for r in rows})
    print(f"{len(rows)} demo rows, {orders} orders -> {OUT / NAME} ({len(text) / 1e6:.2f} MB)")


def write_big(n_rows, out):
    """Stream exactly n_rows order lines to out (a little volume is cut from 31 December)."""
    scale = n_rows / 6420 * 1.004   # about 6,420 lines per unit of scale; a 0.4 % margin, cut on 31 Dec
    out.parent.mkdir(parents=True, exist_ok=True)
    t0, k = time.time(), 0
    with out.open("w", encoding="utf-8", newline="") as fh:
        w = None
        for row in generate(scale=scale, n_customers=max(1400, int(1400 * scale ** 0.75))):
            if w is None:
                w = csv.DictWriter(fh, fieldnames=list(row.keys()), lineterminator="\n")
                w.writeheader()
            w.writerow(row)
            k += 1
            if k % 500000 == 0:
                print(f"  {k:,} rows, {time.time() - t0:.0f} s", flush=True)
            if k >= n_rows:
                break
    print(f"{k:,} rows -> {out} ({out.stat().st_size / 1e6:.0f} MB, {time.time() - t0:.0f} s)")


def main(argv):
    if "--rows" not in argv:
        return write_demo()
    n = int(float(argv[argv.index("--rows") + 1]))
    label = f"{n // 1_000_000}M" if n % 1_000_000 == 0 else f"{n // 1000}k" if n % 1000 == 0 else str(n)
    out = Path(argv[argv.index("--out") + 1]).expanduser() if "--out" in argv else Path.home() / "DWA42-test-data" / f"retail-sales-{label}.csv"
    write_big(n, out)


if __name__ == "__main__":
    main(sys.argv[1:])
