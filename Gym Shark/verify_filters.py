"""Filter parity test for every sort view.

Two layers, because the live catalog changes during the day:
  1. LOGIC: the local filter engine, run on a live snapshot taken at test time, must equal live Algolia and the live
     website (product set, order, disjunctive facet counts) for hundreds of filter/sort combinations.
  2. FRESHNESS: the saved dataset (products.json) is diffed against that snapshot and every change is reported
     (products added/removed per view, filter-relevant attribute changes).

Usage: python verify_filters.py [--combos 500] [--site-combos 50] [--seed 7]
Writes output/<collection>_<gender>/filter_parity_report.json
"""
import argparse
import copy
import json
import random
import sys
import time
from collections import OrderedDict

import requests

from filter_engine import PANEL_FACETS, Catalog, _norm
from gsutil import save_json
from scraper import (EXTRA_FILTER_ATTRS, SITE_BASE_PARAMS, SITE_FACETS, SORTS, UA, algolia, next_data, price_buckets)

SNAP_ATTRS = [a for a in dict.fromkeys(SITE_FACETS + EXTRA_FILTER_ATTRS) if a not in ("product-type", "price")]


def live_snapshot(meta):
    ff = [[meta["collection_filter"]]]
    sorts, groups = {}, OrderedDict()
    for s in SORTS:
        idx = meta["sorts"][s]["index"]
        res = algolia({**SITE_BASE_PARAMS, "hitsPerPage": 1000, "facetFilters": ff, "facets": SNAP_ATTRS + ["price"],
                       "maxValuesPerFacet": 1000, "attributesToRetrieve": ["objectID", "handle", "price"] + SNAP_ATTRS}, index=idx)
        sorts[s] = {"index": idx, "hits": res["hits"], "facetable": sorted(k for k in (res.get("facets") or {}) if k != "price"),
                    "stats": (res.get("facets_stats") or {}).get("price", {})}
        groups.setdefault(tuple(sorted(h["objectID"] for h in res["hits"])), []).append(s)
    live_meta = copy.deepcopy(meta)
    view_names = {}
    for ids, names in groups.items():
        vname = "default" if "relevance" in names else names[0]
        st = sorts[names[0]]["stats"]
        live_meta["views"][vname] = {"sorts": names, "product_count": len(ids),
                                     "price_buckets": [{"range": b, "value": f"{b[0]}-{b[1]}"} for b in price_buckets(st.get("min", 0), st.get("max", 0))]}
        for n in names:
            view_names[n] = vname
    products = OrderedDict()
    for s in SORTS:
        live_meta["sorts"][s]["view"] = view_names[s]
        live_meta["sorts"][s]["facetable_attributes"] = sorts[s]["facetable"]
        for i, h in enumerate(sorts[s]["hits"], 1):
            p = products.setdefault(h["objectID"], {"algolia_record": h, "views": [], "sort_positions": {},
                                                    "filters": {a: [_norm(v) for v in (h.get(a) if isinstance(h.get(a), list) else ([] if h.get(a) in (None, "") else [h.get(a)]))] for a in SNAP_ATTRS}})
            if view_names[s] not in p["views"]:
                p["views"].append(view_names[s])
            p["sort_positions"][s] = i
    return Catalog(meta=live_meta, products=list(products.values()))


def freshness(dataset, live):
    out = {"views": {}, "changed_products": []}
    for v in live.meta["views"]:
        d = {p["algolia_record"]["objectID"] for p in dataset.products if v in p["views"]}
        l = {p["algolia_record"]["objectID"] for p in live.products if v in p["views"]}
        out["views"][v] = {"dataset": len(d), "live": len(l), "added_live": sorted(l - d), "removed_live": sorted(d - l)}
    dmap = {p["algolia_record"]["objectID"]: p for p in dataset.products}
    for p in live.products:
        o = p["algolia_record"]["objectID"]
        if o not in dmap:
            continue
        diffs = {}
        if (dmap[o]["algolia_record"].get("price") or 0) != (p["algolia_record"].get("price") or 0):
            diffs["price"] = [dmap[o]["algolia_record"].get("price"), p["algolia_record"].get("price")]
        for a in SNAP_ATTRS:
            if a not in dmap[o]["filters"]:
                continue  # attribute is not facetable on any index, so it is not part of the filter map
            if sorted(dmap[o]["filters"].get(a) or []) != sorted(p["filters"].get(a) or []):
                if a in ("collections",):
                    added = sorted(set(p["filters"][a]) - set(dmap[o]["filters"][a]))
                    removed = sorted(set(dmap[o]["filters"][a]) - set(p["filters"][a]))
                    diffs[a] = {"added": added, "removed": removed}
                else:
                    diffs[a] = [dmap[o]["filters"].get(a), p["filters"].get(a)]
        if diffs:
            out["changed_products"].append({"objectID": o, "handle": p["algolia_record"].get("handle"), "changes": diffs})
    return out


