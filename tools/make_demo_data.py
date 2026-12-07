#!/usr/bin/env python3
"""Generate DataWise Academy's own (fictional) sales table, used by DWA42's Demo button.

One row = one line of a deal sold by DataWise Academy, a data & AI training company, January 2023
to December 2025. A deal bundles 1 to 4 lines (for example a bank buying Data Literacy for All
on-site, then SQL & Data Modelling live virtual and GenAI for Business self-paced seats). Every
client, deal, price and figure is made up: client names are invented companies, universities and
agencies; country names only give the demo a world shape. Deterministic (fixed seed): the same on
every build.

Measures: List Price ($) is the price per learner for the programme and format; List Value ($) is
list price x learners; Revenue ($) is list value after the Discount (%); Delivery Cost ($) is
trainer days, travel (on-site), venue and materials, platform hosting and the partner or
marketplace commission; Gross Margin ($) is revenue minus delivery cost. Training Days are
instructor-led days delivered (0 for self-paced). Satisfaction Score (1-5) is the end-of-course
rating; Renewed says whether the client bought again within twelve months of the deal.

Stories built into the data, for workshop exercises (numbers MEASURED on the generated file):
  * GenAI / AI Agents boom: the AI family (GenAI for Business, AI Agents Bootcamp, Machine
    Learning in Practice) goes from 20.5 % of revenue in 2023 to 31.5 % in 2024 and 44.7 % in
    2025. AI Agents Bootcamp launches in April 2024 ($1.83 M in 2024, $3.18 M in 2025).
  * Budget calendar: corporates spend their training budget in Q4 (November-December carry
    29.2 % of corporate revenue, against 16.7 % for two average months); universities buy for
    the academic year (September alone is 29.2 % of university revenue, July 1.3 %).
  * On-site costs: on-site has the highest list price per learner ($1,740 against $1,152 live
    virtual, $989 blended, $219 self-paced) but the lowest margin (24.7 % against 37.2 % live
    virtual, 48.2 % blended, 61.1 % self-paced), because of trainer travel and venues.
  * Discounts eat margin: Victor Hale (Europe) gives 32.7 % off on average against 5.3 % for
    everyone else; his gross margin is 23.9 % against 38.1 %.
  * Marketplace: the platform marketplace brings 27.9 % of learners but 8.7 % of revenue
    ($219 per learner against $903 for direct sales).
  * Churn: Kestrel Global Bank, the largest client ($1.07 M in 2023, $1.23 M in 2024), rates its
    H2 2024 courses 2.35 on average (4.31 before), renews none of them and buys nothing in 2025.
  * Satisfaction drives renewal: deals with an average score of 4.5 or more renew 77.2 % of the
    time, 3.5 to 4.49 42.2 %, below 3.5 only 6.2 %. Renewed lines average 4.40, the others 3.80.
  * Middle East growth: revenue grows from $0.69 M in 2023 to $1.36 M in 2024 and $2.61 M in
    2025 (x3.8), from 3.4 % to 10.5 % of the total.
  * List prices rise about 4 % a year.
Totals: 6,468 lines, 4,024 deals, 250 named clients plus individual learners, $67.9 M revenue
($20.3 M, $22.8 M, $24.8 M by year), 36.8 % gross margin.

Writes src/samples/datawise-academy-sales.csv and src/samples/demo-data.js.

Large test files (same columns and stories, more clients and deals), streamed to disk so memory
stays flat; they are not part of the build or of Git:

    python3 tools/make_demo_data.py --rows 5000000 [--out path.csv]
    # default: ~/DWA42-test-data/datawise-academy-sales-5M.csv
"""
import bisect
import csv
import io
import json
import math
import random
import sys
import time
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "src" / "samples"
NAME = "datawise-academy-sales.csv"
random.seed(42)

START, END = date(2023, 1, 1), date(2025, 12, 31)
DEALS_PER_DAY = 3.5   # working days, at the start; grows about 10 % a year
ROWS_PER_SCALE = 6468  # lines produced at scale 1 (for --rows)

# region -> (weight, yearly growth factor, {country: weight})
REGIONS = {
    "North America": (3.0, 1.06, {"United States": 3.0, "Canada": 0.8}),
    "Europe":        (3.2, 1.05, {"France": 1.2, "United Kingdom": 1.1, "Germany": 1.0, "Netherlands": 0.5,
                                  "Switzerland": 0.5, "Spain": 0.5, "Belgium": 0.4}),
    "Middle East":   (0.26, 2.1, {"United Arab Emirates": 1.2, "Saudi Arabia": 1.0, "Qatar": 0.4}),
    "Asia-Pacific":  (1.2, 1.08, {"Singapore": 0.8, "Australia": 0.8, "Japan": 0.5, "India": 0.6}),
    "Latin America": (0.7, 1.04, {"Brazil": 0.8, "Mexico": 0.7, "Chile": 0.3, "Colombia": 0.3}),
}

