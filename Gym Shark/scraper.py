"""Gymshark collection scraper: products, filters, collections, sort views, PDP details, reviews, images.

Usage:  python scraper.py [--collection leggings] [--gender womens] [--refresh]
Raw responses are cached under raw/<collection>_<gender>/ so re-runs are cheap; --refresh refetches everything.
"""
import argparse
import json
import os
import random
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import requests
from bs4 import BeautifulSoup

from gsutil import lp

BASE = "https://www.gymshark.com"
ALGOLIA_APP = "2DEAES0CUO"
ALGOLIA_KEY = "932fd4562e8443c09e3d14fd4ab94295"  # public search-only key shipped in the site's JS
ALGOLIA_INDEX = "production_us_products_v2"
BV_URL = "https://reviews.api.gymshark.com/data/reviews.json"
BV_PASSKEY = "cadZPRrSaTS85OiC8aEtgjJaPxgY056aawytGksQcFrlI"  # public passkey shipped in the site's JS
BV_LOCALE = "en_US"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0 Safari/537.36"

# Mirrors the site bundle (chunk 2946 module 59994 / 20094 / 61169, _app module 83333)
SITE_FACETS = ["product-type", "sizeInStock", "canonicalColour", "discountPercentage", "patternType", "fit",
               "price", "collections", "features", "activities", "range", "garmentRise"]
PANEL_ORDER = ["gender", "size", "features", "fit", "garmentLength", "garmentRise", "activities", "range",
               "canonicalColour", "patternType", "discountPercentage", "price"]
HIDDEN_FROM_PANEL = ["collections", "product-type"]
MAX_VALUES_SHOWN = 16  # filter groups render values with index <= 15 only
FILTER_LABELS = {"gender": "Gender", "sizeInStock": "Size", "features": "Features", "fit": "Fit",
                 "garmentLength": "Length", "garmentRise": "Rise", "activities": "Activity", "range": "Collection",
                 "canonicalColour": "Color", "patternType": "Pattern", "discountPercentage": "Discount",
                 "price": "Price", "collections": "Product Type / Shopify collection", "product-type": "Product Type"}
SIZE_LABELS = {"xxs": "XXS", "xs": "XS", "s": "S", "m": "M", "l": "L", "xl": "XL", "xxl": "XXL", "3xl": "3XL",
               "extra extra extra extra large": "4XL", "one size": "1 size", "default title": "No size"}
SIZE_ORDER = ["xxs", "xs", "s", "m", "l", "xl", "xxl", "3xl", "4xl", "extra extra extra extra large", "5xl",
              "one size", "default title"]
# name -> (website ?sortBy= key, Algolia replica suffix)
SORTS = {"relevance": ("relevance", ""), "price_low_to_high": ("sortLTH", "_lowtohigh"),
         "price_high_to_low": ("sortHTL", "_hightolow"), "newest": ("newest", "_newest"),
         "highest_discount": ("discountHTL", "_highest_discount")}
SITE_BASE_PARAMS = {"query": "", "maxValuesPerFacet": 20, "hitsPerPage": 60, "sortFacetValuesBy": "count",
                    "attributesToSnippet": [], "attributesToHighlight": [], "ruleContexts": ["website", "website-plp"],
                    "analytics": False, "clickAnalytics": False, "distinct": False}
# Extra attributes exposed as filterable metafields even though the panel does not request them.
EXTRA_FILTER_ATTRS = ["garmentLength", "gender", "seamType", "season", "subcategory", "category", "division",
                      "segmentation", "sizeGuide", "tier", "labels", "braSupport", "legLengths", "isNewRelease",
                      "inStock", "willRestock", "colour"]
USD_PRICE_STEPS = [10, 10, 10, 20, 25]
TOGGLE_HINTS = ("filter", "plp", "material", "designed", "review", "sort", "pdp")

S = requests.Session()
S.headers.update({"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9"})


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def http(method, url, tries=6, **kw):
    last = None
    for i in range(tries):
        try:
            r = S.request(method, url, timeout=45, **kw)
            if r.status_code == 200:
                return r
            last = f"HTTP {r.status_code}: {r.text[:200]}"
            if r.status_code == 404:
                return r
        except requests.RequestException as e:
            last = repr(e)
        time.sleep(min(60, 2 ** i) + random.random())
    raise RuntimeError(f"{method} {url} failed: {last}")


def next_data(text):
    m = re.search(r'<script id="__NEXT_DATA__" type="application/json">(.*?)</script>', text, re.S)
    if not m:
        raise ValueError("__NEXT_DATA__ not found")
    return json.loads(m.group(1))


