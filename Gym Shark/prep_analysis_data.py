"""Prepare analysis inputs: slim review table with product attributes, quantitative summaries, and Shopify work files.

Usage: python prep_analysis_data.py
"""
import csv
import json
import os
import re
import sys
from collections import Counter, OrderedDict, defaultdict
from statistics import mean

from gsutil import load_json, save_json

TAG = "leggings_womens"
BASE = "https://www.gymshark.com"


def band(price):
    for lo, hi in ((0, 30), (30, 40), (40, 50), (50, 60), (60, 70), (70, 1000)):
        if lo <= price < hi:
            return f"${lo}-{hi if hi < 1000 else '+'}"
    return None


def main():
    P = load_json(f"output/{TAG}/products.json")
    R = load_json(f"output/{TAG}/reviews.json")
    os.makedirs("review_insights/data", exist_ok=True)
    os.makedirs("shopify_filters/work", exist_ok=True)

    # ---- style-level attributes (one style = all colours of a product)
    styles = OrderedDict()
    for p in P["products"]:
        r = p["algolia_record"]
        s = styles.setdefault(r["sku"], {"style_sku": r["sku"], "style_name": r["title"], "range": r.get("range"), "colours_in_dataset": 0,
                                         "features": set(), "seam_type": r.get("seamType"), "rise": r.get("garmentRise"),
                                         "length": r.get("garmentLength"), "fit": r.get("fit"), "prices": [], "popularity": [],
                                         "pct_in_stock": [], "activities": set(), "fabric": None, "in_default_view": False,
                                         "canonical_colours": Counter()})
        s["colours_in_dataset"] += 1
        s["features"] |= {x.strip() for x in (r.get("features") or [])}
        s["activities"] |= {x.strip().lower() for x in (r.get("activities") or [])}
        s["prices"].append(r.get("price"))
        s["popularity"].append(r.get("popularity") or 0)
        s["pct_in_stock"].append(r.get("percentInStock") or 0)
        s["in_default_view"] |= bool(p.get("in_default_collection_view"))
        s["canonical_colours"][r.get("canonicalColour")] += 1
        comp = p["description_parsed"].get("material_composition") or []
        s["fabric"] = s["fabric"] or (comp[0] if comp else None)
    for s in styles.values():
        f = s["features"]
        s["segment"] = "scrunch" if "bum-scrunch" in f else ("seamless" if ("seamless" in f or s["seam_type"] == "seamless") else "cut-and-sew")

    # ---- slim reviews
    ctx_keys = {"Age": "age", "WhatIsYourHeight": "height", "UsualSize": "usual_size", "BodyType_1": "body_type",
                "Activity": "activity", "WorkoutFrequency": "workout_frequency"}
    sec_keys = {"Fit": "sizing_1tight_2tts_3loose", "Length": "length_1short_2spot_3long", "SquatProof": "squat_proof_1to5",
                "Comfort_1": "comfort_1to5", "GS_Value": "value_1to5", "Quality": "quality_1to5",
                "PsychologicalComfort": "confidence_1to5", "Gs_rangeOfMovement": "range_of_movement_1to5"}
    rows, seen = [], set()
    for fam in R["families"]:
        for r in fam["Results"]:
            if r["Id"] in seen:
                continue
            seen.add(r["Id"])
            s = styles.get(fam["family"], {})
            row = OrderedDict([("review_id", r["Id"]), ("style_sku", fam["family"]), ("style_name", s.get("style_name")),
                               ("segment", s.get("segment")), ("range", s.get("range")), ("reviewed_colour_sku", r.get("ProductId")),
                               ("reviewed_product_name", r.get("OriginalProductName")), ("stars", r.get("Rating")),
                               ("recommends", r.get("IsRecommended")), ("date", (r.get("SubmissionTime") or "")[:10]),
                               ("title", (r.get("Title") or "").strip()), ("text", re.sub(r"\s+", " ", r.get("ReviewText") or "").strip())])
            for k, col in ctx_keys.items():
                v = (r.get("ContextDataValues") or {}).get(k) or {}
                row[col] = v.get("ValueLabel") or v.get("Value")
            for k, col in sec_keys.items():
                row[col] = ((r.get("SecondaryRatings") or {}).get(k) or {}).get("Value")
            rows.append(row)
    with open("review_insights/data/reviews_all.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    for seg in ("scrunch", "seamless", "cut-and-sew"):
        for label, cond in (("positive_4_5", lambda x: (x["stars"] or 0) >= 4), ("negative_1_3", lambda x: (x["stars"] or 0) <= 3)):
            sub = [x for x in rows if x["segment"] == seg and cond(x)]
            with open(f"review_insights/data/{seg}_{label}.csv", "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
                w.writeheader()
                w.writerows(sub)

    # ---- quantitative summaries
    def agg(sub):
        n = len(sub)
        if not n:
            return {"n": 0}
        def avg(col):
            vals = [x[col] for x in sub if isinstance(x[col], (int, float))]
            return round(mean(vals), 3) if vals else None
        def dist(col):
            c = Counter(x[col] for x in sub if x[col] is not None)
            t = sum(c.values())
            return {str(k): round(100 * v / t, 1) for k, v in sorted(c.items())} if t else {}
        rec = [x["recommends"] for x in sub if x["recommends"] is not None]
        return {"n": n, "avg_stars": avg("stars"), "pct_4_5": round(100 * sum(1 for x in sub if x["stars"] >= 4) / n, 1),
                "pct_1_2": round(100 * sum(1 for x in sub if x["stars"] <= 2) / n, 1),
                "pct_recommend": round(100 * sum(rec) / len(rec), 1) if rec else None,
                "sizing_pct": dist("sizing_1tight_2tts_3loose"), "length_pct": dist("length_1short_2spot_3long"),
                "avg_squat_proof": avg("squat_proof_1to5"), "avg_comfort": avg("comfort_1to5"), "avg_value": avg("value_1to5"),
                "avg_quality": avg("quality_1to5"), "avg_confidence": avg("confidence_1to5")}
    quant = OrderedDict()
    quant["overall"] = agg(rows)
    quant["by_segment"] = {seg: agg([x for x in rows if x["segment"] == seg]) for seg in ("scrunch", "seamless", "cut-and-sew")}
    by_style = defaultdict(list)
    for x in rows:
        by_style[x["style_sku"]].append(x)
    style_table = []
    for sku, s in styles.items():
        a = agg(by_style.get(sku, []))
        style_table.append(OrderedDict([("style_sku", sku), ("style_name", s["style_name"]), ("segment", s["segment"]), ("range", s["range"]),
                                        ("colours_in_dataset", s["colours_in_dataset"]), ("price_min", min(s["prices"])), ("price_max", max(s["prices"])),
                                        ("price_band", band(min(s["prices"]))), ("avg_popularity", round(mean(s["popularity"]), 1)),
                                        ("avg_pct_in_stock", round(mean(s["pct_in_stock"]), 1)), ("rise", s["rise"]), ("length", s["length"]),
                                        ("fabric", s["fabric"]), ("features", sorted(s["features"])), ("in_default_view", s["in_default_view"]),
                                        ("canonical_colours", dict(s["canonical_colours"]))] + list(a.items())))
    quant["by_style"] = sorted(style_table, key=lambda x: -(x.get("n") or 0))
    quant["by_price_band"] = {}
    for b in sorted({x["price_band"] for x in style_table if x["price_band"]}):
        skus = {x["style_sku"] for x in style_table if x["price_band"] == b}
        quant["by_price_band"][b] = {"styles": len(skus), **agg([x for x in rows if x["style_sku"] in skus]),
                                     "avg_popularity": round(mean(x["avg_popularity"] for x in style_table if x["style_sku"] in skus), 1)}
    for dim in ("body_type", "height", "usual_size", "activity", "age", "workout_frequency"):
        groups = defaultdict(list)
        for x in rows:
            if x[dim]:
                groups[x[dim]].append(x)
        quant[f"by_{dim}"] = {k: agg(v) for k, v in sorted(groups.items(), key=lambda kv: -len(kv[1])) if len(v) >= 30}
    # colour families: dataset colours (canonical colour) -> reviews written for that exact colour
    colour_of = {}
    for p in P["products"]:
        r = p["algolia_record"]
        sz = r.get("availableSizes") or []
        sku = sz[0]["sku"] if sz else ""
        colour_of[sku[: sku.rfind("-")].lower()] = (r.get("canonicalColour"), r.get("colour"), r.get("popularity"))
    fam_groups = defaultdict(list)
    for x in rows:
        c = colour_of.get((x["reviewed_colour_sku"] or "").lower())
        if c:
            fam_groups[c[0]].append(x)
    quant["by_canonical_colour_reviewed"] = {k: agg(v) for k, v in sorted(fam_groups.items(), key=lambda kv: -len(kv[1]))}
    quant["dataset_colour_popularity"] = {}
    cc = defaultdict(list)
    for p in P["products"]:
        r = p["algolia_record"]
        cc[r.get("canonicalColour")].append((r.get("popularity") or 0, r.get("percentInStock") or 0))
    quant["dataset_colour_popularity"] = {k: {"products": len(v), "avg_popularity": round(mean(a for a, _ in v), 1),
                                              "avg_pct_in_stock": round(mean(b for _, b in v), 1)} for k, v in sorted(cc.items(), key=lambda kv: -len(kv[1]))}
    save_json("review_insights/data/quant_summary.json", quant, indent=1)

    # ---- Shopify work files
    snap = load_json("shopify_filters/store_snapshot/leggings_detail_raw.json")
    snap = snap.get("data", snap)
    tax = load_json("shopify_filters/store_snapshot/taxonomy_raw.json")
    tax = tax.get("data", tax)
    leggings_cat = next(c for g in ("leggings", "activewear") for c in tax[g]["categories"]["nodes"]
                        if c["fullName"].endswith("Activewear Pants > Leggings"))
    allowed = OrderedDict((a["name"], [v["name"] for v in (a.get("values") or {}).get("nodes", [])])
                          for a in leggings_cat["attributes"]["nodes"] if a.get("name"))
    save_json("shopify_filters/work/allowed_values_activewear_leggings.json",
              {"category_id": leggings_cat["id"], "category": leggings_cat["fullName"], "attributes": allowed}, indent=1)
    prods = []
    for e in snap["products"]["edges"]:
        n = e["node"]
        prods.append(OrderedDict([
            ("id", n["id"]), ("handle", n["handle"]), ("title", n["title"]), ("status", n["status"]), ("productType", n["productType"]),
            ("category", (n.get("category") or {}).get("fullName")), ("tags", n["tags"]),
            ("price_min", n["priceRangeV2"]["minVariantPrice"]["amount"]), ("price_max", n["priceRangeV2"]["maxVariantPrice"]["amount"]),
            ("colours", next((o["values"] for o in n["options"] if o["name"].lower() == "color"), [])),
            ("sizes", next((o["values"] for o in n["options"] if o["name"].lower() == "size"), [])),
            ("collections", [c["node"]["handle"] for c in n["collections"]["edges"]]),
            ("fit_features", (n.get("fitFeatures") or {}).get("value")), ("designed_for", (n.get("designedFor") or {}).get("value")),
            ("feature_tags", (n.get("featureTags") or {}).get("value")), ("materials", (n.get("materials") or {}).get("value")),
            ("fabric_title", (n.get("fabricTitle") or {}).get("value")), ("care", (n.get("care") or {}).get("value")),
            ("description_text", re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", n.get("descriptionHtml") or "")).strip()[:2500]),
        ]))
    save_json("shopify_filters/work/celeste_leggings_products.json", prods, indent=1)
    colours = Counter(c for p in prods for c in p["colours"])
    save_json("shopify_filters/work/celeste_colour_names.json", [{"colour_name": k, "products_using": v} for k, v in colours.most_common()], indent=1)
    print("reviews", len(rows), "| segments", Counter(x["segment"] for x in rows))
    print("styles", len(styles), Counter(s["segment"] for s in styles.values()))
    print("celeste products", len(prods), "| colour names", len(colours), "| allowed attrs", list(allowed.keys()))
    for seg in ("scrunch", "seamless", "cut-and-sew"):
        q = quant["by_segment"][seg]
        print(seg, {k: q[k] for k in ("n", "avg_stars", "pct_4_5", "pct_recommend", "avg_squat_proof")}, q["sizing_pct"])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