def algolia_query(meta, selected, sort):
    ff = [[meta["collection_filter"]]]
    price = ""
    for a, vals in selected.items():
        if a == "price":
            price = " OR ".join(f"price:{v.split('-')[0]} TO {v.split('-')[1]}" for v in vals)
        else:
            ff.append([f"{a}:{v}" for v in vals])
    body = {**SITE_BASE_PARAMS, "facets": SITE_FACETS, "facetFilters": ff, "hitsPerPage": 1000,
            "attributesToRetrieve": ["objectID"], "filters": price, "maxValuesPerFacet": 1000}
    return algolia(body, index=meta["sorts"][sort]["index"])


def site_query(meta, selected, sort, tries=5):
    params = {a: ",".join(v) for a, v in selected.items()}
    if sort != "relevance":
        params["sortBy"] = SORTS[sort][0]
    r = None
    for i in range(tries):
        r = requests.get(meta["source_collection_url"], params=params,
                         headers={"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9"}, timeout=45)
        try:
            return r.url, next_data(r.text)["props"]["pageProps"]["ssrQuery"]
        except ValueError:
            time.sleep(5 * (i + 1))
    raise RuntimeError(f"no __NEXT_DATA__ after {tries} tries (HTTP {r.status_code if r else '?'})")


def random_selection(cat, rng, sort):
    counts = cat.facet_counts({}, facets=PANEL_FACETS + ["garmentRise"], sort="relevance")
    pt = [x["handle"] for x in cat.meta["product_type_filters"]]
    usable = [f for f in PANEL_FACETS if f != "price" and counts.get(f)] + ["price"]
    attrs = rng.sample(usable, min(rng.choice([1, 1, 2, 2, 3, 4]), len(usable)))
    sel = {}
    for a in attrs:
        if a == "price":
            buckets = [b["value"] for b in cat.meta["views"][cat.view_of(sort)]["price_buckets"]]
            sel[a] = rng.sample(buckets, min(len(buckets), rng.choice([1, 1, 2])))
        elif a == "collections":
            pool = [h for h in pt if h in counts["collections"]]
            sel[a] = rng.sample(pool, min(len(pool), rng.choice([1, 1, 2])))
        else:
            vals = list(counts[a].keys())
            sel[a] = rng.sample(vals, min(len(vals), rng.choice([1, 1, 2, 3])))
    return {k: v for k, v in sel.items() if v}


