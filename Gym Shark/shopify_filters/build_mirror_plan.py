"""Gymshark-mirror profile for the Celeste demo: Gymshark's exact filter groups, order and value labels on Celeste products.

Run after build_filter_drafts.py:  python build_mirror_plan.py
Inputs : work/proposed_values_corrected.json, work/colour_families_corrected.json, work/gymshark_mirror_values_v1.json,
         work/mirror_corrections.json (optional), work/celeste_leggings_products.json, store_snapshot/*.json,
         ../output/leggings_womens/csv/filter_panel.csv (Gymshark's rendered panel)
Outputs: planned_changes_mirror.json (default plan for apply_filters.py) + mirror sheets added to Celeste_Leggings_Filters_DRAFT.xlsx
Nothing here talks to Shopify.
"""
import csv
import json
import os
import sys
from collections import Counter, OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
WORK = os.path.join(HERE, "work")
SNAP = os.path.join(HERE, "store_snapshot")
sys.path.insert(0, ROOT)
from scraper import price_buckets  # noqa: E402  (Gymshark's own USD bucket algorithm)

PRODUCT_TYPES = ["High-Waisted Leggings", "Flare Leggings", "Scrunch Butt Leggings", "Seamless Leggings", "Squat Proof Leggings",
                 "Leggings With Pockets", "Tall Leggings", "Short Leggings"]
FEATURES = ["seamless", "sweat wicking", "breathable", "lightweight", "Bum Scrunch", "pockets", "Reflective Branding", "Adjustable Waistbands"]
FITS = ["regular", "short", "tall"]
RISES = ["High", "Mid", "Mid-High"]
ACTIVITIES = ["lifting", "hybrid", "studio", "running"]
# Shopify colour family -> Gymshark Color label (Gymshark canonical colours: black blue brown green grey multi orange pink purple red white yellow teal cream)
COLOR_LABEL = {"Black": "Black", "Blue": "Blue", "Navy": "Blue", "Brown": "Brown", "Bronze": "Brown", "Green": "Green", "Gray": "Grey",
               "Silver": "Grey", "Multicolor": "Multi", "Orange": "Orange", "Pink": "Pink", "Rose gold": "Pink", "Purple": "Purple",
               "Red": "Red", "White": "White", "Clear": "White", "Yellow": "Yellow", "Gold": "Yellow", "Beige": "Cream"}
COLOR_BASE = {"Black": "Black", "Blue": "Blue", "Brown": "Brown", "Green": "Green", "Grey": "Gray", "Multi": "Multicolor", "Orange": "Orange",
              "Pink": "Pink", "Purple": "Purple", "Red": "Red", "White": "White", "Yellow": "Yellow", "Cream": "Beige"}
COLOR_HEX = {"Black": "#000000", "Blue": "#005BD3", "Brown": "#9A5630", "Green": "#05AA3D", "Grey": "#808080", "Multi": "#C8C8C8",
             "Orange": "#F57C00", "Pink": "#FFC0CB", "Purple": "#A54DCF", "Red": "#F61F1F", "White": "#FFFFFF", "Yellow": "#FBC02D", "Cream": "#F3E5C8"}
# group title (exactly as Gymshark renders it) -> (storage, key, type, allowed values)
MIRROR_GROUPS = OrderedDict([
    ("Sort By", ("theme", None, None, None)),
    ("Product Type", ("custom", "filter_product_type", "list.single_line_text_field", PRODUCT_TYPES)),
    ("Size", ("variant option", "Size", None, None)),
    ("Features", ("custom", "filter_features", "list.single_line_text_field", FEATURES)),
    ("Fit", ("custom", "filter_fit", "single_line_text_field", FITS)),
    ("Rise", ("custom", "filter_rise", "single_line_text_field", RISES)),
    ("Activity", ("custom", "filter_activity", "list.single_line_text_field", ACTIVITIES)),
    ("Collection", ("custom", "filter_collection", "single_line_text_field", None)),
    ("Color", ("shopify", "color-pattern", "list.metaobject_reference", list(COLOR_BASE))),
    ("Discount", ("custom", "filter_discount", "single_line_text_field", None)),
    ("Price", ("custom", "filter_price", "list.single_line_text_field", None)),
])
SORT_MIRROR = [("Price: Low to High", "sortLTH", "price-ascending", "Native Shopify sort"),
               ("Price: High to Low", "sortHTL", "price-descending", "Native Shopify sort"),
               ("Relevancy", "relevance", "manual (Featured)", "Set the collection to manual sort; order matches your merchandising"),
               ("Newest", "newest", "created-descending", "Native Shopify sort"),
               ("Discount: High to Low", "discountHTL", "not native",
                "No Shopify sort by discount. For the demo, the Discount_Sort_Order sheet lists products by discount %; use it as the manual order or add a sort app")]


