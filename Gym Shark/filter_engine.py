"""Local replica of the Gymshark collection filter logic, run on output/<collection>_<gender>/products.json.

Semantics (mirrors the site's Algolia query):
  * values inside one filter are OR-ed, different filters are AND-ed
  * price uses inclusive ranges ("50-75" matches 50 <= price <= 75)
  * facet counts are disjunctive: a filter's own selection is ignored when counting its values
  * sort names: relevance, price_low_to_high, price_high_to_low, newest, highest_discount.
    The first four show the same product set; "highest_discount" shows extra clearance products (site behaviour).
  * some sort indices cannot filter on every attribute (e.g. Rise under price/newest sorts): selecting it returns 0
    products and its counts are empty, exactly like the live site
  * "collections" is the site's Product Type filter (e.g. {"collections": ["high-waisted-leggings"]})

Example:
    from filter_engine import Catalog
    cat = Catalog("output/leggings_womens/products.json")
    res = cat.search({"canonicalColour": ["black", "pink"], "sizeInStock": ["s"], "price": ["50-75"]})
    print(len(res), [p["algolia_record"]["handle"] for p in res[:5]])
    print(cat.facet_counts({"canonicalColour": ["black"]})["fit"])
"""
import json
from collections import defaultdict

from gsutil import load_json

PANEL_FACETS = ["collections", "sizeInStock", "features", "fit", "garmentRise", "activities", "range",
                "canonicalColour", "patternType", "discountPercentage", "price"]
EXTRA_FACETS = ["garmentLength", "seamType", "season", "subcategory", "division", "segmentation", "tier", "labels",
                "isNewRelease", "inStock", "colour", "gender"]


def _norm(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    return str(v).strip().lower()


class Catalog:
    def __init__(self, path=None, meta=None, products=None):
        if path:
            data = load_json(path)
            meta, products = data["meta"], data["products"]
        self.meta = meta
        self.products = products

    def facetable(self, sort, attr):
        if attr == "price":
            return True
        allowed = self.meta["sorts"][sort].get("facetable_attributes")
        return allowed is None or attr in allowed

    def _matches(self, product, attr, values):
        if attr == "price":
            price = product["algolia_record"].get("price") or 0
            for v in values:
                lo, hi = (float(x) for x in str(v).split("-"))
                if lo <= price <= hi:
                    return True
            return False
        have = set(product["filters"].get(attr) or [])
        return any(_norm(v) in have for v in values)

    def view_of(self, sort):
        return self.meta["sorts"][sort]["view"]

    def search(self, selected, sort="relevance"):
        selected = {a: v for a, v in (selected or {}).items() if v}
        view = self.view_of(sort)
        if any(not self.facetable(sort, a) for a in selected):
            return []  # the site's replica index cannot filter on this attribute -> 0 results (live behaviour)
        res = [p for p in self.products if view in p["views"] and all(self._matches(p, a, v) for a, v in selected.items())]
        return sorted(res, key=lambda p: p["sort_positions"].get(sort) or 10 ** 9)

    def facet_counts(self, selected, facets=PANEL_FACETS, sort="relevance"):
        selected = {a: v for a, v in (selected or {}).items() if v}
        out = {}
        for facet in facets:
            if not self.facetable(sort, facet):
                out[facet] = {}
                continue
            others = {a: v for a, v in selected.items() if a != facet}
            pool = self.search(others, sort)
            counts = defaultdict(int)
            for p in pool:
                for v in p["filters"].get(facet) or []:
                    counts[v] += 1
            out[facet] = dict(sorted(counts.items(), key=lambda kv: (-kv[1], kv[0])))
        return out


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    cat = Catalog(sys.argv[1] if len(sys.argv) > 1 else "output/leggings_womens/products.json")
    sel = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
    sort = sys.argv[3] if len(sys.argv) > 3 else "relevance"
    res = cat.search(sel, sort)
    print(f"{len(res)} products")
    for p in res:
        r = p["algolia_record"]
        print(f"  {r['title']} - {r['colour']}  ${r['price']}  {r['handle']}")