def get_next_page(url, params=None, tries=5):
    """GET a Next.js page and return (response, __NEXT_DATA__); retries when a challenge page comes back."""
    for i in range(tries):
        r = http("GET", url, params=params)
        if r.status_code != 200:
            return r, None
        try:
            return r, next_data(r.text)
        except ValueError:
            time.sleep(5 * (i + 1))
    raise RuntimeError(f"no __NEXT_DATA__ from {url} {params}")


def algolia(body, index=ALGOLIA_INDEX):
    r = http("POST", f"https://{ALGOLIA_APP}-dsn.algolia.net/1/indexes/{index}/query", json=body,
             headers={"X-Algolia-Application-Id": ALGOLIA_APP, "X-Algolia-API-Key": ALGOLIA_KEY,
                      "Referer": BASE + "/", "Origin": BASE})
    return r.json()


class Cache:
    def __init__(self, root, refresh):
        self.root, self.refresh = lp(root), refresh
        os.makedirs(self.root, exist_ok=True)

    def get(self, name, fn):
        path = os.path.join(self.root, *name.split("/"))
        if not self.refresh and os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                return json.load(f)
        data = fn()
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
        return data


def safe_name(s):
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", s)


def parse_filter_panel(html):
    """The desktop filter & sort panel is server-rendered; capture groups, order, option values and labels."""
    soup = BeautifulSoup(html, "html.parser")
    groups, seen = [], set()
    for g in soup.select('[data-testid^="filtersPanel-filterCategory-"]'):
        tid = g["data-testid"]
        if tid in seen:
            continue
        seen.add(tid)
        legend = g.find("legend")
        key = legend.get_text(strip=True) if legend else None
        options = []
        for inp in g.find_all("input"):
            oid = inp.get("id") or inp.get("name") or ""
            lab = g.find("label", attrs={"for": oid}) if inp.get("id") else inp.find_next("label")
            value = oid[len(key):].lstrip("-") if key and oid.startswith(key) else oid
            options.append({"input_id": oid, "value": value, "type": inp.get("type"),
                            "label": lab.get_text(" ", strip=True) if lab else None})
        h3 = g.find("h3")
        groups.append({"position": len(groups) + 1, "testid": tid, "title": h3.get_text(" ", strip=True) if h3 else None,
                       "attribute": key, "options": options})
    count = soup.find(string=re.compile(r"^\s*\d+\s+Products\s*$"))
    return {"groups": groups, "product_count_text": count.strip() if count else None}


# ---------------------------------------------------------------- Stage 1: website SSR ground truth (every sort)
def stage_site(ctx):
    views = {}
    for name, (key, _suffix) in SORTS.items():
        pages, page = [], 0
        while True:
            def fetch(page=page, key=key):
                params = {"page": page} if key == "relevance" else {"page": page, "sortBy": key}
                r, nd = get_next_page(f"{BASE}/collections/{ctx.collection}/{ctx.gender_slug}", params)
                pp = nd["props"]["pageProps"]
                toggles = [t for t in (pp.get("initialZustandState") or {}).get("toggles", [])
                           if any(h in t.get("name", "").lower() for h in TOGGLE_HINTS)]
                pp.pop("_nextI18Next", None)
                pp.pop("initialZustandState", None)
                out = {"url": r.url, "pageProps": pp, "toggles": toggles}
                if page == 0:
                    out["panel"] = parse_filter_panel(r.text)
                return out
            data = ctx.cache.get(f"site/{name}_page{page}.json", fetch)
            q = data["pageProps"]["ssrQuery"]
            pages.append(data)
            page += 1
            if page >= q["nbPages"]:
                break
            time.sleep(1)
        views[name] = pages
        log(f"SSR sort={name}: {sum(len(p['pageProps']['ssrQuery']['hits']) for p in pages)} hits over {len(pages)} page(s), nbHits={pages[0]['pageProps']['ssrQuery']['nbHits']}")
    return views


# ---------------------------------------------------------------- Stage 2: Algolia replication (full records, every sort)
def collection_filter(ctx, handle=None):
    return [[f"genderedCollections:{ctx.gender_code}_{handle or ctx.collection}"]]


