"""Stage F -- the duplication engine.

For every scraped product in data/halara-products.json:
  1. resolve its source handle via config/pairing.yaml (explicit > sources > default)
  2. clone the source's full row block from config/source-template.xlsx
  3. set a new unique Handle on every row, clear ID / Variant ID, Command = NEW
  4. rebuild variant rows from colors x sizes and image rows from variant-images.json
  5. apply override-core + override-value fields (field-map.yaml classes)
  6. inherit reference + passthrough columns from the source unchanged

Writes:
  output/halara-import.xlsx       valid Matrixify Products sheet
  output/halara_index.csv         human-readable index
  output/generation-report.json   per-clone log (source, #variants, #images, filled/skipped)

Usage:  python build_import.py
"""
import sys
import csv
import json
import pathlib

import openpyxl

import halara_common as hc
import build_pdp_metafields as bp

LOG = hc.setup_logger("build_import")

PRODUCTS_SHEET = "Products"

# PDP value-metafields folded in PER PRODUCT (new columns appended after the 358
# source columns). These JSON/list/text fields are what the theme's Section A/B
# read; deriving them from each product's OWN scraped data is what fixes the
# cross-category bleed (a dress no longer inherits leggings highlight/fit copy).
PDP_VALUE_FIELDS = [
    ("custom", "pdp_fabric_features", "json"),
    ("custom", "pdp_highlight_cards", "json"),
    ("custom", "pdp_fit_features_title", "single_line_text_field"),
    ("custom", "pdp_feature_tags", "list.single_line_text_field"),
    ("custom", "pdp_materials_text", "multi_line_text_field"),
    ("custom", "pdp_care_text", "multi_line_text_field"),
    ("custom", "pdp_swatch_hex_map", "json"),
]

# Category -> Shopify collection title (Matrixify "Custom Collections" column).
# Matrixify creates any collection that doesn't exist yet on import. "Leggings"
# and "Shorts" already exist in-store; the other four are created on first import.
COLLECTION_MAP = {
    "leggings": "Leggings",
    "shorts-1": "Shorts",
    "joggers": "Joggers & Pants",
    "dresses-skirts-1": "Dresses & Skirts",
    "tops": "Tops",
    "denim": "Denim",
}

# Scraped promo label (activity.label) -> offer-collection title. The promo text
# block on the PDP links to this collection, and the product is added to it.
# 6 already exist in-store; the rest are created on demand. Keyed on the EXACT
# scraped string (note the quirky spacing/commas Halara uses).
PROMO_MAP = {
    "Buy 2, Get 1 Free": "Buy 2, Get 1 FREE",
    "Buy 1, Get 1  Free": "Buy 1, Get 1 FREE",
    "Buy 2 For $59, 4 For $118": "Buy 2 For $59",
    "Buy 2 For $69 ,4 For $138": "Buy 2 For $69",
    "Buy 3 For $59, 4 For $78": "Buy 3 For $59",
    "Mix & Match: 3 For $99": "Buy 3 for $99",
    "Buy 3 Get 4th Free": "Buy 3, Get 4th FREE",
    "Clearance Sale": "Clearance Sale",
    "Limited Time Sale": "Limited Time Sale",
    "ACC: Buy 2, 20% Off | Buy 3, 30% Off": "Buy More, Save More",
}


DEFAULT_PROMO_COLLECTION = "Buy 2, Get 1 FREE"   # Celeste hero offer (also the template)


# Leggings style sub-collections (the "Shop by style" row on the Leggings page).
# A leggings product joins EVERY sub-collection whose keyword appears in its title
# or feature tags -> products legitimately fall into several.
LEGGINGS_SUBCOLLECTIONS = [
    ("UltraSculpt™ Leggings", ["ultrasculpt"]),
    ("High Waisted Leggings", ["high-waist", "high waist", "ultra high"]),
    ("Pocket Leggings", ["pocket"]),
    ("Butt Lifting Leggings", ["butt-lift", "butt lift", "scrunch", "lifting"]),
    ("Tummy Control Leggings", ["tummy control", "tummy-control"]),
    ("Seamless Flow Leggings", ["seamless"]),
    ("Crossover Leggings", ["crossover"]),
    ("Flare Leggings", ["flare", "bootcut"]),
    ("Softlyzero™ Leggings", ["softlyzero"]),
]


