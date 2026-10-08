"""
Merge every research pass into the live catalog the analyzer loads.

Reads one or more workflow output files (each: {"result":{"entries":[...]}} or
{"entries":[...]}), validates, dedupes by item name, and writes both:
  site/assets/catalog.json  (for the future real backend / eval set)
  site/assets/catalog.js    (window.__FLIPIZ_CATALOG global — works on file://)

Usage:
  python build_catalog.py <output1.json> [<output2.json> ...]
"""
import json, sys, os

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(ROOT, "site", "assets")

def load_entries(path):
    d = json.load(open(path, encoding="utf-8", errors="replace"))
    r = d.get("result", d)
    if isinstance(r, str):
        r = json.loads(r)
    return r.get("entries", [])

def valid(e):
    need = ("kw", "item", "low", "median", "high", "n", "days", "platform", "points", "watch")
    if not all(k in e for k in need):
        return False
    if not e["kw"] or not isinstance(e["kw"], list):
        return False
    try:
        if not (e["low"] <= e["median"] <= e["high"]) or e["median"] <= 0:
            return False
    except TypeError:
        return False
    return True

def main(paths):
    raw = []
    for p in paths:
        n = len(raw)
        raw += load_entries(p)
        print(f"  {os.path.basename(p)}: +{len(raw)-n}")

    seen, clean = set(), []
    plats = {"ebay", "poshmark", "mercari", "depop", "grailed"}
    for e in raw:
        if not valid(e):
            continue
        key = e["item"].lower().strip()
        if key in seen:
            continue
        seen.add(key)
        e["kw"] = sorted({str(k).lower().strip() for k in e["kw"] if str(k).strip()})
        if e["platform"] not in plats:
            e["platform"] = "ebay"
        clean.append({k: e[k] for k in
                      ("kw", "item", "category", "low", "median", "high",
                       "n", "days", "platform", "points", "watch")})

    # catalog.json (low/median/high shape)
    out = {"generated": "2026-08-01", "count": len(clean), "entries": clean}
    jpath = os.path.join(SITE, "catalog.json")
    json.dump(out, open(jpath, "w", encoding="utf-8"),
              ensure_ascii=False, separators=(",", ":"))

    # catalog.js (internal seed shape, offline-safe global)
    norm = [{
        "kw": e["kw"], "item": e["item"], "era": None,
        "median": e["median"], "p25": e["low"], "p75": e["high"],
        "n": e["n"], "days": e["days"], "ship": 12,
        "platform": e["platform"], "points": e["points"],
        "watch": e["watch"], "retail": None
    } for e in clean]
    js = ("/* Auto-generated resale catalog — {} researched items (2026-08).\n"
          "   Loaded as a global so it works offline (file://) without fetch. */\n"
          "window.__FLIPIZ_CATALOG = {};\n").format(
              len(norm), json.dumps(norm, ensure_ascii=False, separators=(",", ":")))
    jspath = os.path.join(SITE, "catalog.js")
    open(jspath, "w", encoding="utf-8").write(js)

    print(f"\n{len(clean)} unique items -> catalog.json ({os.path.getsize(jpath)} b), "
          f"catalog.js ({os.path.getsize(jspath)} b)")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    main(sys.argv[1:])
