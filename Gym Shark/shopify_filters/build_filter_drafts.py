"""Turn the verified agent proposals into the Celeste filter DRAFT workbook + a machine-readable change plan.

Inputs  (shopify_filters/work/): proposed_values_v1.json, colour_families_v1.json, attr_corrections.json, colour_corrections.json,
        celeste_leggings_products.json, allowed_values_activewear_leggings.json; store_snapshot/*.json
Outputs (shopify_filters/): Celeste_Leggings_Filters_DRAFT.xlsx, planned_changes_standard.json, corrections_log.json
(then run build_mirror_plan.py for the Gymshark-mirror profile)
Nothing here talks to Shopify.
"""
import json
import os
import re
import sys
from collections import Counter, OrderedDict, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, "work")
SNAP = os.path.join(HERE, "store_snapshot")
LEGGINGS_CATEGORY = "gid://shopify/TaxonomyCategory/aa-1-1-1-2"
FAMILIES = ["Beige", "Black", "Blue", "Bronze", "Brown", "Clear", "Gold", "Gray", "Green", "Multicolor", "Navy", "Orange",
            "Pink", "Purple", "Red", "Rose gold", "Silver", "White", "Yellow"]

# proposal field -> (taxonomy attribute name, shopify metafield key)
STANDARD_FIELDS = OrderedDict([
    ("waist_rise", ("Waist rise", "waist-rise")), ("pants_length_type", ("Pants length type", "pants-length-type")),
    ("fit", ("Fit", "fit")), ("activity", ("Activity", "activity")),
    ("activewear_clothing_features", ("Activewear clothing features", "activewear-clothing-features")),
    ("leggings_waistband_style", ("Leggings waistband style", "leggings-waistband-style")),
    ("pocket_type", ("Pocket type", "pocket-type")), ("size_type", ("Size type", "size-type")),
    ("fabric", ("Fabric", "fabric")), ("target_gender", ("Target gender", "target-gender")), ("age_group", ("Age group", "age-group")),
])
CUSTOM_FIELDS = OrderedDict([
    ("custom_product_line", ("custom", "product_line", "single_line_text_field", "Product line", True)),
    ("custom_legging_style", ("custom", "legging_style", "list.single_line_text_field", "Legging style", False)),
    ("custom_legging_benefits", ("custom", "legging_benefits", "list.single_line_text_field", "Legging benefits", False)),
])

# Gymshark filter panel -> Celeste implementation (Search & Discovery filter source)
FILTER_MAPPING = [
    ("Sort By", "sortBy", "Theme collection sort (Best selling, Price low-high/high-low, Newest). No native 'Discount' sort.", "built-in"),
    ("Product Type", "collections", "custom.legging_style (Scrunch Butt, Flare, Bootcut, Capri, 7/8, Crossover Waist, Pocket, Seamless...)", "new custom metafield"),
    ("Size", "sizeInStock", "Variant option 'Size' (hide unavailable values in Search & Discovery settings)", "built-in"),
    ("Features", "features", "shopify.activewear-clothing-features + custom.legging_benefits (Tummy Control, Butt Lifting...)", "standard + new custom"),
    ("Fit (regular/short/tall)", "fit", "shopify.size-type (Regular / Petite / Tall) and shopify.pants-length-type (Long / Cropped / Capri)", "standard"),
    ("Rise", "garmentRise", "shopify.waist-rise (High / Mid / Low)", "standard"),
    ("Activity", "activities", "shopify.activity", "standard"),
    ("Collection (range)", "range", "custom.product_line (UltraSculpt, Breeze, Motion, Seamless, Cloud...) - definition already exists", "existing custom"),
    ("Color", "canonicalColour", "shopify.color-pattern with colour-FAMILY entries (Black, Pink, Blue...) mapped from each product's colour names", "standard"),
    ("Discount", "discountPercentage", "Not native. Use an 'Offers' tag filter from existing promo tags (e.g. 'promo: Buy 2 Get 1 Free')", "tags"),
    ("Price", "price", "Search & Discovery price range filter", "built-in"),
]