# Sales reps by region; Victor Hale discounts heavily.
REPS = {
    "North America": [("Megan Torres", 1.0), ("Daniel Brooks", 1.0)],
    "Europe":        [("Claire Dubois", 1.0), ("Victor Hale", 0.9), ("Sofia Lindqvist", 0.8)],
    "Middle East":   [("Omar Haddad", 1.0)],
    "Asia-Pacific":  [("Priya Raman", 1.0), ("Kenji Watanabe", 0.7)],
    "Latin America": [("Lucia Herrera", 1.0)],
}
HEAVY_DISCOUNTER = "Victor Hale"
SELF_SERVE = "Self-serve (online)"

# programme -> (family, instructor days, list price per learner in live virtual, $ in 2023)
PROGRAMMES = {
    "Data Literacy for All":        ("Foundations", 2, 650),
    "Data Storytelling":            ("Foundations", 1, 550),
    "Excel to Python":              ("Technical", 3, 1100),
    "SQL & Data Modelling":         ("Technical", 3, 1150),
    "BI & Dashboards":              ("Technical", 2, 900),
    "Machine Learning in Practice": ("AI", 4, 1800),
    "GenAI for Business":           ("AI", 1, 750),
    "AI Agents Bootcamp":           ("AI", 4, 2200),
    "Data Strategy for Executives": ("Leadership", 2, 2400),
    "FAIR Data & Governance":       ("Leadership", 2, 1500),
}
AGENTS_LAUNCH = date(2024, 4, 1)

# format -> (price factor, share of the instructor days delivered)
FORMATS = {"On-site": (1.45, 1.0), "Live virtual": (1.0, 1.0), "Blended": (0.9, 0.5), "Self-paced": (0.2, 0.0)}

CLIENT_TYPES = {  # type -> (share of deals, monthly seasonality)
    "Corporate":           (0.42, {1: 0.8, 2: 0.9, 3: 1.0, 4: 1.0, 5: 1.0, 6: 0.9, 7: 0.6, 8: 0.5, 9: 1.0, 10: 1.1, 11: 1.7, 12: 1.9}),
    "University & School": (0.13, {1: 1.0, 2: 0.7, 3: 0.6, 4: 0.5, 5: 0.4, 6: 0.3, 7: 0.15, 8: 1.4, 9: 3.6, 10: 1.6, 11: 0.8, 12: 0.4}),
    "Public Sector":       (0.10, {1: 0.7, 2: 0.9, 3: 1.4, 4: 1.0, 5: 1.0, 6: 1.1, 7: 0.6, 8: 0.5, 9: 1.0, 10: 1.0, 11: 1.3, 12: 1.2}),
    "Individual":          (0.35, {1: 1.6, 2: 1.2, 3: 1.0, 4: 0.9, 5: 0.9, 6: 0.8, 7: 0.8, 8: 0.8, 9: 1.2, 10: 1.0, 11: 1.0, 12: 0.8}),
}
INDUSTRIES = ["Financial Services", "Healthcare & Pharma", "Manufacturing", "Technology", "Energy & Utilities",
              "Consumer Goods", "Telecom & Media", "Consulting", "Transport & Logistics"]
CORP_SUFFIX = {
    "Financial Services": ["Bank", "Capital", "Insurance", "Mutual"], "Healthcare & Pharma": ["Pharma", "Health", "Biosciences", "Clinics"],
    "Manufacturing": ["Industries", "Components", "Machining", "Materials"], "Technology": ["Software", "Systems", "Labs", "Cloud"],
    "Energy & Utilities": ["Energy", "Power", "Utilities", "Renewables"], "Consumer Goods": ["Foods", "Brands", "Home", "Beverages"],
    "Telecom & Media": ["Telecom", "Media", "Networks", "Broadcasting"], "Consulting": ["Advisory", "Partners", "Consulting", "Group"],
    "Transport & Logistics": ["Logistics", "Freight", "Airways", "Shipping"],
}
NAME_ROOTS = ["Kestrel", "Altavia", "Brightmoor", "Corvalis", "Dunmore", "Elmstead", "Ferrovia", "Glenhaven", "Halcyon", "Ironbridge",
              "Juniper", "Kaldera", "Lumora", "Marlowe", "Norland", "Orchard Point", "Pellucid", "Quarrystone", "Riverton", "Solenne",
              "Tidewater", "Umbrel", "Valemont", "Westerly", "Xanthe", "Yarrowby", "Zephyrine", "Ashcombe", "Bellmare", "Cindervale",
              "Deltaro", "Evermont", "Falkreach", "Granitas", "Harrowgate", "Isolde", "Jasperline", "Kingsmere", "Larkfield", "Meridale",
              "Nightingale", "Oakhurst", "Pinecrest", "Quillon", "Ravensholt", "Silverleaf", "Thornbury", "Ulverby", "Vantora", "Wrenfield"]