def stage_algolia(ctx):
    def fetch():
        out = {}
        for name, (_key, suffix) in SORTS.items():
            res = algolia({**SITE_BASE_PARAMS, "hitsPerPage": 1000, "facets": SITE_FACETS,
                           "facetFilters": collection_filter(ctx), "attributesToRetrieve": ["*"]},
                          index=ALGOLIA_INDEX + suffix)
            probe = algolia({**SITE_BASE_PARAMS, "hitsPerPage": 0, "maxValuesPerFacet": 1000, "facetFilters": collection_filter(ctx),
                             "facets": [a for a in dict.fromkeys(SITE_FACETS + EXTRA_FILTER_ATTRS) if a != "product-type"]},
                            index=ALGOLIA_INDEX + suffix)
            out[name] = {"index": ALGOLIA_INDEX + suffix, "nbHits": res.get("nbHits"), "message": res.get("message"),
                         "facets": res.get("facets"), "facets_stats": res.get("facets_stats"), "hits": res.get("hits", []),
                         # attributes this replica can facet/filter on (a facetFilter on anything else returns 0 hits)
                         "facetable_attributes": sorted((probe.get("facets") or {}).keys())}
        return out
    sorts = ctx.cache.get("algolia/sort_views_full.json", fetch)
    records = {}
    for name, v in sorts.items():
        for h in v["hits"]:
            rec = records.setdefault(h["objectID"], {k: val for k, val in h.items() if k not in ("_highlightResult", "_rankingInfo")})
            rec.setdefault("_views", []).append(name)
        log(f"Algolia sort={name}: nbHits={v['nbHits']} {v.get('message') or ''}")
    log(f"Algolia: {len(records)} distinct product records across all sort views")
    return sorts, records