def load(path, default=None):
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def split_values(v):
    if isinstance(v, list):
        return [str(x).strip() for x in v if str(x).strip()]
    s = str(v or "").strip()
    if not s or s.lower() in ("none", "[]", "(empty)", "empty", "n/a", "''", '""'):
        return []
    if s.startswith("["):
        try:
            return [str(x).strip() for x in json.loads(s) if str(x).strip()]
        except ValueError:
            pass
    return [x.strip().strip("'\"") for x in re.split(r"[|,;]", s) if x.strip().strip("'\"")]


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def main():
    proposals = load(os.path.join(WORK, "proposed_values_v1.json"))
    colours = load(os.path.join(WORK, "colour_families_v1.json"))
    attr_fix = (load(os.path.join(WORK, "attr_corrections.json"), {}) or {}).get("corrections", [])
    colour_fix = (load(os.path.join(WORK, "colour_corrections.json"), {}) or {}).get("corrections", [])
    source = {p["handle"]: p for p in load(os.path.join(WORK, "celeste_leggings_products.json"))}
    allowed = load(os.path.join(WORK, "allowed_values_activewear_leggings.json"))["attributes"]
    tax = load(os.path.join(SNAP, "taxonomy_raw.json"))
    tax = tax.get("data", tax)
    cat = next(c for g in ("leggings", "activewear") for c in tax[g]["categories"]["nodes"] if c["id"] == LEGGINGS_CATEGORY)
    value_ids = {a["name"]: {v["name"]: v["id"] for v in (a.get("values") or {}).get("nodes", [])} for a in cat["attributes"]["nodes"] if a.get("name")}
    existing_mo = load(os.path.join(SNAP, "category_metaobjects.json"), {}) or {}

    products = proposals["products"] if isinstance(proposals, dict) else proposals
    by_handle = OrderedDict((p["handle"], p) for p in products)
    colour_map = OrderedDict((c["colour_name"], c) for c in (colours["colours"] if isinstance(colours, dict) else colours))

    # ---- apply verifier corrections
    log = []
    for c in attr_fix:
        p = by_handle.get(c["target"])
        field = c["field"].strip()
        field = {"include": "include_in_leggings_filters", "category": "proposed_category"}.get(field, field)
        if not p or field not in p:
            log.append({**c, "applied": False, "why": "unknown product or field - review manually"})
            continue
        if isinstance(p[field], list):
            p[field] = split_values(c["corrected_value"])
        elif isinstance(p[field], bool):
            p[field] = str(c["corrected_value"]).strip().lower() in ("true", "yes", "1", "include")
        else:
            p[field] = c["corrected_value"]
        p.setdefault("needs_human_check", []).append(f"verifier changed {field}: {c['reason'][:120]}")
        log.append({**c, "applied": True})
    for c in colour_fix:
        m = colour_map.get(c["target"])
        field = {"family": "color_family", "colour_family": "color_family", "color": "color_family"}.get(c["field"], c["field"])
        if not m or field not in m:
            log.append({**c, "applied": False, "why": "unknown colour or field - review manually"})
            continue
        m[field] = c["corrected_value"]
        m["reasoning"] = f"{m.get('reasoning', '')} | verifier: {c['reason']}"
        log.append({**c, "applied": True})

    # ---- demo mode (user request 2026-09-14): keep testimonials, stats, compare-at prices and claims as-is; no compliance flags
    ignore = re.compile(r"FTC|substantiat|testimonial|verified customer|genuine former price|compare-at|only if celeste has tested|claim", re.I)
    suppressed = 0
    for p in products:
        for key in ("cleanup_flags", "needs_human_check"):
            before = p.get(key) or []
            p[key] = [x for x in before if not ignore.search(str(x))]
            suppressed += len(before) - len(p[key])
    with open(os.path.join(WORK, "proposed_values_corrected.json"), "w", encoding="utf-8") as f:
        json.dump({"products": products, "vocabulary": proposals.get("vocabulary", {}) if isinstance(proposals, dict) else {}}, f, ensure_ascii=False, indent=1)

    # ---- validate values against the taxonomy
    invalid = []
    for p in products:
        for f, (attr, _key) in STANDARD_FIELDS.items():
            good = []
            for v in p.get(f) or []:
                if v in allowed.get(attr, []):
                    good.append(v)
                else:
                    invalid.append({"handle": p["handle"], "field": f, "value": v})
            p[f] = good
    for m in colour_map.values():
        if m["color_family"] not in FAMILIES:
            invalid.append({"colour": m["colour_name"], "field": "color_family", "value": m["color_family"]})
    # product colour families from its colour option values
    missing_colours = set()
    for p in products:
        fams = OrderedDict()
        for name in source.get(p["handle"], {}).get("colours", []):
            m = colour_map.get(name)
            if not m:
                missing_colours.add(name)
                continue
            if m["color_family"] in FAMILIES:
                fams[m["color_family"]] = True
            if m.get("secondary_family") in FAMILIES:
                fams[m["secondary_family"]] = True
        p["color_families"] = list(fams)

    # ---- change plan (only for included products)
    plan = {"store": "celestelamour.com", "category_id": LEGGINGS_CATEGORY, "category": cat["fullName"],
            "custom_definitions_to_create": [], "metaobjects_needed": [], "products": []}
    for f, (ns, key, typ, name, exists) in CUSTOM_FIELDS.items():
        if not exists:
            plan["custom_definitions_to_create"].append({"namespace": ns, "key": key, "type": typ, "name": name, "ownerType": "PRODUCT"})
    needed = OrderedDict()
    for p in products:
        if not p.get("include_in_leggings_filters"):
            continue
        mf = []
        for f, (attr, key) in STANDARD_FIELDS.items():
            vals = p.get(f) or []
            if vals:
                for v in vals:
                    needed[(key, v)] = {"type": f"shopify--{key}", "handle": slug(v), "label": v,
                                        "taxonomy_value_id": value_ids.get(attr, {}).get(v), "attribute": attr}
                mf.append({"namespace": "shopify", "key": key, "type": "list.metaobject_reference", "labels": vals})
        if p["color_families"]:
            for fam in p["color_families"]:
                needed[("color-pattern", fam)] = {"type": "shopify--color-pattern", "handle": slug(fam), "label": fam,
                                                  "color_taxonomy_value_id": value_ids.get("Color", {}).get(fam),
                                                  "pattern_taxonomy_value_id": value_ids.get("Pattern", {}).get("Solid"), "attribute": "Color"}
            mf.append({"namespace": "shopify", "key": "color-pattern", "type": "list.metaobject_reference", "labels": p["color_families"]})
        for f, (ns, key, typ, name, exists) in CUSTOM_FIELDS.items():
            v = p.get(f)
            if v:
                mf.append({"namespace": ns, "key": key, "type": typ, "value": v if typ.startswith("list.") else str(v)})
        plan["products"].append({"id": source.get(p["handle"], {}).get("id"), "handle": p["handle"], "title": p["title"],
                                 "current_category": source.get(p["handle"], {}).get("category"),
                                 "set_category": p.get("proposed_category", "").endswith("Activewear Pants > Leggings"),
                                 "metafields": mf, "confidence": p.get("confidence"), "needs_human_check": p.get("needs_human_check", [])})
    for (key, label), mo in needed.items():
        found = next((n for n in (existing_mo.get(key) or []) if n.get("displayName") == label), None)
        mo["existing_metaobject_id"] = found["id"] if found else None
        plan["metaobjects_needed"].append(mo)

    plan["profile"] = "standard"
    with open(os.path.join(HERE, "planned_changes_standard.json"), "w", encoding="utf-8") as f:
        json.dump(plan, f, ensure_ascii=False, indent=1)
    with open(os.path.join(WORK, "colour_families_corrected.json"), "w", encoding="utf-8") as f:
        json.dump(list(colour_map.values()), f, ensure_ascii=False, indent=1)
    with open(os.path.join(HERE, "corrections_log.json"), "w", encoding="utf-8") as f:
        json.dump({"applied_or_not": log, "invalid_values_removed": invalid, "colour_names_without_mapping": sorted(missing_colours)}, f, ensure_ascii=False, indent=1)

    # ---- workbook
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.datavalidation import DataValidation
    wb = Workbook()
    ws = wb.active
    ws.title = "README"
    included = [p for p in products if p.get("include_in_leggings_filters")]
    lines = [
        ("Celeste L'Amour - leggings filter setup (DRAFT, nothing applied)", ""),
        ("Goal", "Let shoppers filter Celeste leggings the way Gymshark's women's leggings page filters (Product Type, Size, Features, Fit, Rise, Activity, Collection, Color, Discount, Price)."),
        ("Status", "DRAFT. Review the Products and Colour_Families sheets, set Approve = Yes/No, then run apply_filters.py (dry-run by default)."),
        ("Products reviewed", f"{len(products)} leggings-type products; {len(included)} proposed for filters; {len(products) - len(included)} excluded (packs/duplicates/non-leggings)."),
        ("Colour names mapped", f"{len(colour_map)} colour names -> {len(FAMILIES)} Shopify colour families."),
        ("Verifier corrections", f"{sum(1 for x in log if x.get('applied'))} applied automatically, {sum(1 for x in log if not x.get('applied'))} need manual review (see Corrections sheet)."),
        ("Category", f"All athletic leggings -> {cat['fullName']} (unlocks the standard filter fields below)."),
        ("Rollback", "apply_filters.py saves every product's previous category + filter metafields to a timestamped backup before writing."),
    ]
    for k, v in lines:
        ws.append([k, v])
    ws["A1"].font = Font(bold=True, size=14)
    ws.column_dimensions["A"].width = 26
    ws.column_dimensions["B"].width = 140

    def sheet(name, rows, widths=None, approve=False):
        sh = wb.create_sheet(name)
        cols = list(OrderedDict.fromkeys(k for r in rows for k in r)) if rows else ["(empty)"]
        if approve:
            cols = ["Approve (Yes/No)"] + cols
        sh.append(cols)
        for c in sh[1]:
            c.font = Font(bold=True, color="FFFFFF")
            c.fill = PatternFill("solid", fgColor="1F2937")
            c.alignment = Alignment(wrap_text=True, vertical="top")
        for r in rows:
            sh.append([("" if approve and c == "Approve (Yes/No)" else (" | ".join(map(str, r.get(c))) if isinstance(r.get(c), list) else r.get(c))) for c in cols])
        if approve and rows:
            dv = DataValidation(type="list", formula1='"Yes,No"', allow_blank=True)
            sh.add_data_validation(dv)
            dv.add(f"A2:A{len(rows) + 1}")
            for i in range(2, len(rows) + 2):
                sh.cell(row=i, column=1).fill = PatternFill("solid", fgColor="FEF3C7")
        for i, c in enumerate(cols, 1):
            sh.column_dimensions[get_column_letter(i)].width = (widths or {}).get(c, min(30, max(12, len(c) + 2)))
        sh.freeze_panes = "C2" if approve else "B2"
        if rows:
            sh.auto_filter.ref = sh.dimensions
        return sh

    sheet("Filter_Mapping", [OrderedDict([("Gymshark filter", g), ("Gymshark URL param", u), ("Celeste implementation", c), ("Source type", t)])
                             for g, u, c, t in FILTER_MAPPING], {"Celeste implementation": 100})
    prod_rows = []
    for p in products:
        s = source.get(p["handle"], {})
        prod_rows.append(OrderedDict([
            ("Handle", p["handle"]), ("Title", p["title"]), ("Status", p.get("status")), ("Include In Filters", "Yes" if p.get("include_in_leggings_filters") else "No"),
            ("Exclude Reason", p.get("exclude_reason")), ("Cleanup Flags", p.get("cleanup_flags")), ("Current Category", s.get("category")),
            ("Proposed Category", p.get("proposed_category")),
            ("Product Type (custom.legging_style)", p.get("custom_legging_style")), ("Collection (custom.product_line)", p.get("custom_product_line")),
            ("Color Families (shopify.color-pattern)", p.get("color_families")), ("Rise", p.get("waist_rise")), ("Length", p.get("pants_length_type")),
            ("Size Type (Regular/Petite/Tall)", p.get("size_type")), ("Fit", p.get("fit")), ("Activity", p.get("activity")),
            ("Activewear Features", p.get("activewear_clothing_features")), ("Benefits (custom.legging_benefits)", p.get("custom_legging_benefits")),
            ("Waistband Style", p.get("leggings_waistband_style")), ("Pocket Type", p.get("pocket_type")), ("Fabric", p.get("fabric")),
            ("Pattern", p.get("pattern")), ("Target Gender", p.get("target_gender")), ("Age Group", p.get("age_group")),
            ("Inseam", p.get("custom_inseam_length")), ("Colour Names On Product", s.get("colours")), ("Evidence", p.get("evidence")),
            ("Confidence", p.get("confidence")), ("Needs Human Check", p.get("needs_human_check")),
        ]))
    sheet("Products", prod_rows, {"Title": 40, "Evidence": 70, "Needs Human Check": 60, "Colour Names On Product": 50, "Cleanup Flags": 40}, approve=True)
    use = Counter(n for p in source.values() for n in p.get("colours", []))
    sheet("Colour_Families", [OrderedDict([("Colour Name", m["colour_name"]), ("Colour Family", m["color_family"]), ("Secondary Family", m.get("secondary_family")),
                                           ("Pattern", m.get("pattern")), ("Confidence", m.get("confidence")), ("Products Using", use.get(m["colour_name"], 0)),
                                           ("Reasoning", m.get("reasoning"))]) for m in colour_map.values()], {"Reasoning": 70}, approve=True)
    voc = proposals.get("vocabulary", {}) if isinstance(proposals, dict) else {}
    vocab_rows = []
    for field, values in voc.items():
        for v in values:
            vocab_rows.append(OrderedDict([("Field", field), ("Value", v),
                                           ("Products Using", sum(1 for p in included if v in (p.get(field.replace("_values", "")) if isinstance(p.get(field.replace("_values", "")), list) else [p.get(field.replace("_values", ""))])))]))
    sheet("Custom_Vocabulary", vocab_rows)
    sheet("Definitions_To_Create", [OrderedDict([("Namespace", d["namespace"]), ("Key", d["key"]), ("Type", d["type"]), ("Name", d["name"]),
                                                  ("Then in Search & Discovery", "Filters > Add filter > select this metafield")]) for d in plan["custom_definitions_to_create"]])
    cleanup = []
    for p in products:
        for flag in p.get("cleanup_flags") or []:
            cleanup.append(OrderedDict([("Handle", p["handle"]), ("Title", p["title"]), ("Status", p.get("status")), ("Issue", flag)]))
    for key, label in (("fabric", "Celeste L'Amour UltraSculpt"),):
        cleanup.append(OrderedDict([("Handle", "(store-wide)"), ("Title", f"Category value entry '{label}' is stored under Fabric"),
                                    ("Status", "-"), ("Issue", "Would appear as a Fabric filter option; delete or relabel before enabling the Fabric filter")]))
    cleanup.append(OrderedDict([("Handle", "(store-wide)"), ("Title", "Duplicate category entries 'Pink' (pink, pink-1) and 'Skinny leg'/'Slim' (-1 copies)"),
                                ("Status", "-"), ("Issue", "Duplicates show twice in filters; keep one of each")]))
    sheet("Cleanup_Before_Filters", cleanup, {"Issue": 90, "Title": 60})
    panel = [OrderedDict([("Position", i), ("Filter Label", lab), ("Source", src)]) for i, (lab, src) in enumerate([
        ("Product Type", "custom.legging_style"), ("Size", "Variant option: Size"), ("Features", "shopify.activewear-clothing-features"),
        ("Benefits", "custom.legging_benefits"), ("Length", "shopify.pants-length-type"), ("Fit", "shopify.size-type"),
        ("Rise", "shopify.waist-rise"), ("Activity", "shopify.activity"), ("Collection", "custom.product_line"),
        ("Color", "shopify.color-pattern"), ("Offers", "Tags starting 'promo:'"), ("Price", "Price"), ("Availability", "Availability")], 1)]
    sheet("Search_Discovery_Setup", panel, {"Source": 50})
    sheet("Corrections", [OrderedDict([(k, v) for k, v in x.items()]) for x in log] +
          [OrderedDict([("target", i.get("handle") or i.get("colour")), ("field", i["field"]), ("current_value", i["value"]),
                        ("applied", "removed (not an allowed Shopify value)")]) for i in invalid], {"reason": 70})
    out = os.path.join(HERE, "Celeste_Leggings_Filters_DRAFT.xlsx")
    wb.save(out)
    print(json.dumps({"products": len(products), "included": len(included), "colours": len(colour_map),
                      "corrections_applied": sum(1 for x in log if x.get("applied")), "corrections_manual": sum(1 for x in log if not x.get("applied")),
                      "invalid_values_removed": len(invalid), "compliance_flags_suppressed": suppressed, "colour_names_without_mapping": len(missing_colours),
                      "metaobjects_needed": len(plan["metaobjects_needed"]),
                      "metaobjects_already_in_store": sum(1 for m in plan["metaobjects_needed"] if m["existing_metaobject_id"]),
                      "taxonomy_ids_missing": [m["label"] for m in plan["metaobjects_needed"] if not (m.get("taxonomy_value_id") or m.get("color_taxonomy_value_id"))]}, indent=1))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
