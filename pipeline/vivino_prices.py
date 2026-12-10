#!/usr/bin/env python3
"""WineChecker: turn Vivino vintage medians into data/<id>/prices.json.

Inputs:
  data/<id>/lots.json
  data/<id>/vivino_map.json      {"<lot wine name>": [vivino_wine_id, "exact"|"likely"]}
  data/<id>/vivino_medians.json  {"<vivino_wine_id>": {"t": page title, "out": {"<year>": [amount_hkd, kind]}}}
     (collected in a browser from the public wine page /en/w/<id>; median HK$ per 750 ml, ship-to Hong Kong)

Run: python3 pipeline/vivino_prices.py 187 && python3 pipeline/value.py 187
"""
import json, os, statistics, sys
from datetime import date

aid = sys.argv[1] if len(sys.argv) > 1 else "187"
d = os.path.join("data", aid)
lots = json.load(open(os.path.join(d, "lots.json"), encoding="utf-8"))["lots"]
wmap = json.load(open(os.path.join(d, "vivino_map.json"), encoding="utf-8"))
med = json.load(open(os.path.join(d, "vivino_medians.json"), encoding="utf-8"))

rows, miss = [], []
for l in lots:
    if l["category"] != "Wine" or l.get("mixed") or l["wine"] not in wmap or not l.get("vintage"):
        continue
    wid, conf = wmap[l["wine"]]
    m = med.get(str(wid)) or {}
    years = m.get("out") or {}
    v = years.get(str(l["vintage"]))
    if not v:
        miss.append((l["lot_no"], l["title"]))
        continue
    amt = float(v[0])
    others = [float(x[0]) for y, x in years.items() if x and abs(int(y) - l["vintage"]) <= 15]
    mid = statistics.median(others) if others else amt
    c = conf
    if mid and (amt < 0.35 * mid or amt > 4 * mid):
        c = "check"
    rows.append({"lot_id": l["lot_id"], "wine_key": l["wine"], "source": "vivino",
                 "price_750_hkd": round(amt, 2), "currency_orig": "HKD", "price_orig": amt,
                 "price_kind": "median", "url": f"https://www.vivino.com/en/w/{wid}?year={l['vintage']}",
                 "vivino_name": (m.get("t") or "").split(" | ")[0], "date": date.today().isoformat(),
                 "confidence": c})
json.dump(rows, open(os.path.join(d, "prices.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(f"{len(rows)} lots priced; {len(miss)} mapped lots with no Vivino price for that vintage")
for x in miss: print("  no vintage price:", *x)