def subcollections_for(record):
    if record.get("collection") != "leggings":
        return []
    hay = ((record.get("title") or "") + " " +
           " ".join(record.get("feature_tags") or [])).lower()
    return [t for t, kws in LEGGINGS_SUBCOLLECTIONS if any(k in hay for k in kws)]


def promo_collection_for(record):
    # the product's scraped promo, else default to the store hero offer so promo
    # text + collection link + membership always agree (no orphan promo text).
    return PROMO_MAP.get((record.get("promo_text") or "").strip()) or DEFAULT_PROMO_COLLECTION


# --------------------------------------------------------------------------- #
# Load source template row block
# --------------------------------------------------------------------------- #
def load_source(headers_out):
    wb = openpyxl.load_workbook(hc.SOURCE_TEMPLATE)
    ws = wb[PRODUCTS_SHEET]
    rows = list(ws.iter_rows(values_only=True))
    wb.close()
    headers = list(rows[0])
    headers_out.extend(headers)
    data = []
    for r in rows[1:]:
        data.append({headers[i]: ("" if r[i] is None else r[i])
                     for i in range(len(headers))})
    # group by handle
    blocks = {}
    for d in data:
        h = d.get("Handle")
        blocks.setdefault(h, []).append(d)
    return headers, blocks


# --------------------------------------------------------------------------- #
# Pairing resolution
# --------------------------------------------------------------------------- #
def make_resolver(pairing):
    explicit = pairing.get("explicit") or {}
    sources = pairing.get("sources") or []
    default = pairing.get("default_source")

    # build a count-based lookup if Mode 2 is used
    counted = []
    if sources:
        for s in sources:
            if isinstance(s, dict) and s.get("handle"):
                counted.append((s["handle"], int(s.get("count") or 0)))

    state = {"index": 0}

    def resolve(slug):
        if slug in explicit:
            return explicit[slug]
        if counted:
            idx = state["index"]
            running = 0
            for handle, cnt in counted:
                running += cnt
                if idx < running:
                    state["index"] += 1
                    return handle
            state["index"] += 1
            return counted[-1][0]  # overflow -> last source
        return default

    return resolve


# --------------------------------------------------------------------------- #
# Value helpers
# --------------------------------------------------------------------------- #
def is_empty(v):
    return v in (None, "", [], {}, False, 0, "0", 0.0)


def dotted_get(obj, path):
    cur = obj
    for part in path.split("."):
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        else:
            return None
    return cur


def col_type(name):
    if "[" in name and name.endswith("]"):
        return name[name.rindex("[") + 1:-1].strip()
    return ""


def serialize_for_type(name, v):
    t = col_type(name)
    if t == "boolean":
        return "True" if v else "False"
    if t.startswith("list.") or t == "json":
        if isinstance(v, str):
            return v
        return json.dumps(v, ensure_ascii=False)
    if t == "rating":
        if isinstance(v, dict):
            return json.dumps(v, ensure_ascii=False)
        return str(v)
    return str(v)


def slugify(s):
    return hc.slugify(s)


def source_size_set(blocks):
    """Normalized (lowercased, sorted) tuple of the source product's sizes,
    used by the fallback audit to detect clones that fell back to source sizes."""
    sizes = []
    for block in blocks.values():
        for r in block:
            v = r.get("Option2 Value")
            if v and v not in sizes:
                sizes.append(v)
        break  # single-source template; first block is enough
    return tuple(sorted(str(s).strip().lower() for s in sizes))