def compare(cat, meta, sel, sort):
    local = [p["algolia_record"]["objectID"] for p in cat.search(sel, sort)]
    live = algolia_query(meta, sel, sort)
    live_ids = [h["objectID"] for h in live.get("hits", [])]
    detail = {}
    if any(k != "price" for k in sel):
        local_fc = cat.facet_counts(sel, sort=sort)
        live_fc = dict(live.get("facets", {}))
        for facet in [x for x in sel if x != "price"]:  # disjunctive counts, exactly as the site requests them
            others = {k: v for k, v in sel.items() if k != facet}
            live_fc[facet] = algolia_query(meta, others, sort).get("facets", {}).get(facet, {})
        for f in [x for x in PANEL_FACETS if x != "price" and x in SITE_FACETS]:
            l = cat.facet_counts(sel, facets=[f], sort=sort)[f] if f not in local_fc else local_fc[f]
            r = {str(k).lower(): v for k, v in (live_fc.get(f) or {}).items()}
            if l != r:
                detail[f] = {"local": l, "live": r}
    return {"sort": sort, "selection": sel, "local_count": len(local), "live_count": live.get("nbHits"),
            "same_set": set(local) == set(live_ids), "same_order": local == live_ids, "facet_counts_match": not detail,
            "facet_mismatch": detail, "pass": set(local) == set(live_ids) and local == live_ids and not detail}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--path", default="output/leggings_womens/products.json")
    ap.add_argument("--combos", type=int, default=500)
    ap.add_argument("--site-combos", type=int, default=50)
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    rng = random.Random(a.seed)
    dataset = Catalog(a.path)
    meta = dataset.meta
    cat = live_snapshot(meta)
    fresh = freshness(dataset, cat)
    print("freshness:", json.dumps({v: {k: (len(x) if isinstance(x, list) else x) for k, x in d.items()} for v, d in fresh["views"].items()}),
          "changed products:", len(fresh["changed_products"]), flush=True)
    report = {"freshness_vs_dataset": fresh, "logic_algolia": [], "logic_site": [], "dataset_vs_live_sample": [], "summary": {}}

    tests = [({}, s) for s in SORTS]
    for sort in SORTS:
        for f, vals in cat.facet_counts({}, facets=PANEL_FACETS + ["garmentRise"], sort="relevance").items():
            if f == "collections":
                vals = {x["handle"]: 1 for x in meta["product_type_filters"]}
            if sort not in ("relevance", "highest_discount") and rng.random() < 0.7:
                continue
            for v in vals:
                tests.append(({f: [v]}, sort))
        for b in cat.meta["views"][cat.view_of(sort)]["price_buckets"]:
            tests.append(({"price": [b["value"]]}, sort))
    weighted = ["relevance", "relevance", "price_low_to_high", "price_high_to_low", "newest", "highest_discount", "highest_discount"]
    while len(tests) < a.combos:
        sort = rng.choice(weighted)
        s = random_selection(cat, rng, sort)
        if s and (cat.search(s, sort) or rng.random() < 0.35):
            tests.append((s, sort))

    fails = 0
    for i, (sel, sort) in enumerate(tests):
        r = compare(cat, cat.meta, sel, sort)
        fails += not r["pass"]
        report["logic_algolia"].append(r)
        if (i + 1) % 100 == 0:
            print(f"logic parity vs Algolia {i + 1}/{len(tests)} fails={fails}", flush=True)

    pool = [t for t in tests if t[0] and all(k in SITE_FACETS or k == "garmentRise" for k in t[0])]
    rng.shuffle(pool)
    site_tests = [t for t in pool if len(t[0]) >= 2][: a.site_combos // 2] + [t for t in pool if len(t[0]) == 1][: a.site_combos - a.site_combos // 2]
    site_tests += [({}, s) for s in SORTS] + [({"garmentRise": ["high"]}, s) for s in SORTS]
    site_fails = 0
    for sel, sort in site_tests:
        time.sleep(1.2)
        try:
            url, q = site_query(cat.meta, sel, sort)
        except Exception as e:
            report["logic_site"].append({"sort": sort, "selection": sel, "error": repr(e), "pass": False})
            site_fails += 1
            continue
        local = [p["algolia_record"]["objectID"] for p in cat.search(sel, sort)]
        site_ids = [h["objectID"] for h in q.get("hits", [])]
        ok = q.get("nbHits") == len(local) and site_ids == local[: len(site_ids)]
        site_fails += not ok
        report["logic_site"].append({"sort": sort, "selection": sel, "url": url, "site_nbHits": q.get("nbHits"),
                                     "local_count": len(local), "first_page_order_matches": site_ids == local[: len(site_ids)], "pass": ok})

    # informational: how often the saved dataset still gives exactly the live answer
    same = 0
    for sel, sort in tests:
        d = [p["algolia_record"]["objectID"] for p in dataset.search(sel, sort)]
        l = [p["algolia_record"]["objectID"] for p in cat.search(sel, sort)]
        same += d == l
    ignored = {}
    for attr in ["garmentLength", "gender", "seamType"]:
        vals = list(cat.facet_counts({}, facets=[attr]).get(attr, {}).keys())
        if vals:
            url, q = site_query(cat.meta, {attr: [vals[-1]]}, "relevance")
            ignored[attr] = {"url": url, "site_nbHits": q.get("nbHits"),
                             "ignored_by_site": q.get("nbHits") == cat.meta["views"]["default"]["product_count"]}
    report["url_params_ignored_by_site"] = ignored
    report["summary"] = {"logic_algolia_checks": len(tests), "logic_algolia_fails": fails,
                         "logic_site_checks": len(site_tests), "logic_site_fails": site_fails,
                         "by_sort": {s: sum(1 for t in tests if t[1] == s) for s in SORTS},
                         "dataset_identical_to_live_for_tests": f"{same}/{len(tests)}",
                         "live_products_changed_since_scrape": len(fresh["changed_products"]),
                         "facetable_by_sort_live": {s: cat.meta["sorts"][s]["facetable_attributes"] for s in SORTS}}
    save_json(a.path.replace("products.json", "filter_parity_report.json"), report, indent=1)
    print(json.dumps({k: v for k, v in report["summary"].items() if k != "facetable_by_sort_live"}))
    print("ignored url params:", json.dumps({k: v["ignored_by_site"] for k, v in ignored.items()}))
    for r in report["logic_algolia"] + report["logic_site"]:
        if not r["pass"]:
            print("FAIL", json.dumps(r)[:700])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