UNI_FORMS = ["{} University", "University of {}", "{} Business School", "{} Institute of Technology", "{} School of Management",
             "{} Polytechnic"]
PUBLIC_FORMS = ["{} City Council", "{} Health Authority", "{} Statistics Office", "Ministry of Digital Affairs ({})",
                "{} Regional Government", "{} Customs Agency", "{} Water Board"]
CHURN_CLIENT = "Kestrel Global Bank"


def pick(pairs):
    r, acc = random.random() * sum(w for _, w in pairs), 0.0
    for item, w in pairs:
        acc += w
        if r <= acc:
            return item
    return pairs[-1][0]


def make_clients(n_clients):
    """Named clients (corporates, universities, public bodies), each with a home country and rep."""
    clients, used = [], set()
    n_corp, n_uni = int(n_clients * 0.66), int(n_clients * 0.2)
    for k in range(n_clients):
        ctype = "Corporate" if k < n_corp else "University & School" if k < n_corp + n_uni else "Public Sector"
        region = pick([(r, w) for r, (w, _, _) in REGIONS.items()])
        country = pick(list(REGIONS[region][2].items()))
        for attempt in range(50):
            root = random.choice(NAME_ROOTS)
            if ctype == "Corporate":
                industry = random.choice(INDUSTRIES)
                name = f"{root} {random.choice(CORP_SUFFIX[industry])}"
            elif ctype == "University & School":
                industry, name = "Higher Education", random.choice(UNI_FORMS).format(root)
            else:
                industry, name = "Government", random.choice(PUBLIC_FORMS).format(root)
            if attempt > 10:
                name += f" {k}"
            if name not in used and name != CHURN_CLIENT:
                break
        used.add(name)
        rep = pick(REPS[region])
        clients.append(dict(name=name, type=ctype, industry=industry, region=region, country=country, rep=rep,
                            size=random.paretovariate(1.8)))
    # The big bank that leaves at the end of 2024.
    clients.append(dict(name=CHURN_CLIENT, type="Corporate", industry="Financial Services", region="North America",
                        country="United States", rep="Megan Torres", size=6.0))
    return clients


def programme_weights(d, ctype):
    t = (d - START).days / 365.25   # years since January 2023
    ai = 1.0 + 1.1 * max(0.0, t - 0.8)   # GenAI takes off from late 2023
    w = {
        "Data Literacy for All": 1.6, "Data Storytelling": 0.8, "Excel to Python": 1.3, "SQL & Data Modelling": 1.2,
        "BI & Dashboards": 1.3, "Machine Learning in Practice": 0.8 * (1 + 0.15 * t),
        "GenAI for Business": 0.5 * ai * ai, "AI Agents Bootcamp": 0.0 if d < AGENTS_LAUNCH else 0.25 + 0.45 * (t - 1.25),
        "Data Strategy for Executives": 0.5, "FAIR Data & Governance": 0.5,
    }
    if ctype == "University & School":
        w.update({"FAIR Data & Governance": 1.6, "Data Strategy for Executives": 0.1, "Excel to Python": 1.8})
    elif ctype == "Public Sector":
        w.update({"FAIR Data & Governance": 1.4, "Data Literacy for All": 2.2})
    elif ctype == "Individual":
        w.update({"Data Strategy for Executives": 0.05, "FAIR Data & Governance": 0.1, "Data Literacy for All": 0.6})
    return list(w.items())


def format_for(ctype, family, channel):
    if channel == "Platform marketplace":
        return pick([("Self-paced", 0.92), ("Live virtual", 0.08)])
    if ctype == "Individual":
        return pick([("Live virtual", 0.7), ("Blended", 0.3)])
    if family == "Leadership":
        return pick([("On-site", 0.6), ("Live virtual", 0.3), ("Blended", 0.1)])
    if ctype == "University & School":
        return pick([("Blended", 0.4), ("On-site", 0.25), ("Self-paced", 0.2), ("Live virtual", 0.15)])
    return pick([("On-site", 0.33), ("Live virtual", 0.37), ("Blended", 0.15), ("Self-paced", 0.15)])