# --------------------------------------------------------------------------- #
# Build one clone's rows
# --------------------------------------------------------------------------- #
def build_plan(headers, block, value_cols, inherit_cols):
    """Precompute everything reusable for one source block so build_clone can
    emit list-rows with no per-row dict creation or column scanning. The big
    win: inherited columns are reduced to ONLY the cells that are non-empty in
    the source (the ~195 inventory columns are blank, so they cost nothing)."""
    idx = {h: i for i, h in enumerate(headers)}
    source0 = block[0]
    src_var_rows = [r for r in block if r.get("Option1 Value")] or [source0]

    def as_list(r):
        return [("" if r.get(h) is None else r.get(h)) for h in headers]

    source0_list = as_list(source0)
    prod_idx, var_idx = [], []
    for col in inherit_cols:
        i = idx[col["name"]]
        nm = col["name"]
        (var_idx if nm.startswith("Variant ") or nm.startswith("Inventory ")
         else prod_idx).append(i)

    product_fill = [(i, source0_list[i]) for i in prod_idx if source0_list[i] != ""]
    var_fill_rows = []
    for r in src_var_rows:
        rl = as_list(r)
        var_fill_rows.append([(i, rl[i]) for i in var_idx if rl[i] != ""])

    value_idx = [(idx[c["name"]], c) for c in value_cols]
    core = {n: idx[n] for n in (
        "Handle", "ID", "Variant ID", "Variant Inventory Item ID", "Row #",
        "Top Row", "Command", "Title", "Body HTML", "Vendor", "Type", "Tags",
        "Tags Command", "Status", "Published", "Option1 Name", "Option1 Value",
        "Option2 Name", "Option2 Value", "Variant Command", "Variant Position",
        "Variant SKU", "Variant Image", "Variant Price", "Variant Compare At Price",
        "Image Type", "Image Src", "Image Command", "Image Position",
        "Image Width", "Image Height", "Image Alt Text", "Custom Collections",
        "Variant Inventory Policy")}
    return {
        "ncols": len(headers), "source0": source0, "source0_list": source0_list,
        "product_fill": product_fill, "var_fill_rows": var_fill_rows,
        "n_src_var": len(src_var_rows), "value_idx": value_idx, "core": core,
    }