# ---------------------------------------------------------------- Stage 3: filters (facet values + membership, per view)
def price_buckets(min_price, max_price, steps=USD_PRICE_STEPS):
    """Port of the site's bucket builder (chunk 2946, module 84927) for USD."""
    if not max_price:
        return []
    o, s = 0, max_price
    for i, step in enumerate(steps):
        if s - step != 0:
            o += 1
            s -= step
        if i == len(steps) - 1 and s > 0:
            o += s / steps[-1]
    n = int(-(-o // 1))
    buckets = []
    for t in range(n):
        if t == 0:
            buckets.append([0, steps[0]])
        else:
            lo = buckets[t - 1][1]
            buckets.append([lo, lo + (steps[t] if t < len(steps) else steps[-1])])
    return [b for b in buckets if b[0] >= min_price - (b[1] - b[0])]


def view_groups(sorts):
    """Sort indices that return the same product set share one filter 'view'."""
    groups = {}
    for name, v in sorts.items():
        key = tuple(sorted(h["objectID"] for h in v["hits"]))
        groups.setdefault(key, []).append(name)
    return [{"name": names[0] if "relevance" not in names else "default", "sorts": names,
             "index": sorts[names[0]]["index"], "objectIDs": list(k)} for k, names in groups.items()]


def stage_filters(ctx, sorts):
    attrs = []
    for a in SITE_FACETS + EXTRA_FILTER_ATTRS:
        if a not in attrs and a != "price":
            attrs.append(a)
    out = {}
    for view in view_groups(sorts):
        idx = view["index"]

        def fetch_counts(idx=idx):
            res = algolia({**SITE_BASE_PARAMS, "hitsPerPage": 0, "maxValuesPerFacet": 1000, "facets": attrs + ["price"],
                           "facetFilters": collection_filter(ctx)}, index=idx)
            ui = algolia({**SITE_BASE_PARAMS, "hitsPerPage": 0, "facets": SITE_FACETS, "facetFilters": collection_filter(ctx)}, index=idx)
            return {"all": res.get("facets", {}), "ui_top20": ui.get("facets", {}), "facets_stats": res.get("facets_stats", {})}
        counts = ctx.cache.get(f"algolia/{view['name']}_facet_counts.json", fetch_counts)

        def fetch_members(idx=idx, counts=counts):
            members = {}
            jobs = [(a, v) for a in attrs for v in counts["all"].get(a, {})]

            def one(job):
                a, v = job
                res = algolia({**SITE_BASE_PARAMS, "hitsPerPage": 1000, "attributesToRetrieve": ["objectID"],
                               "facetFilters": collection_filter(ctx) + [[f"{a}:{v}"]]}, index=idx)
                return a, v, res.get("nbHits"), [h["objectID"] for h in res.get("hits", [])]
            with ThreadPoolExecutor(6) as ex:
                for a, v, nb, oids in ex.map(one, jobs):
                    members.setdefault(a, {})[v] = {"nbHits": nb, "objectIDs": oids}
            return members
        members = ctx.cache.get(f"algolia/{view['name']}_facet_members.json", fetch_members)

        stats = counts["facets_stats"].get("price", {})
        buckets = price_buckets(stats.get("min", 0), stats.get("max", 0))

        def fetch_price(idx=idx, buckets=buckets):
            res_all = []
            for lo, hi in buckets:
                res = algolia({**SITE_BASE_PARAMS, "hitsPerPage": 1000, "attributesToRetrieve": ["objectID"],
                               "facetFilters": collection_filter(ctx), "filters": f"price:{lo} TO {hi}"}, index=idx)
                res_all.append({"range": [lo, hi], "value": f"{lo}-{hi}", "nbHits": res["nbHits"],
                                "objectIDs": [h["objectID"] for h in res["hits"]]})
            return res_all
        price = ctx.cache.get(f"algolia/{view['name']}_price_buckets.json", fetch_price)
        out[view["name"]] = {**view, "facet_counts": counts, "facet_members": members, "price_buckets": price}
        log(f"Filters view={view['name']} ({len(view['objectIDs'])} products, sorts={view['sorts']}): "
            f"{sum(len(v) for v in members.values())} values, price buckets {buckets}")
    return out


# ---------------------------------------------------------------- Stage 4: standalone product-type collection pages
def stage_subcollections(ctx, site_views):
    pp = site_views["relevance"][0]["pageProps"]
    out = []
    for sub in pp.get("productTypeFilters") or []:
        handle = sub["handle"]

        def fetch(handle=handle):
            res = algolia({**SITE_BASE_PARAMS, "hitsPerPage": 1000, "attributesToRetrieve": ["objectID", "handle"],
                           "facetFilters": collection_filter(ctx, handle)})
            pages, page = [], 0
            while True:
                r, nd = get_next_page(f"{BASE}/collections/{handle}/{ctx.gender_slug}", {"page": page})
                if nd is None:
                    break
                spp = nd["props"]["pageProps"]
                q = spp.get("ssrQuery") or {}
                pages.append({"url": r.url, "title": spp.get("title"), "meta": spp.get("meta"), "nbHits": q.get("nbHits"),
                              "objectIDs": [h["objectID"] for h in q.get("hits", [])]})
                page += 1
                if page >= (q.get("nbPages") or 0):
                    break
                time.sleep(1)
            return {"name": sub["name"], "handle": handle, "algolia_nbHits": res.get("nbHits"),
                    "algolia_order": [h["objectID"] for h in res.get("hits", [])],
                    "site_nbHits": pages[0]["nbHits"] if pages else None,
                    "site_order": [o for p in pages for o in p["objectIDs"]], "site_pages": pages}
        data = ctx.cache.get(f"algolia/standalone_{safe_name(handle)}.json", fetch)
        out.append(data)
        log(f"standalone collection page {handle}: algolia={data['algolia_nbHits']} site={data['site_nbHits']}")
    return out


# ---------------------------------------------------------------- Stage 5: product detail pages
def stage_pdp(ctx, records):
    def fetch_one(handle):
        def fetch():
            time.sleep(0.3 + random.random() * 0.3)
            r, nd = get_next_page(f"{BASE}/products/{handle}")
            if nd is None:
                return {"error": f"HTTP {r.status_code}", "url": r.url}
            pp = nd["props"]["pageProps"]
            pp.pop("_nextI18Next", None)
            pp.pop("initialZustandState", None)
            pd = pp.get("productData") or {}
            pd.pop("recommendations", None)  # other products; very large
            scripts = re.findall(r'<script[^>]+src="(/_next/static/[^"]+\.js)"', r.text)
            return {"url": r.url, "productData": pd, "scripts": scripts}
        return handle, ctx.cache.get(f"pdp/{safe_name(handle)}.json", fetch)
    out = {}
    handles = [r["handle"] for r in records.values()]
    with ThreadPoolExecutor(4) as ex:
        for i, (handle, data) in enumerate(ex.map(fetch_one, handles), 1):
            out[handle] = data
            if i % 25 == 0 or i == len(handles):
                log(f"PDP {i}/{len(handles)}")
    errors = [h for h, d in out.items() if d.get("error")]
    if errors:
        log(f"PDP errors: {errors}")
    return out


# ---------------------------------------------------------------- Stage 5b: material attribute map embedded in site JS
def js_object_to_json(src):
    s = re.sub(r"([{,])\s*([A-Za-z_$][\w$]*)\s*:", r'\1"\2":', src)
    s = s.replace("!0", "true").replace("!1", "false")
    return json.loads(s)


def stage_material_attributes(ctx, pdp):
    def fetch():
        scripts = []
        for d in pdp.values():
            for s in d.get("scripts") or []:
                if s not in scripts:
                    scripts.append(s)
        for src in scripts:
            text = http("GET", BASE + src).text
            m = re.search(r"([A-Za-z_$][\w$]*)=\{([A-Z0-9]{5}):\{attributes:\{", text)
            if not m:
                continue
            start = m.start() + len(m.group(1)) + 1
            depth, i = 0, start
            while i < len(text):
                c = text[i]
                if c == "{":
                    depth += 1
                elif c == "}":
                    depth -= 1
                    if depth == 0:
                        break
                elif c == '"':
                    i = text.index('"', i + 1)
                i += 1
            obj = js_object_to_json(text[start:i + 1])
            shown = re.search(r'=\["coverage","compression"[^\]]*\]', text)
            return {"script": src, "styles": obj, "display_order": json.loads(shown.group(0)[1:]) if shown else None}
        return {"script": None, "styles": {}, "display_order": None}
    data = ctx.cache.get("site/material_attributes.json", fetch)
    log(f"material attribute map: {len(data['styles'])} styles from {data['script']}")
    return data


# ---------------------------------------------------------------- Stage 5c: size guides
SIZE_GUIDE_URL = BASE + "/api/contentful/get-contentful-data"
SIZE_GUIDE_QUERY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib", "sizeguide_query.graphql")


def size_guide_gender(genders):
    g = set(genders or [])
    return "Unisex" if {"f", "m"} <= g else ("Mens" if "m" in g else "Womens")


def stage_size_guides(ctx, pdp, records):
    with open(SIZE_GUIDE_QUERY_FILE, encoding="utf-8") as f:
        query = f.read()
    pairs = set()
    for rec in records.values():
        prod = ((pdp.get(rec["handle"]) or {}).get("productData") or {}).get("product") or {}
        guide = prod.get("sizeGuide") or rec.get("sizeGuide")
        if guide:
            pairs.add((size_guide_gender(prod.get("gender") or rec.get("gender")), guide))
    out = {}
    for gender, guide in sorted(pairs):
        def fetch(gender=gender, guide=guide):
            body = {"query": query, "variables": {"gender": gender, "type": guide, "locale": "en-US"}, "ttl": 300000}
            # the endpoint rejects Content-Type: application/json, so send the JSON as a plain body like the browser does
            r = http("POST", SIZE_GUIDE_URL, data=json.dumps(body), headers={"Referer": BASE + "/", "Origin": BASE})
            return r.json()
        data = ctx.cache.get(f"site/size_guides/{safe_name(gender)}_{safe_name(guide)}.json", fetch)
        items = (data.get("sizeGuideCollection") or {}).get("items") or []
        out[f"{gender}|{guide}"] = items[0] if items else None
        log(f"size guide {gender}/{guide}: {'found' if items else 'MISSING'}")
    return out


# ---------------------------------------------------------------- Stage 6: reviews (Bazaarvoice)
def bv_product_id(rec):
    sizes = rec.get("availableSizes") or []
    if sizes and sizes[0].get("sku") and "-" in sizes[0]["sku"]:
        sku = sizes[0]["sku"]
        return sku[: sku.rfind("-")]
    return rec.get("sku")


def bv_request(product_id, limit, offset):
    params = [("apiversion", "5.4"), ("passkey", BV_PASSKEY), ("Locale", BV_LOCALE), ("Include", "Products"),
              ("Stats", "Reviews"), ("Filter", f"ProductId:{product_id}"), ("Filter", "ContentLocale:en*"),
              ("Limit", limit), ("Offset", offset), ("Sort", "SubmissionTime:desc")]
    r = http("GET", BV_URL, params=params, headers={"Referer": BASE + "/", "Origin": BASE})
    d = r.json()
    if d.get("HasErrors"):
        raise RuntimeError(f"BV error for {product_id}: {d.get('Errors')}")
    return d


def bv_stats(product_id):
    """Stats-only request. The proxy drops FilteredReviewStatistics when Offset or Sort is sent, so neither is."""
    params = [("apiversion", "5.4"), ("passkey", BV_PASSKEY), ("Locale", BV_LOCALE), ("Include", "Products"),
              ("Stats", "Reviews"), ("FilteredStats", "Reviews"), ("Filter", f"ProductId:{product_id}"),
              ("Filter", "ContentLocale:en*"), ("Limit", 1)]
    d = http("GET", BV_URL, params=params, headers={"Referer": BASE + "/", "Origin": BASE}).json()
    if d.get("HasErrors"):
        raise RuntimeError(f"BV stats error for {product_id}: {d.get('Errors')}")
    return d.get("Includes", {}).get("Products", {})


def stage_reviews(ctx, records):
    pid_by_obj = {o: bv_product_id(r) for o, r in records.items()}
    style_by_pid = {bv_product_id(r): r.get("sku") for r in records.values()}

    def probe(pid):
        def fetch():
            d = bv_request(pid, 1, 0)
            return {"TotalResults": d.get("TotalResults"), "Products": d.get("Includes", {}).get("Products", {})}
        return pid, ctx.cache.get(f"reviews/probe_{safe_name(pid)}.json", fetch)
    probes = {}
    with ThreadPoolExecutor(6) as ex:
        for pid, d in ex.map(probe, sorted(set(pid_by_obj.values()))):
            probes[pid] = d

    def stats(pid):
        return pid, ctx.cache.get(f"reviews/stats_{safe_name(pid)}.json", lambda: bv_stats(pid))
    with ThreadPoolExecutor(6) as ex:
        for pid, prods in ex.map(stats, sorted(probes)):
            probes[pid]["StatsProducts"] = prods

    # family key = style sku (what BV_FE_FAMILY expands on); colours whose total differs get their own group
    family_mismatch = {}
    groups = {}
    for pid, d in probes.items():
        style = style_by_pid[pid]
        prod = next((p for k, p in d["Products"].items() if k.lower() == pid.lower()), {})
        bv_fams = prod.get("FamilyIds") or []
        if bv_fams and style not in bv_fams:
            family_mismatch[pid] = {"style": style, "bv_family_ids": bv_fams}
        groups.setdefault((style, d["TotalResults"]), []).append(pid)

    def fetch_all(item):
        (style, total), pids = item
        lead = sorted(pids)[0]

        def fetch():
            results, offset = [], 0
            while offset < (total or 0):
                batch = bv_request(lead, 100, offset).get("Results", [])
                if not batch:
                    break
                results.extend(batch)
                offset += len(batch)
            return {"family": style, "lead_product_id": lead, "product_ids": sorted(pids), "TotalResults": total,
                    "Results": results}
        return ctx.cache.get(f"reviews/family_{safe_name(style)}_{total}.json", fetch)
    families = []
    with ThreadPoolExecutor(3) as ex:
        for fam in ex.map(fetch_all, groups.items()):
            families.append(fam)
            log(f"reviews family {fam['family']}: {len(fam['Results'])}/{fam['TotalResults']} for {len(fam['product_ids'])} colour(s)")
    if family_mismatch:
        log(f"BV family differs from style sku for: {family_mismatch}")
    return {"product_id_by_objectID": pid_by_obj, "probes": probes, "families": families, "family_mismatch": family_mismatch}


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--collection", default="leggings")
    ap.add_argument("--gender", default="womens", choices=["womens", "mens"])
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()

    class Ctx:
        pass
    ctx = Ctx()
    ctx.collection, ctx.gender_slug = args.collection, args.gender
    ctx.gender_code = "m" if args.gender == "mens" else "f"
    ctx.cache = Cache(os.path.join("raw", f"{args.collection}_{args.gender}"), args.refresh)
    started = time.strftime("%Y-%m-%dT%H:%M:%S%z")

    site_views = stage_site(ctx)
    sorts, records = stage_algolia(ctx)
    filters = stage_filters(ctx, sorts)
    standalone = stage_subcollections(ctx, site_views)
    pdp = stage_pdp(ctx, records)
    materials = stage_material_attributes(ctx, pdp)
    size_guides = stage_size_guides(ctx, pdp, records)
    reviews = stage_reviews(ctx, records)

    bundle = {"collection": ctx.collection, "gender": ctx.gender_slug, "gender_code": ctx.gender_code,
              "scrape_started_at": started, "scraped_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
              "site_views": site_views, "algolia_sorts": sorts, "records": records, "filter_views": filters,
              "standalone_collections": standalone, "pdp": pdp, "material_attributes": materials, "size_guides": size_guides, "reviews": reviews}
    path = lp(os.path.join("raw", f"{args.collection}_{args.gender}", "bundle.json"))
    with open(path, "w", encoding="utf-8") as f:
        json.dump(bundle, f, ensure_ascii=False)
    log(f"bundle written ({len(records)} products)")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