def channel_for(ctype, client):
    if ctype == "Individual":
        return pick([("Platform marketplace", 0.85), ("Referral", 0.05), ("Direct", 0.10)])
    if ctype == "University & School":
        return pick([("University partner", 0.7), ("Direct", 0.3)])
    if client["region"] in ("Middle East", "Latin America"):
        return pick([("Direct", 0.5), ("Referral", 0.3), ("University partner", 0.1), ("Platform marketplace", 0.1)])
    return pick([("Direct", 0.7), ("Referral", 0.15), ("University partner", 0.05), ("Platform marketplace", 0.1)])


def learners_for(ctype, fmt, family, channel):
    if ctype == "Individual":
        return 1
    if fmt == "Self-paced":
        return random.randint(15, 150) if channel == "Platform marketplace" else random.randint(10, 60)
    if family == "Leadership":
        return random.randint(6, 16)
    if ctype == "University & School":
        return random.randint(10, 30)
    return random.randint(6, 18)


def discount_for(ctype, rep, channel, d):
    if rep == HEAVY_DISCOUNTER:
        return random.choice([0.25, 0.3, 0.35, 0.4])
    if ctype == "Individual":
        return random.choice([0.0] * 6 + [0.1, 0.2]) if channel == "Platform marketplace" else 0.0
    if ctype == "University & School":
        return random.choice([0.1, 0.15])
    if ctype == "Public Sector":
        return random.choice([0.05, 0.1])
    base = random.choice([0.0, 0.0, 0.05, 0.1])
    return base + (0.05 if d.month == 12 and random.random() < 0.4 else 0.0)


COMMISSION = {"Direct": 0.0, "Referral": 0.10, "University partner": 0.20, "Platform marketplace": 0.30}