def build_clone(record, reviews, plan, pairing, new_handle, report, variant_images,
                status="Active", published="True"):
    source0 = plan["source0"]
    C = plan["core"]
    ncols = plan["ncols"]
    src_price0 = source0.get("Variant Price")
    src_cmp0 = source0.get("Variant Compare At Price")

    # Merge review sources: __NEXT_DATA__ aggregate first, Playwright file on top.
    merged = dict(record)
    base_reviews = dict(record.get("reviews") or {})
    rf = reviews or {}
    if rf:
        agg = dict(base_reviews.get("aggregate") or {})
        for k, v in (rf.get("aggregate") or {}).items():
            if v not in (None, ""):
                agg[k] = v
        base_reviews["aggregate"] = agg
        base_reviews["payload"] = rf
        base_reviews.setdefault("reviews", rf.get("reviews"))
    merged["reviews"] = base_reviews

    brand = pairing.get("brand") or pairing.get("vendor") or source0.get("Vendor")
    vendor = pairing.get("vendor") or source0.get("Vendor")
    # productType per item: scraped category4Name (Pants/Jeans/Tank Tops/...),
    # then a per-collection fallback, then pairing/source/Leggings.
    _type_fb = {"leggings": "Leggings", "joggers": "Pants", "shorts-1": "Shorts",
                "denim": "Jeans", "dresses-skirts-1": "Dresses", "tops": "Tops"}
    ptype = (record.get("category") or _type_fb.get(record.get("collection"))
             or pairing.get("product_type") or source0.get("Type") or "Leggings")
    title = resolve_title(pairing, record, source0, brand)
    body = record.get("body_html") or source0.get("Body HTML")
    tags = resolve_tags(record, source0)

    colors = [c for c in (record.get("colors") or []) if c.get("label")]
    sizes = record.get("sizes") or ["XS", "S", "M", "L", "XL", "XXL"]
    color_imgs = variant_images.get(record["slug"], {})

    variants = []
    for c in colors:
        cl = c["label"]
        imgs0 = color_imgs.get(cl) or c.get("images") or []
        first_img = imgs0[0] if imgs0 else None
        for sz in sizes:
            variants.append((cl, sz, first_img))
    flat_imgs = []
    for c in colors:
        cl = c["label"]
        for u in (color_imgs.get(cl) or c.get("images") or []):
            flat_imgs.append((cl, u))

    n_var = len(variants)
    n_img = len(flat_imgs)
    n_rows = max(n_var, n_img, 1)

    product_fill = plan["product_fill"]
    value_idx = plan["value_idx"]
    var_fill_rows = plan["var_fill_rows"]
    n_src_var = plan["n_src_var"]
    rec_price = record.get("price")
    rec_cmp = record.get("compare_at_price")
    title_or_slug = title or record.get("slug")

    filled = set()
    rows = []
    for i in range(n_rows):
        row = [""] * ncols
        row[C["Handle"]] = new_handle
        if i == 0:
            for (j, v) in product_fill:
                row[j] = v
            for (j, col) in value_idx:
                val = resolve_value(col, merged, pairing, source0, brand)
                if val not in (None, ""):
                    row[j] = val
                    filled.add(col["name"])
            row[C["Command"]] = "NEW"
            row[C["Title"]] = title or ""
            row[C["Body HTML"]] = body or ""
            row[C["Vendor"]] = vendor or ""
            row[C["Type"]] = ptype
            row[C["Tags"]] = tags or ""
            row[C["Tags Command"]] = "REPLACE"
            row[C["Status"]] = status
            row[C["Published"]] = published
            # collection membership: category + (if any) promo collection.
            # Semicolon-separated so titles containing commas (e.g. "Buy 2, Get
            # 1 FREE") stay intact for Matrixify.
            _colls = []
            _cat = COLLECTION_MAP.get(record.get("collection"))
            if _cat:
                _colls.append(_cat)
            _colls += subcollections_for(record)   # leggings style sub-collections
            _promo = promo_collection_for(record)
            if _promo:
                _colls.append(_promo)
            if _colls and "Custom Collections" in C:
                row[C["Custom Collections"]] = "; ".join(_colls)
        if i < n_var:
            for (j, v) in var_fill_rows[i if i < n_src_var else n_src_var - 1]:
                row[j] = v
            cl, sz, first_img = variants[i]
            row[C["Variant Command"]] = "MERGE"
            # in-stock: overselling allowed so every color/size is purchasable
            row[C["Variant Inventory Policy"]] = "continue"
            row[C["Option1 Name"]] = "Color"
            row[C["Option1 Value"]] = cl
            row[C["Option2 Name"]] = "Size"
            row[C["Option2 Value"]] = sz
            row[C["Variant Position"]] = i + 1
            row[C["Variant SKU"]] = "%s-%s-%s" % (
                new_handle, slugify(cl), slugify(str(sz)))
            row[C["Variant Price"]] = rec_price if not is_empty(rec_price) else (src_price0 or "")
            if not is_empty(rec_cmp):
                row[C["Variant Compare At Price"]] = rec_cmp
            elif src_cmp0:
                row[C["Variant Compare At Price"]] = src_cmp0
            if first_img:
                row[C["Variant Image"]] = first_img
        if i < n_img:
            cl, url = flat_imgs[i]
            row[C["Image Command"]] = "MERGE"
            row[C["Image Src"]] = url
            row[C["Image Position"]] = i + 1
            row[C["Image Alt Text"]] = "%s - %s" % (title_or_slug, cl)
        rows.append(row)

    report["variants"] = n_var
    report["images"] = n_img
    report["fields_filled"] = sorted(filled)
    report["fields_skipped"] = sorted(
        c["name"] for (_j, c) in value_idx if c["name"] not in filled)
    report["zero_images"] = (n_img == 0)
    return rows


def resolve_title(pairing, record, source0, brand):
    mode = (pairing.get("title_mode") or "scraped").strip()
    if mode == "source":
        return source0.get("Title")
    if mode.startswith("template:"):
        pattern = mode.split(":", 1)[1]
        try:
            return pattern.format(title=record.get("title") or "",
                                  brand=brand or "",
                                  slug=record.get("slug") or "")
        except Exception:
            return record.get("title") or source0.get("Title")
    return record.get("title") or source0.get("Title")


def resolve_tags(record, source0):
    src_tags = source0.get("Tags") or ""
    promo = record.get("promo_text")
    if not promo:
        return src_tags
    parts = [p.strip() for p in src_tags.split(",") if p.strip()]
    parts = [p for p in parts if not p.lower().startswith("promo:")]
    parts.append("promo: %s" % promo)
    return ", ".join(parts)