def load(path, default=None):
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def split_values(v):
    if isinstance(v, list):
        return [str(x).strip() for x in v if str(x).strip()]
    return [x.strip() for x in str(v or "").split("|") if x.strip()]


def main():
    proposals = {p["handle"]: p for p in load(os.path.join(WORK, "proposed_values_corrected.json"))["products"]}
    colour_map = {c["colour_name"]: c for c in load(os.path.join(WORK, "colour_families_corrected.json"))}
    mirror = load(os.path.join(WORK, "gymshark_mirror_values_v1.json"))
    fixes = (load(os.path.join(WORK, "mirror_corrections.json"), {}) or {}).get("corrections", [])
    source = {p["handle"]: p for p in load(os.path.join(WORK, "celeste_leggings_products.json"))}
    snap = load(os.path.join(SNAP, "leggings_detail_raw.json"))
    snap = {e["node"]["handle"]: e["node"] for e in snap.get("data", snap)["products"]["edges"]}
    std_plan = load(os.path.join(HERE, "planned_changes_standard.json"))
    existing_mo = load(os.path.join(SNAP, "category_metaobjects.json"), {}) or {}
    tax = load(os.path.join(SNAP, "taxonomy_raw.json"))
    tax = tax.get("data", tax)
    cat = next(c for g in ("leggings", "activewear") for c in tax[g]["categories"]["nodes"] if c["id"] == std_plan["category_id"])
    value_ids = {a["name"]: {v["name"]: v["id"] for v in (a.get("values") or {}).get("nodes", [])} for a in cat["attributes"]["nodes"] if a.get("name")}

    mapped = OrderedDict((m["handle"], m) for m in mirror["products"])
    log = []
    for c in fixes:
        m = mapped.get(c["handle"])
        if not m or c["field"] not in m:
            log.append({**c, "applied": False})
            continue
        m[c["field"]] = split_values(c["corrected_value"]) if isinstance(m[c["field"]], list) else c["corrected_value"].strip()
        m.setdefault("needs_check", []).append(f"verifier changed {c['field']}: {c['reason'][:120]}")
        log.append({**c, "applied": True})

    included = [h for h, p in proposals.items() if p.get("include_in_leggings_filters")]
    missing = [h for h in included if h not in mapped]

    # ---- deterministic groups: Color labels, Discount %, Price buckets (Gymshark algorithm on Celeste prices)
    prices = {}
    for h in included:
        n = snap.get(h, {})
        price = float(n.get("priceRangeV2", {}).get("minVariantPrice", {}).get("amount") or 0)
        compare = float(((n.get("compareAtPriceRange") or {}).get("maxVariantCompareAtPrice") or {}).get("amount") or 0)
        prices[h] = (price, compare)
    lo, hi = min(p for p, _ in prices.values()), max(p for p, _ in prices.values())
    buckets = price_buckets(lo, hi)
    rows, plan_products, needed = [], [], OrderedDict()
    invalid = []
    for h in included:
        m = mapped.get(h, {})
        p = proposals[h]
        price, compare = prices[h]
        discount = round(100 * (compare - price) / compare) if compare > price > 0 else None
        bands = [f"${b[0]} - ${b[1]}" for b in buckets if b[0] <= price <= b[1]]
        fams = OrderedDict()
        for name in source.get(h, {}).get("colours", []):
            cm = colour_map.get(name)
            for fam in (cm or {}).get("color_family"), (cm or {}).get("secondary_family"):
                if fam in COLOR_LABEL:
                    fams[COLOR_LABEL[fam]] = True
        values = OrderedDict([
            ("Product Type", [v for v in m.get("product_type", []) if v in PRODUCT_TYPES]),
            ("Features", [v for v in m.get("features", []) if v in FEATURES]),
            ("Fit", m.get("fit") if m.get("fit") in FITS else "regular"),
            ("Rise", m.get("rise") if m.get("rise") in RISES else ""),
            ("Activity", [v for v in m.get("activity", []) if v in ACTIVITIES]),
            ("Collection", (m.get("collection") or p.get("custom_product_line") or "").strip().lower()),
            ("Color", list(fams)),
            ("Discount", f"{discount}%" if discount else ""),
            ("Price", bands),
        ])
        for g, vals in values.items():
            allowed = MIRROR_GROUPS[g][3]
            for v in (vals if isinstance(vals, list) else [vals]):
                if allowed and v and v not in allowed:
                    invalid.append((h, g, v))
        rows.append(OrderedDict([("Handle", h), ("Title", p["title"])] + [(g, v) for g, v in values.items()] +
                                [("Price (USD)", price), ("Compare-at (USD)", compare or None), ("Evidence", m.get("evidence")),
                                 ("Confidence", m.get("confidence")), ("Needs Check", m.get("needs_check", []))]))
        mf = []
        for g, (storage, key, typ, _allowed) in MIRROR_GROUPS.items():
            v = values.get(g)
            if storage == "custom" and v:
                mf.append({"namespace": "custom", "key": key, "type": typ, "value": v})
        if values["Color"]:
            for lab in values["Color"]:
                found = next((n for n in existing_mo.get("color-pattern", []) if n.get("displayName") == lab), None)
                needed[("color-pattern", lab)] = {"type": "shopify--color-pattern", "handle": lab.lower(), "label": lab, "color_hex": COLOR_HEX.get(lab),
                                                  "color_taxonomy_value_id": value_ids.get("Color", {}).get(COLOR_BASE[lab]),
                                                  "pattern_taxonomy_value_id": value_ids.get("Pattern", {}).get("Solid"),
                                                  "attribute": "Color", "existing_metaobject_id": found["id"] if found else None}
            mf.append({"namespace": "shopify", "key": "color-pattern", "type": "list.metaobject_reference", "labels": values["Color"]})
        plan_products.append({"id": source.get(h, {}).get("id"), "handle": h, "title": p["title"], "current_category": source.get(h, {}).get("category"),
                              "set_category": True, "metafields": mf, "confidence": m.get("confidence"), "needs_human_check": m.get("needs_check", [])})

    defs = [{"namespace": "custom", "key": key, "type": typ, "name": g, "ownerType": "PRODUCT"}
            for g, (storage, key, typ, _a) in MIRROR_GROUPS.items() if storage == "custom"]
    plan = {"profile": "gymshark-mirror", "store": std_plan["store"], "category_id": std_plan["category_id"], "category": std_plan["category"],
            "custom_definitions_to_create": defs, "metaobjects_needed": list(needed.values()), "products": plan_products,
            "color_label_map": COLOR_LABEL, "price_buckets": [f"${b[0]} - ${b[1]}" for b in buckets]}
    with open(os.path.join(HERE, "planned_changes_mirror.json"), "w", encoding="utf-8") as f:
        json.dump(plan, f, ensure_ascii=False, indent=1)

    # ---- panel sheet: Gymshark's rendered options vs Celeste counts
    gs_panel = list(csv.DictReader(open(os.path.join(ROOT, "output", "leggings_womens", "csv", "filter_panel.csv"), encoding="utf-8-sig")))
    counts = {g: Counter() for g in MIRROR_GROUPS}
    sizes = Counter()
    for r in rows:
        for g in MIRROR_GROUPS:
            v = r.get(g)
            for x in (v if isinstance(v, list) else ([v] if v else [])):
                counts[g][x] += 1
        for s in source.get(r["Handle"], {}).get("sizes", []):
            sizes[s] += 1
    counts["Size"] = sizes
    panel_rows = []
    for pos, (g, (storage, key, typ, allowed)) in enumerate(MIRROR_GROUPS.items(), 1):
        gs_opts = [x for x in gs_panel if x["group_title"] in (g, "Colour" if g == "Color" else g)]
        if g == "Sort By":
            for i, (label, gs_key, shop_sort, note) in enumerate(SORT_MIRROR, 1):
                panel_rows.append(OrderedDict([("Group Position", pos), ("Group (exact Gymshark label)", g), ("Option Position", i), ("Option Label", label),
                                               ("Celeste Products", None), ("Gymshark Products", None), ("Celeste Source", f"theme sort: {shop_sort}"), ("Note", note)]))
            continue
        labels = list(allowed) if allowed else [lab for lab, _ in counts[g].most_common()]
        if g in ("Features", "Activity", "Rise", "Fit", "Collection", "Color", "Discount"):
            labels = [lab for lab, _ in counts[g].most_common()] + [lab for lab in (allowed or []) if lab not in counts[g]]
        if g == "Price":
            labels = plan["price_buckets"]
        for i, lab in enumerate(labels, 1):
            gs = next((x for x in gs_opts if (x["option_label"] or "").lower() == lab.lower()), None)
            panel_rows.append(OrderedDict([("Group Position", pos), ("Group (exact Gymshark label)", g), ("Option Position", i), ("Option Label", lab),
                                           ("Celeste Products", counts[g].get(lab, 0)), ("Gymshark Products", int(gs["product_count_default_view"]) if gs and gs.get("product_count_default_view") else None),
                                           ("Celeste Source", f"{storage}.{key}" if storage in ("custom", "shopify") else f"{storage}: {key}"),
                                           ("Note", "shown only if at least 1 product has it" if counts[g].get(lab, 0) == 0 and g != "Size" else "")]))
    disc = sorted(rows, key=lambda r: (-(int(r["Discount"].rstrip("%")) if r["Discount"] else 0), r["Price (USD)"]))

    from openpyxl import load_workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    path = os.path.join(HERE, "Celeste_Leggings_Filters_DRAFT.xlsx")
    wb = load_workbook(path)
    for name in ("Gymshark_Mirror_Panel", "Mirror_Values", "Discount_Sort_Order", "Mirror_Corrections"):
        if name in wb.sheetnames:
            del wb[name]

    def add(name, data, widths=None, index=None):
        sh = wb.create_sheet(name, index)
        cols = list(OrderedDict.fromkeys(k for r in data for k in r)) if data else ["(empty)"]
        sh.append(cols)
        for c in sh[1]:
            c.font = Font(bold=True, color="FFFFFF")
            c.fill = PatternFill("solid", fgColor="111827")
            c.alignment = Alignment(wrap_text=True, vertical="top")
        for r in data:
            sh.append([" | ".join(map(str, r.get(c))) if isinstance(r.get(c), list) else r.get(c) for c in cols])
        for i, c in enumerate(cols, 1):
            sh.column_dimensions[get_column_letter(i)].width = (widths or {}).get(c, min(28, max(10, len(c) + 2)))
        sh.freeze_panes = "B2"
        if data:
            sh.auto_filter.ref = sh.dimensions
    add("Gymshark_Mirror_Panel", panel_rows, {"Note": 70, "Celeste Source": 36, "Group (exact Gymshark label)": 22}, index=1)
    add("Mirror_Values", rows, {"Title": 40, "Evidence": 70, "Needs Check": 60, "Product Type": 40, "Features": 40}, index=2)
    add("Discount_Sort_Order", [OrderedDict([("Manual Position", i), ("Handle", r["Handle"]), ("Title", r["Title"]), ("Discount", r["Discount"] or "0%"),
                                             ("Price (USD)", r["Price (USD)"])]) for i, r in enumerate(disc, 1)], {"Title": 40}, index=3)
    add("Mirror_Corrections", log or [OrderedDict([("note", "no verifier corrections")])], {"reason": 70})
    ws = wb["README"]
    ws.insert_rows(2, 4)
    ws["A2"], ws["B2"] = "DEMO PROFILE (default)", "Gymshark mirror: Gymshark's exact filter groups, order and labels on Celeste products. See Gymshark_Mirror_Panel + Mirror_Values. apply_filters.py uses planned_changes_mirror.json by default."
    ws["A3"], ws["B3"] = "Optional profile", "Shopify standard fields (Products sheet columns, planned_changes_standard.json): run apply_filters.py --plan planned_changes_standard.json."
    ws["A4"], ws["B4"] = "Approvals", "One Approve column (Products sheet) and Colour_Families approvals drive BOTH profiles. Compliance flags are intentionally not shown (demo)."
    ws["A5"], ws["B5"] = "Mirror counts", f"{len(rows)} products mapped; {sum(1 for x in log if x.get('applied'))} verifier corrections applied; price buckets {plan['price_buckets']}."
    wb.save(path)
    print(json.dumps({"mirror_products": len(rows), "missing_from_mapping": missing, "corrections_applied": sum(1 for x in log if x.get("applied")),
                      "corrections_not_applied": [x for x in log if not x.get("applied")], "invalid_labels": invalid,
                      "price_buckets": plan["price_buckets"], "color_labels": dict(counts["Color"]),
                      "product_type_counts": dict(counts["Product Type"]), "feature_counts": dict(counts["Features"]),
                      "activity_counts": dict(counts["Activity"]), "discount_counts": dict(counts["Discount"]),
                      "new_color_values": [m["label"] for m in plan["metaobjects_needed"] if not m["existing_metaobject_id"]]}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