def generate(scale=1.0, n_clients=250):
    """Yield deal lines as dicts. scale multiplies deals per day; the demo uses 1."""
    clients = make_clients(n_clients)
    by_type = {}
    for c in clients:
        by_type.setdefault(c["type"], []).append(c)
    cum = {}
    for t, cs in by_type.items():
        acc, lst = 0.0, []
        for c in cs:
            acc += c["size"]
            lst.append(acc)
        cum[t] = lst
    id_width = 5 if scale == 1.0 else 8
    region_pairs = [(r, w) for r, (w, _, _) in REGIONS.items()]

    n_deals = 0
    d = START
    while d <= END:
        years = (d - START).days / 365.25
        weekend = d.weekday() >= 5
        for ctype, (share, season) in CLIENT_TYPES.items():
            if weekend and ctype != "Individual":
                continue
            lam = scale * DEALS_PER_DAY * share * (1.10 ** years) * season[d.month] * (1.4 if ctype == "Individual" and not weekend else 1.0)
            if ctype == "Individual" and weekend:
                lam *= 0.9
            n_today = max(0, round(random.gauss(lam, lam ** 0.5))) if lam > 3 else sum(random.random() < lam / 4 for _ in range(4))
            for _ in range(n_today):
                if ctype == "Individual":
                    region = pick([(r, w * (g ** years)) for (r, w), (_, (_, g, _)) in zip(region_pairs, REGIONS.items())])
                    client = dict(name="Individual learner", type="Individual", industry="Individual learner", region=region,
                                  country=pick(list(REGIONS[region][2].items())), rep=SELF_SERVE)
                else:
                    pool, cw = by_type[ctype], cum[ctype]
                    while True:
                        client = pool[min(len(pool) - 1, bisect.bisect_left(cw, random.random() * cw[-1]))]
                        if client["name"] == CHURN_CLIENT and d.year >= 2025:
                            continue
                        # Regions grow at different speeds (the Middle East doubles every year).
                        g = REGIONS[client["region"]][1] ** years / 2.0 ** years
                        if random.random() < g:
                            break
                n_deals += 1
                deal_id = f"DWA-{d.year}-{n_deals:0{id_width}d}"
                channel = channel_for(ctype, client)
                rep = client["rep"] if channel != "Platform marketplace" or ctype != "Individual" else SELF_SERVE
                if ctype == "Individual" and channel != "Platform marketplace":
                    rep = pick(REPS[client["region"]])
                n_lines = 1 if ctype == "Individual" else pick([(1, 0.35), (2, 0.3), (3, 0.2), (4, 0.15)])
                if client["name"] == CHURN_CLIENT:
                    n_lines = random.choice([3, 4])
                disc = discount_for(ctype, rep, channel, d)
                progs = set()
                lines = []
                for _ in range(n_lines):
                    prog = pick([(p, w) for p, w in programme_weights(d, ctype) if p not in progs])
                    progs.add(prog)
                    family, days, base_price = PROGRAMMES[prog]
                    fmt = format_for(ctype, family, channel)
                    learners = learners_for(ctype, fmt, family, channel)
                    if client["name"] == CHURN_CLIENT and fmt != "Self-paced":
                        learners = random.randint(25, 40)
                    pf, day_share = FORMATS[fmt]
                    list_price = round(base_price * pf * (1.04 ** int(years)) * random.uniform(0.98, 1.02), 2)
                    cohorts = max(1, math.ceil(learners / 20))
                    t_days = days * day_share * cohorts
                    t_days = int(round(t_days)) if fmt != "Blended" else max(1, int(round(t_days)))
                    list_value = list_price * learners
                    revenue = list_value * (1 - disc)
                    # Trainer days; an individual takes one seat in an open cohort of about 12.
                    cost = t_days * 2600 * random.uniform(0.95, 1.05) / (12 if ctype == "Individual" else 1)
                    if fmt == "On-site":
                        cost += t_days * (2400 if client["region"] != "Europe" else 1600) * random.uniform(0.85, 1.15)   # travel
                        cost += learners * 45                                  # venue, catering, materials
                    if fmt in ("Self-paced", "Blended"):
                        cost += learners * 18                                  # platform hosting
                    cost += revenue * (0.10 + COMMISSION[channel])            # coordination, content, commission
                    margin = revenue - cost
                    sat = 4.3 + {"On-site": 0.25, "Live virtual": 0.0, "Blended": 0.1, "Self-paced": -0.55}[fmt]
                    if prog == "AI Agents Bootcamp":
                        sat += 0.2
                    if client["name"] == CHURN_CLIENT and d >= date(2024, 7, 1):
                        sat -= 2.0
                    score = min(5, max(1, round(random.gauss(sat, 0.75))))
                    lines.append(dict(prog=prog, family=family, fmt=fmt, learners=learners, t_days=t_days,
                                      list_price=list_price, list_value=list_value, revenue=revenue, cost=cost,
                                      margin=margin, score=score))
                mean_score = sum(l["score"] for l in lines) / len(lines)
                p_renew = 1 / (1 + math.exp(-2.4 * (mean_score - 3.95)))
                if ctype == "Individual":
                    p_renew *= 0.6
                renewed = random.random() < p_renew
                if client["name"] == CHURN_CLIENT and d >= date(2024, 7, 1):
                    renewed = False
                for l in lines:
                    yield {
                        "Order Date": d.isoformat(),
                        "Deal ID": deal_id,
                        "Client": client["name"],
                        "Client Type": ctype,
                        "Industry": client["industry"],
                        "Region": client["region"],
                        "Country": client["country"],
                        "Programme": l["prog"],
                        "Programme Family": l["family"],
                        "Format": l["fmt"],
                        "Channel": channel,
                        "Sales Rep": rep,
                        "Learners": l["learners"],
                        "Training Days": l["t_days"],
                        "List Price ($)": f"{l['list_price']:.2f}",
                        "List Value ($)": f"{l['list_value']:.2f}",
                        "Discount (%)": round(disc * 100),
                        "Revenue ($)": f"{l['revenue']:.2f}",
                        "Delivery Cost ($)": f"{l['cost']:.2f}",
                        "Gross Margin ($)": f"{l['margin']:.2f}",
                        "Satisfaction Score (1-5)": l["score"],
                        "Renewed": "Yes" if renewed else "No",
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
    deals = len({r["Deal ID"] for r in rows})
    print(f"{len(rows)} demo rows, {deals} deals -> {OUT / NAME} ({len(text) / 1e6:.2f} MB)")


def write_big(n_rows, out):
    """Stream exactly n_rows deal lines to out (the last days of December may be cut)."""
    scale = n_rows / ROWS_PER_SCALE * 1.03   # a 3 % margin, cut in late December
    out.parent.mkdir(parents=True, exist_ok=True)
    t0, k = time.time(), 0
    with out.open("w", encoding="utf-8", newline="") as fh:
        w = None
        for row in generate(scale=scale, n_clients=max(250, int(250 * scale ** 0.75))):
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
    out = Path(argv[argv.index("--out") + 1]).expanduser() if "--out" in argv else Path.home() / "DWA42-test-data" / f"datawise-academy-sales-{label}.csv"
    write_big(n, out)


if __name__ == "__main__":
    main(sys.argv[1:])