def resolve_value(col, merged, pairing, source0, brand):
    name = col["name"]
    nd = col.get("next_data_path") or ""
    rk = col.get("record_key") or ""
    src_val = source0.get(name, "")

    if nd.startswith("constant:"):
        return nd.split(":", 1)[1].strip()
    if nd.startswith("pairing"):
        key = nd.split(".", 1)[1].split()[0] if "." in nd else "brand"
        v = pairing.get(key)
        return v if not is_empty(v) else (src_val or None)
    if rk:
        v = dotted_get(merged, rk)
        if is_empty(v):
            return src_val or None
        return serialize_for_type(name, v)
    return src_val or None


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #
def _arg(argv, flag, default=None):
    return argv[argv.index(flag) + 1] if flag in argv else default


def main(argv):
    # --- scoping / output flags (default = full run, unchanged behavior) ------
    only_coll = _arg(argv, "--collection")
    outdir = pathlib.Path(_arg(argv, "--outdir", str(hc.OUTPUT)))
    name = _arg(argv, "--name", "halara-import")
    no_per_collection = ("--no-per-collection" in argv) or bool(only_coll)
    draft = "--draft" in argv
    slugs_filter = None
    if "--slugs" in argv:
        slugs_filter = set(s for s in _arg(argv, "--slugs", "").split(",") if s)
    if "--slugs-file" in argv:
        sf = json.load(open(_arg(argv, "--slugs-file"), encoding="utf-8"))
        slugs_filter = set(sf["all"] if isinstance(sf, dict) and "all" in sf else sf)
    status = "Draft" if draft else "Active"
    published = "False" if draft else "True"
    outdir.mkdir(parents=True, exist_ok=True)

    headers = []
    source_headers, blocks = load_source(headers)
    headers = source_headers

    fm = hc.load_field_map()
    cols = fm["columns"]
    value_cols = [c for c in cols if c["class"] == "override-value"]
    inherit_cols = [c for c in cols if c["class"] == "inherit-reference"]

    pairing = hc.load_simple_yaml(hc.PAIRING) if hc.PAIRING.exists() else {}
    resolve_source = make_resolver(pairing)
    prefix = pairing.get("handle_prefix") or "celeste"

    products = hc.read_json(hc.HALARA_PRODUCTS, default={}) or {}
    if isinstance(products, list):
        products = {p["slug"]: p for p in products if p.get("slug")}
    # apply scope filters
    if only_coll:
        products = {s: r for s, r in products.items()
                    if r.get("collection") == only_coll}
    if slugs_filter:
        products = {s: r for s, r in products.items() if s in slugs_filter}
    LOG.info("build scope: collection=%s slugs=%s draft=%s -> %d products, out=%s/%s.xlsx",
             only_coll, len(slugs_filter) if slugs_filter else "all", draft,
             len(products), outdir, name)
    # load once (large file) -- never per product
    variant_images = hc.read_json(hc.VARIANT_IMAGES, default={}) or {}

    if not products:
        LOG.warning("No products in scope. Nothing to build.")

    # Combined write_only workbook + (optionally) one per collection.
    by_coll_dir = outdir / "by-collection"
    if not no_per_collection:
        by_coll_dir.mkdir(parents=True, exist_ok=True)
    # sheet header = source 358 cols + the folded-in PDP value-metafield columns.
    # (build_plan/build_clone keep using the 358 `headers`; the extra cells are
    # appended per row below.)
    pdp_headers = [bp.metafield_header(ns, k, t) for ns, k, t in PDP_VALUE_FIELDS]
    out_headers = headers + pdp_headers
    pdp_unmapped = set()
    # Existing field-map metafield columns whose value we OVERRIDE with the
    # corrected per-product PDP value (e.g. blank fabric story for products with
    # no branded fabric series, instead of dumping "Fabric & Care" + materials).
    _override_specs = [("custom", "pdp_fabric_title", "single_line_text_field"),
                       ("custom", "pdp_fabric_description", "multi_line_text_field"),
                       ("custom", "pdp_brand_name", "single_line_text_field")]
    _override_idx = [(headers.index(bp.metafield_header(ns, k, t)), ns, k, t)
                     for ns, k, t in _override_specs
                     if bp.metafield_header(ns, k, t) in headers]

    out_wb = openpyxl.Workbook(write_only=True)
    ws = out_wb.create_sheet(PRODUCTS_SHEET)
    ws.append(out_headers)

    coll_wb = {}   # collection -> (wb, ws)

    def coll_ws(coll):
        if coll not in coll_wb:
            wb = openpyxl.Workbook(write_only=True)
            w = wb.create_sheet(PRODUCTS_SHEET)
            w.append(out_headers)
            coll_wb[coll] = (wb, w)
        return coll_wb[coll][1]

    used_handles = set()
    report = {"products": [], "summary": {}}
    index_rows = []
    total_rows = 0
    total_variants = 0
    total_images = 0
    zero_image_slugs = []
    skipped_no_colors = []
    per_coll = {}  # collection -> stats dict

    src_sizes_norm = source_size_set(blocks)
    plans = {}  # src_handle -> precomputed plan (cached)

    for slug, record in products.items():
        src_handle = resolve_source(slug)
        block = blocks.get(src_handle)
        if not block:
            LOG.error("slug %s: source handle '%s' not in template; skipping",
                      slug, src_handle)
            continue
        coll = record.get("collection") or "uncategorized"
        # skip malformed entries (numeric searchKey -> no colors/images): they
        # can't form a valid Matrixify product. Recorded for the audit.
        if not [c for c in (record.get("colors") or []) if c.get("label")]:
            skipped_no_colors.append(slug)
            continue
        new_handle = "%s-%s" % (prefix, slugify(slug))
        base = new_handle
        n = 2
        while new_handle in used_handles:
            new_handle = "%s-%d" % (base, n)
            n += 1
        used_handles.add(new_handle)

        reviews_file = hc.read_json(hc.REVIEWS / ("%s.json" % slug), default=None)
        rep = {"slug": slug, "new_handle": new_handle, "source_used": src_handle,
               "collection": coll}
        plan = plans.get(src_handle)
        if plan is None:
            plan = build_plan(headers, block, value_cols, inherit_cols)
            plans[src_handle] = plan
        rows = build_clone(record, reviews_file, plan, pairing, new_handle, rep,
                           variant_images, status=status, published=published)
        # --- fold in PER-PRODUCT PDP value-metafields (cross-category fix) ---
        try:
            basic, ext = bp.load_product(slug)
            pdpvals = bp.compute_values(slug, basic, ext, pdp_unmapped)
            extra0 = [bp.serialize_cell(t, pdpvals.get((ns, k)))
                      for ns, k, t in PDP_VALUE_FIELDS]
            # override existing field-map fabric columns with corrected values
            for j, ns, k, t in _override_idx:
                rows[0][j] = bp.serialize_cell(t, pdpvals.get((ns, k)))
        except Exception as e:                      # raw missing -> leave blank
            LOG.warning("PDP values unavailable for %s (%s); columns blank", slug, e)
            extra0 = [""] * len(PDP_VALUE_FIELDS)
        blank = [""] * len(PDP_VALUE_FIELDS)
        for i, rl in enumerate(rows):
            ws.append(rl + (extra0 if i == 0 else blank))
        if not no_per_collection:
            cw = coll_ws(coll)
            for i, rl in enumerate(rows):
                cw.append(rl + (extra0 if i == 0 else blank))

        total_rows += len(rows)
        total_variants += rep["variants"]
        total_images += rep["images"]
        if rep["zero_images"]:
            zero_image_slugs.append(slug)

        # provenance for the fallback audit
        price = record.get("price")
        sizes_norm = tuple(sorted(str(s).strip().lower()
                                  for s in (record.get("sizes") or [])))
        rep["price"] = price
        rep["price_source"] = record.get("price_source")
        rep["sizes_source"] = record.get("sizes_source")
        rep["sizes_match_source"] = (sizes_norm == src_sizes_norm)
        rep["agg_rating"] = (record.get("reviews") or {}).get("aggregate", {}).get("rating")
        rep["agg_count"] = (record.get("reviews") or {}).get("aggregate", {}).get("count")
        rep["has_reviews_file"] = bool(reviews_file)
        report["products"].append(rep)

        cs = per_coll.setdefault(coll, {
            "products": 0, "rows": 0, "variants": 0, "images": 0,
            "with_reviews_file": 0, "with_agg_rating": 0, "zero_images": 0})
        cs["products"] += 1
        cs["rows"] += len(rows)
        cs["variants"] += rep["variants"]
        cs["images"] += rep["images"]
        cs["with_reviews_file"] += 1 if reviews_file else 0
        cs["with_agg_rating"] += 1 if rep["agg_rating"] not in (None, "") else 0
        cs["zero_images"] += 1 if rep["zero_images"] else 0

        index_rows.append({
            "slug": slug,
            "collection": coll,
            "new_handle": new_handle,
            "title": record.get("title"),
            "source_used": src_handle,
            "color_count": len([c for c in (record.get("colors") or []) if c.get("label")]),
            "variant_count": rep["variants"],
            "image_count": rep["images"],
            "price": price,
            "rating": rep["agg_rating"],
            "review_count": rep["agg_count"],
            "has_size_chart": bool((record.get("size_chart") or {}).get("enabled")),
            "status": "ok" if not rep["zero_images"] else "no-images",
        })

    xlsx_path = outdir / ("%s.xlsx" % name)
    out_wb.save(xlsx_path)
    if not no_per_collection:
        for coll, (wb, _w) in coll_wb.items():
            wb.save(by_coll_dir / ("%s.xlsx" % coll))

    # index csv (legacy names for the full default run; name-based otherwise so
    # scoped/draft runs never clobber each other)
    legacy = (name == "halara-import")
    idx_path = outdir / ("halara_index.csv" if legacy else "%s_index.csv" % name)
    fields = ["slug", "collection", "new_handle", "title", "source_used",
              "color_count", "variant_count", "image_count", "price",
              "rating", "review_count", "has_size_chart", "status"]
    with idx_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for r in index_rows:
            w.writerow(r)

    n_prod = len(report["products"])
    summary = {
        "products_generated": n_prod,
        "total_rows": total_rows,
        "avg_variants": round(total_variants / n_prod, 1) if n_prod else 0,
        "avg_images": round(total_images / n_prod, 1) if n_prod else 0,
        "zero_image_slugs": zero_image_slugs,
        "skipped_no_colors": skipped_no_colors,
        "per_collection": per_coll,
        "source_template": str(hc.SOURCE_TEMPLATE),
        "column_count": len(headers),
        "cross_category_note": (
            "pairing.yaml is Mode 1 with a single LEGGINGS source "
            "(%s). All clones across every collection inherit leggings-shaped "
            "reference fields (size-chart geometry, fabric features, offerings, "
            "product highlights). Per-category sources are a later step."
            % pairing.get("default_source")),
    }
    report["summary"] = summary
    report_path = outdir / ("generation-report.json" if legacy
                            else "%s_report.json" % name)
    hc.write_json(report_path, report)

    # console summary
    print("\n===== BUILD SUMMARY =====")
    print("Products generated : %d" % n_prod)
    print("Total rows         : %d (incl. header in file: +1)" % total_rows)
    print("Avg variants/prod  : %s" % summary["avg_variants"])
    print("Avg images/prod    : %s" % summary["avg_images"])
    print("Columns            : %d" % len(headers))
    print("Zero-image slugs   : %d" % len(zero_image_slugs))
    print("\nPer collection:")
    print("  %-18s %6s %6s %6s %6s %8s" %
          ("collection", "prods", "rows", "var/p", "img/p", "w/rating"))
    for coll, cs in sorted(per_coll.items()):
        pc = cs["products"] or 1
        print("  %-18s %6d %6d %6.1f %6.1f %8d" %
              (coll, cs["products"], cs["rows"], cs["variants"] / pc,
               cs["images"] / pc, cs["with_agg_rating"]))
    print("\nNOTE: %s" % summary["cross_category_note"])
    if draft:
        print("DRAFT MODE: every row Status=Draft, Published=False")
    print("\nOutput (xlsx)      : %s" % xlsx_path)
    if not no_per_collection:
        print("Output (per-coll)  : %s" % by_coll_dir)
    print("Index              : %s" % idx_path)
    print("Report             : %s" % report_path)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
