"""Turn raw/<collection>_<gender>/bundle.json into output/<collection>_<gender>/ JSON + CSV + XLSX.

Usage: python build_outputs.py [--collection leggings] [--gender womens]
"""
import argparse
import csv
import datetime as dt
import html as htmllib
import json
import os
import re
import sys
from collections import OrderedDict, defaultdict
from urllib.parse import urlencode

from bs4 import BeautifulSoup

from gsutil import load_json, lp, save_json
from scraper import BASE, FILTER_LABELS, MAX_VALUES_SHOWN, SIZE_LABELS, SIZE_ORDER, SORTS

LIST_SEP = " | "
SORT_LABELS = {"relevance": "Relevancy", "price_low_to_high": "Price: Low to High", "price_high_to_low": "Price: High to Low",
               "newest": "Newest", "highest_discount": "Discount: High to Low"}
MATERIAL_TOGGLE = "ecom.web.designed.for.material.attributes"


def iso_ms(v):
    if not v:
        return None
    return dt.datetime.fromtimestamp(v / 1000, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def as_list(v):
    if v is None or v == "":
        return []
    return v if isinstance(v, list) else [v]


def norm(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    return str(v).strip().lower()


def clean(v):
    return v.strip() if isinstance(v, str) else v


CONTROL_CHARS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")


def site_url(base, **params):
    params = {k: v for k, v in params.items() if v not in (None, "")}
    return f"{base}?{urlencode(params)}" if params else base


def size_key(s):
    s = (s or "").lower()
    return (SIZE_ORDER.index(s), s) if s in SIZE_ORDER else (len(SIZE_ORDER), s)


def text_of(node):
    return re.sub(r"\s+", " ", node.get_text(" ", strip=True)).strip()


def fmt_options(v):
    """legLengths / availableGarmentRises come as [{sku, value, selectedProduct}] on some products."""
    parts = []
    for x in as_list(v):
        if isinstance(x, dict):
            parts.append(f"{x.get('value')} ({x.get('sku')}{', this product' if x.get('selectedProduct') else ''})")
        else:
            parts.append(str(x))
    return LIST_SEP.join(parts)


# ---------------------------------------------------------------- description parsing
SKU_RE = re.compile(r"^\s*SKU\b", re.I)


def parse_description(desc_html):
    """Section-aware parser for the three layouts seen on Gymshark PDPs:
    <p><b>HEADING</b></p><ul><li>..</li></ul>,  <p><strong>HEADING</strong><br>• line<br>• line</p>,
    and single <p> blobs of '- ' lines with no headings."""
    soup = BeautifulSoup(desc_html or "", "html.parser")
    for br in soup.find_all("br"):
        br.replace_with("\n")
    cur = {"heading": "", "paragraphs": [], "bullets": []}
    sections = [cur]
    bullet_re = re.compile(r"^\s*[•\-–·*]\s*")

    def add_line(line, bold_texts):
        nonlocal cur
        line = re.sub(r"\s+", " ", htmllib.unescape(line)).strip()
        if not line:
            return
        if line in bold_texts and not bullet_re.match(line):
            cur = {"heading": line, "paragraphs": [], "bullets": []}
            sections.append(cur)
        elif bullet_re.match(line):
            item = bullet_re.sub("", line).strip()
            if item:
                cur["bullets"].append(item)
        else:
            cur["paragraphs"].append(line)

    for el in soup.children:
        name = getattr(el, "name", None)
        if name is None:
            for line in str(el).split("\n"):
                add_line(line, set())
        elif name in ("ul", "ol"):
            cur["bullets"].extend(text_of(li) for li in el.find_all("li") if text_of(li))
        else:
            bold_texts = {re.sub(r"\s+", " ", b.get_text("")).strip() for b in el.find_all(["b", "strong"])}
            for line in el.get_text("").split("\n"):
                add_line(line, bold_texts)
    sections = [x for x in sections if x["heading"] or x["paragraphs"] or x["bullets"]]

    def is_note(t):
        return t.upper().startswith("NOTE")

    def items(secs):
        out = []
        for x in secs:
            out += [b for b in x["bullets"] if not SKU_RE.match(b)]
            out += [q for q in x["paragraphs"] if not SKU_RE.match(q) and not is_note(q)]
        return out
    size_secs = [x for x in sections if re.search(r"SIZ(E|ING)", x["heading"], re.I)]
    mat_secs = [x for x in sections if re.search(r"MATERIAL|CARE|FABRIC", x["heading"], re.I) and x not in size_secs]
    note_secs = [x for x in sections if is_note(x["heading"])]
    intro_secs = [x for x in sections if x not in size_secs and x not in mat_secs and x not in note_secs]
    everything = [q for x in sections for q in x["bullets"] + x["paragraphs"] if not SKU_RE.match(q)]
    size_fit, materials = items(size_secs), items(mat_secs)
    layout = "headed sections" if (size_secs or mat_secs) else "no headings"
    intro_bullets = [b for x in intro_secs for b in x["bullets"] if not SKU_RE.match(b)]
    if not size_secs:  # no headings: classify loose lines
        size_fit = [q for q in intro_bullets if re.search(r"\bmodel\b|rise|waist|length|\bfit\b|inseam|\btall\b|short leg", q, re.I)]
    if not mat_secs:
        materials = [q for q in intro_bullets if re.search(r"\d+\s*%|wash|tumble|iron|bleach|dry clean|\bcare\b", q, re.I)]
    model = [q for q in everything if re.search(r"\bmodel\b", q, re.I)]
    model_matches = []
    for m in model:
        for mm in re.finditer(r"model(?:\s*\d+)?\s+is\s+(.+?)\s+(?:and\s+)?wears\s+(?:a\s+|an\s+)?(?:size\s+)?([A-Za-z0-9]+)", m, re.I):
            model_matches.append((mm.group(1).strip(), mm.group(2).strip().upper()))
    notes = [q for x in note_secs for q in x["bullets"] + x["paragraphs"]] + [q for x in sections for q in x["paragraphs"] if is_note(q)]
    return {
        "layout": layout,
        "sections": sections,
        "intro_heading": intro_secs[0]["heading"] if intro_secs else "",
        "intro_text": " ".join(q for x in intro_secs for q in x["paragraphs"] if not SKU_RE.match(q) and not is_note(q)),
        "intro_bullets": [b for b in intro_bullets if b not in size_fit and b not in materials] if layout == "no headings" else intro_bullets,
        "size_fit": size_fit,
        "materials_care": materials,
        "material_composition": [q for q in everything if re.search(r"\d+\s*%", q)],
        "model_info": model,
        "model_height": model_matches[0][0] if model_matches else None,
        "model_wears_size": model_matches[0][1] if model_matches else None,
        "all_models": [{"height": a, "size": b} for a, b in model_matches],
        "rise_bullets": [q for q in size_fit if re.search(r"rise|waist", q, re.I)],
        "length_bullets": [q for q in size_fit if re.search(r"length|inseam|crop|tall|short|\d+\s*(\"|in\b|inch|cm)", q, re.I)],
        "notes": notes,
        "sku_line": next((q for x in sections for q in x["bullets"] + x["paragraphs"] if SKU_RE.match(q)), None),
        "text": text_of(soup),
    }


# ---------------------------------------------------------------- contentful / PDP content blocks
def rich_text(node):
    if isinstance(node, str):
        return node
    if isinstance(node, dict):
        if node.get("nodeType") == "text":
            return node.get("value", "")
        parts = [rich_text(c) for c in node.get("content", [])]
        return ("\n" if node.get("nodeType") == "document" else "").join(p for p in parts if p)
    return ""


def media_url(asset):
    try:
        f = asset["fields"]["file"]
        url = f.get("url")
        return ("https:" + url if url.startswith("//") else url), f.get("contentType")
    except (KeyError, TypeError, AttributeError):
        return None, None


def flatten_block(entry, ctype=None):
    ctype = ctype or entry.get("sys", {}).get("contentType", {}).get("sys", {}).get("id")
    f = entry.get("fields", {}) or {}
    block = {"type": ctype, "label": clean(f.get("contentfulLabel") or f.get("displayLabel")), "title": clean(f.get("title")) or None,
             "subtitle": clean(f.get("subtitle")), "copy": clean(rich_text(f.get("copy"))), "description": clean(rich_text(f.get("description"))),
             "link": f.get("labelLink"), "products": f.get("productsV2"), "media": [], "cards": []}
    for key in ("video", "mobileVideo", "desktopVideo", "mobileMedia", "desktopMedia", "mobileImage", "desktopImage", "image", "backgroundImage"):
        u, t = media_url(f.get(key))
        if u:
            block["media"].append({"slot": key, "url": u, "contentType": t})
    for card in (f.get("features") or []) + (f.get("cards") or []):
        cf = card.get("fields", {}) or {}
        c = {"title": clean(cf.get("title")), "description": clean(rich_text(cf.get("description"))), "label": clean(cf.get("contentfulLabel")),
             "media": [], "shopTheLookProducts": (cf.get("shopTheLookProducts") or []) +
             [h.get("productId") for h in (cf.get("mobileHotspots") or []) if h.get("productId")]}
        for key in ("icon", "backgroundImage", "mobileMedia", "desktopMedia", "video", "image", "videoFileMp4"):
            u, t = media_url(cf.get(key))
            if u:
                c["media"].append({"slot": key, "url": u, "contentType": t})
        block["cards"].append(c)
    return block


def pdp_blocks(pdp):
    blocks = [flatten_block(c) for c in (((pdp.get("contentfulProduct") or {}).get("fields") or {}).get("content") or [])]
    content = pdp.get("content") or {}
    if content.get("productPromotion"):
        blocks.append(flatten_block(content["productPromotion"], "pdp.productPromotion"))
    if content.get("features"):
        blocks.append(flatten_block(content["features"], "pdp.features"))
    return blocks


# ---------------------------------------------------------------- main build
def bv_colour_sku(listing_colour, sibling_record):
    if sibling_record:
        sizes = sibling_record.get("availableSizes") or []
        sku = (sizes[0].get("sku") if sizes else "") or ""
        if "-" in sku:
            return sku[: sku.rfind("-")]
    return (listing_colour or {}).get("sku")


def size_guide_key(genders, guide):
    g = set(genders or [])
    label = "Unisex" if {"f", "m"} <= g else ("Mens" if "m" in g else "Womens")
    return f"{label}|{guide}"


def build(collection, gender):
    B = load_json(os.path.join("raw", f"{collection}_{gender}", "bundle.json"))
    out_dir = os.path.join("output", f"{collection}_{gender}")
    site_views, alg, records = B["site_views"], B["algolia_sorts"], B["records"]
    fviews = B["filter_views"]
    pp0 = site_views["relevance"][0]["pageProps"]
    panel = site_views["relevance"][0].get("panel") or {"groups": []}
    toggles = {t["name"]: t.get("enabled") for p in site_views["relevance"] for t in p.get("toggles") or []}
    collection_title = pp0.get("title")
    collection_url = f"{BASE}/collections/{collection}/{gender}"
    checks = OrderedDict()

    # ---- orders per sort: website SSR (ground truth) and Algolia
    site_order, site_page = {}, {}
    ssr_hit = {}
    for name, pages in site_views.items():
        order = []
        for pi, p in enumerate(pages):
            for i, h in enumerate(p["pageProps"]["ssrQuery"]["hits"]):
                order.append(h["objectID"])
                site_page.setdefault(name, {})[h["objectID"]] = (pi, i + 1)
                ssr_hit.setdefault(h["objectID"], h)
        site_order[name] = order
        a_order = [h["objectID"] for h in alg[name]["hits"]]
        checks[f"sort_{name}_website_equals_algolia"] = (order == a_order and pages[0]["pageProps"]["ssrQuery"]["nbHits"] == alg[name]["nbHits"],
                                                         f"website={len(order)} (nbHits {pages[0]['pageProps']['ssrQuery']['nbHits']}) algolia={len(a_order)}")
    default_oids = site_order["relevance"]
    extra_oids = [o for name in SORTS for o in site_order[name] if o not in set(default_oids)]
    extra_oids = list(OrderedDict.fromkeys(extra_oids))
    all_oids = default_oids + extra_oids
    pos = {name: {o: i + 1 for i, o in enumerate(order)} for name, order in site_order.items()}
    view_of_sort = {s: v["name"] for v in fviews.values() for s in v["sorts"]}
    views_by_oid = {o: [v["name"] for v in fviews.values() if o in set(v["objectIDs"])] for o in all_oids}

    product_type_filters = pp0.get("productTypeFilters") or []
    pt_handles = {x["handle"]: x["name"] for x in product_type_filters}
    standalone = B["standalone_collections"]
    standalone_members = defaultdict(list)
    for s in standalone:
        for i, o in enumerate(s["site_order"]):
            standalone_members[o].append((s, i + 1))
        checks[f"standalone_page_{s['handle']}_website_equals_algolia"] = (s["site_order"] == s["algolia_order"],
                                                                           f"website={s['site_nbHits']} algolia={s['algolia_nbHits']}")

    rv = B["reviews"]
    pid_by_oid = rv["product_id_by_objectID"]
    probes = rv["probes"]
    fam_by_pid = {pid.lower(): fam for fam in rv["families"] for pid in fam["product_ids"]}
    materials = (B.get("material_attributes") or {}).get("styles") or {}
    size_guides = B.get("size_guides") or {}
    rec_by_handle = {r["handle"]: r for r in records.values()}

    def sku_of(v):
        sizes = v.get("availableSizes") or []
        sku = (sizes[0].get("sku") if sizes else None) or ""
        return sku[: sku.rfind("-")] if "-" in sku else (v.get("sku") or None)

    def rich(node):
        return clean(rich_text(node.get("json") if isinstance(node, dict) and "json" in node else node))
    hit_attrs = list(fviews["default"]["facet_members"].keys())

    # panel lookups: label per (attribute, value) and render position
    panel_label, panel_pos = {}, {}
    for g in panel["groups"]:
        for i, o in enumerate(g["options"]):
            panel_label[(g["attribute"], norm(o["value"]))] = o["label"]
            panel_pos[(g["attribute"], norm(o["value"]))] = (g["position"], i + 1, g["title"])

    def value_label(attr, v):
        if (attr, norm(v)) in panel_label:
            return panel_label[(attr, norm(v))]
        if attr == "sizeInStock":
            return SIZE_LABELS.get(v, str(v).upper())
        if attr == "discountPercentage":
            return f"{v}%"
        if attr == "collections" and v in pt_handles:
            return pt_handles[v]
        return v

    pt_rank = {sort: {c: {o: i for i, o in enumerate([o for o in site_order[sort] if c in as_list(records[o].get("collections"))], 1)}
                      for c in pt_handles} for sort in ("relevance", "highest_discount")}
    products, variants, images, swatches, content_rows, look_rows = [], [], [], [], [], []
    product_filters, collection_rows, review_stat_rows, context_rows = [], [], [], []
    colour_missing = []
    for n, oid in enumerate(all_oids, 1):
        h = records[oid]
        handle = h["handle"]
        pdp = (B["pdp"].get(handle) or {}).get("productData") or {}
        p = pdp.get("product") or {}
        desc = parse_description(p.get("description") or h.get("description"))
        in_default = oid in set(default_oids)
        page_idx, page_pos = site_page["relevance"].get(oid, (None, None))
        alg_sizes = sorted(h.get("availableSizes") or [], key=lambda s: size_key(s.get("size")))
        barcode = {s.get("sku"): s.get("barcode") for s in (p.get("availableSizes") or [])}
        listing_colours = (ssr_hit.get(oid) or {}).get("availableColours") or h.get("availableColours") or []
        pdp_colours = [{"sku": sku_of(v), "handle": v.get("handle"), "colourName": v.get("colour"),
                        "canonicalColour": (rec_by_handle.get(v.get("handle")) or {}).get("canonicalColour"),
                        "inStock": v.get("inStock"), "featuredImage": {"src": (v.get("featuredMedia") or {}).get("src")}}
                       for v in pdp.get("variants") or []]
        colours = pdp_colours or listing_colours
        if not colours:
            colour_missing.append(handle)
        guide_key = size_guide_key(p.get("gender") or h.get("gender"), p.get("sizeGuide") or h.get("sizeGuide"))
        guide = size_guides.get(guide_key)
        pid = pid_by_oid.get(oid)
        fam = fam_by_pid.get((pid or "").lower())
        probe_prod = next((pr for k, pr in ((probes.get(pid) or {}).get("Products") or {}).items() if k.lower() == (pid or "").lower()), {})
        bvs = probe_prod.get("ReviewStatistics") or {}
        stats_prod = next((pr for k, pr in ((probes.get(pid) or {}).get("StatsProducts") or {}).items() if k.lower() == (pid or "").lower()), {})
        bvf = stats_prod.get("FilteredReviewStatistics") or {}
        ssr_stats = (pdp.get("reviews") or {}).get("statistics") or {}
        media = h.get("media") or []
        feat_src = (h.get("featuredMedia") or {}).get("src")
        blocks = pdp_blocks(pdp)
        designed_for = next((b for b in blocks if b["type"] == "designedFor"), None)
        promo = next((b for b in blocks if b["type"] == "pdp.productPromotion"), None)
        mat = materials.get(h.get("sku")) or {}
        pt_for = [c for c in as_list(h.get("collections")) if c in pt_handles]
        stand_for = standalone_members.get(oid, [])

        filt = OrderedDict()
        for attr in hit_attrs:
            filt[attr] = [norm(v) for v in as_list(h.get(attr))]
        filt["price"] = [b["value"] for b in fviews["default"]["price_buckets"] if b["range"][0] <= (h.get("price") or 0) <= b["range"][1]]
        filt["product-type"] = pt_for

        row = OrderedDict([
            ("position", pos["relevance"].get(oid)), ("in_default_collection_view", in_default),
            ("only_in_discount_sort_view", not in_default),
            ("site_page_param", page_idx), ("position_on_page", page_pos),
            ("site_page_url", f"{collection_url}?page={page_idx}" if page_idx is not None else f"{collection_url}?sortBy=discountHTL&page={site_page['highest_discount'].get(oid, (None,))[0]}"),
            ("product_url", f"{BASE}/products/{handle}"), ("handle", handle), ("shopify_product_id", h.get("id")), ("objectID", oid),
            ("style_sku", h.get("sku")), ("colour_sku", pid), ("title", h.get("title")), ("colour", h.get("colour")),
            ("canonical_colour", h.get("canonicalColour")), ("gender", LIST_SEP.join(as_list(h.get("gender")))),
            ("product_type_path", h.get("type")), ("category", h.get("category")), ("subcategory", h.get("subcategory")),
            ("division", h.get("division")), ("segmentation", h.get("segmentation")), ("range_collection", h.get("range")),
            ("season", h.get("season")), ("tier", h.get("tier")), ("fit", h.get("fit")), ("garment_rise", h.get("garmentRise")),
            ("garment_length", h.get("garmentLength")), ("leg_length_options", fmt_options(p.get("legLengths") or h.get("legLengths"))),
            ("rise_options", fmt_options(h.get("availableGarmentRises"))), ("seam_type", h.get("seamType")),
            ("bra_support", h.get("braSupport")), ("pattern_type", h.get("patternType")), ("size_guide", h.get("sizeGuide")),
            ("size_guide_key", guide_key if guide else None), ("size_guide_title", (guide or {}).get("title")),
            ("features", LIST_SEP.join(clean(x) for x in as_list(h.get("features")))),
            ("activities", LIST_SEP.join(clean(x) for x in as_list(h.get("activities")))),
            ("labels", LIST_SEP.join(as_list(h.get("labels")))), ("promotional_messaging", h.get("promotionalMessaging")),
            ("is_new_release", h.get("isNewRelease")), ("in_stock", h.get("inStock")), ("will_restock", h.get("willRestock")),
            ("currency", "USD"), ("price", h.get("price")), ("compare_at_price", h.get("compareAtPrice")),
            ("discount_percentage", h.get("discountPercentage")), ("lowest_price", h.get("lowestPrice")),
            ("lowest_price_updated_at", h.get("lowestPriceUpdatedAt")),
            ("sizes_all", LIST_SEP.join(s["size"].upper() for s in alg_sizes)),
            ("sizes_in_stock", LIST_SEP.join(s["size"].upper() for s in alg_sizes if s.get("inStock"))),
            ("sizes_out_of_stock", LIST_SEP.join(s["size"].upper() for s in alg_sizes if not s.get("inStock"))),
            ("total_inventory", sum((s.get("inventoryQuantity") or 0) for s in alg_sizes)),
            ("percent_in_stock", h.get("percentInStock")), ("percent_in_stock_core_sizes", (h.get("percentInStockV2") or {}).get("coreSizes")),
            ("popularity", h.get("popularity")), ("created_at", iso_ms(h.get("createdAt"))),
            ("published_at", iso_ms(h.get("publishedAt"))), ("updated_at", iso_ms(h.get("updatedAt"))),
            ("star_rating", (h.get("rating") or {}).get("average")), ("star_rating_rounded", (h.get("rating") or {}).get("bucketed")),
            ("rating_count", (h.get("rating") or {}).get("count")),
            ("listing_rating_matches_reviews", None if not (h.get("rating") or {}).get("count") else (h.get("rating") or {}).get("count") == bvs.get("TotalReviewCount")),
            ("review_family", h.get("sku")), ("reviews_en_count", (fam or {}).get("TotalResults", 0)),
            ("bv_average_rating_all_locales", bvs.get("AverageOverallRating")), ("bv_review_count_all_locales", bvs.get("TotalReviewCount")),
            ("bv_average_rating_en", bvf.get("AverageOverallRating")), ("bv_review_count_en", bvf.get("TotalReviewCount")),
            ("recommended_count", ssr_stats.get("recommendedCount")), ("not_recommended_count", ssr_stats.get("notRecommendedCount")),
            ("image_count", len(media)), ("featured_image", feat_src), ("image_urls", LIST_SEP.join(m["src"] for m in media)),
            ("colour_count", len(colours)), ("colour_sibling_handles", LIST_SEP.join(c.get("handle") or "" for c in colours)),
            ("colour_names", LIST_SEP.join(c.get("colourName") or "" for c in colours)),
            ("listing_record_colour_count", len(listing_colours)),
            ("description_intro_heading", desc["intro_heading"]), ("description_intro", desc["intro_text"]),
            ("description_intro_bullets", LIST_SEP.join(desc["intro_bullets"])),
            ("size_and_fit", LIST_SEP.join(desc["size_fit"])), ("materials_and_care", LIST_SEP.join(desc["materials_care"])),
            ("material_composition", LIST_SEP.join(desc["material_composition"])), ("model_info", LIST_SEP.join(desc["model_info"])),
            ("model_height", desc["model_height"]), ("model_wears_size", desc["model_wears_size"]),
            ("all_models", LIST_SEP.join(f"{m['height']} wears {m['size']}" for m in desc["all_models"])),
            ("description_layout", desc["layout"]),
            ("description_notes", LIST_SEP.join(desc["notes"])), ("description_text", desc["text"]),
            ("description_html", p.get("description") or h.get("description")),
            ("designed_for", (designed_for or {}).get("copy")),
            ("feature_cards", LIST_SEP.join(f"{c['title']}: {c['description']}" for b in blocks
                                            if b["type"] in ("designedFor", "productFeatures", "pdp.features") for c in b["cards"])),
            ("promotion_title", (promo or {}).get("title")), ("promotion_copy", (promo or {}).get("copy")),
            ("get_the_look_skus", LIST_SEP.join(str(x).upper() for x in as_list(p.get("getTheLook") or h.get("getTheLook")))), ("complete_the_set_sku", h.get("completeTheSetSku")),
            ("consolidation_key", h.get("consolidationKey")), ("scope", h.get("scope")),
            ("title_es", h.get("title_es")), ("description_es_html", h.get("description_es")),
            ("seo_title", (p.get("seo") or {}).get("title")), ("seo_description", (p.get("seo") or {}).get("description")),
            ("online_store_url", p.get("onlineStoreUrl")),
        ])
        for k in ("coverage", "compression", "softness", "stretch", "breathability", "sweatManagement", "fabricWeight"):
            row[f"fabric_{k}"] = (mat.get("attributes") or {}).get(k)
        for k in ("waistbandRise", "seamless", "scrunch", "pockets", "activity"):
            row[f"fabric_feature_{k}"] = (mat.get("features") or {}).get(k)
        row["fabric_attributes_displayed_on_site"] = toggles.get(MATERIAL_TOGGLE) if mat else None
        row["in_collection"] = f"{collection_title} ({gender})"
        row["product_type_filters"] = LIST_SEP.join(pt_handles[c] for c in pt_for)
        row["standalone_product_type_pages"] = LIST_SEP.join(s["name"] for s, _ in stand_for)
        row["shopify_collections"] = LIST_SEP.join(as_list(h.get("collections")))
        row["gendered_collections"] = LIST_SEP.join(as_list(h.get("genderedCollections")))
        for name in SORTS:
            row[f"sort_pos_{name}"] = pos[name].get(oid)
        for attr in ["product-type", "sizeInStock", "features", "fit", "garmentRise", "activities", "range", "canonicalColour",
                     "patternType", "discountPercentage", "price", "garmentLength"]:
            row[f"filter_{attr}"] = LIST_SEP.join(filt.get(attr, []))
        nested = {
            "position": row["position"], "views": views_by_oid[oid], "in_default_collection_view": in_default,
            "site_page_param": page_idx, "position_on_page": page_pos,
            "algolia_record": {k: v for k, v in h.items() if k != "_views"}, "pdp_colour_picker": pdp_colours,
            "listing_available_colours": listing_colours, "size_guide_key": guide_key if guide else None,
            "bazaarvoice_english_stats": bvf or None,
            "pdp_product": p, "pdp_colour_variants": pdp.get("variants"), "pdp_get_the_look_products": pdp.get("getTheLookProducts"),
            "pdp_review_statistics": ssr_stats, "pdp_content": pdp.get("content"), "content_blocks": blocks,
            "description_parsed": desc, "fabric_attributes": mat or None, "bazaarvoice_product": probe_prod,
            "review_family": h.get("sku"), "filters": filt, "sort_positions": {k: pos[k].get(oid) for k in SORTS},
            "collections": {"main": {"handle": collection, "title": collection_title, "gender": gender, "position": row["position"]},
                            "product_type_filters": [{"handle": c, "name": pt_handles[c]} for c in pt_for],
                            "standalone_product_type_pages": [{"handle": s["handle"], "name": s["name"], "position": ps} for s, ps in stand_for],
                            "shopify_collections": as_list(h.get("collections")),
                            "gendered_collections": as_list(h.get("genderedCollections"))},
        }
        products.append({"row": row, "nested": nested})

        for s in alg_sizes:
            variants.append(OrderedDict([("handle", handle), ("title", h.get("title")), ("colour", h.get("colour")),
                                         ("shopify_variant_id", s.get("id")), ("sku", s.get("sku")), ("size", s.get("size")),
                                         ("size_label", SIZE_LABELS.get(s.get("size"), (s.get("size") or "").upper())),
                                         ("barcode", barcode.get(s.get("sku"))), ("price", s.get("price")),
                                         ("compare_at_price", h.get("compareAtPrice")), ("in_stock", s.get("inStock")),
                                         ("inventory_quantity", s.get("inventoryQuantity"))]))
        for m in media:
            images.append(OrderedDict([("handle", handle), ("title", h.get("title")), ("colour", h.get("colour")),
                                       ("position", m.get("position")), ("src", m.get("src")), ("width", m.get("width")),
                                       ("height", m.get("height")), ("alt", m.get("alt")), ("shopify_media_id", m.get("id")),
                                       ("is_featured", m.get("src") == feat_src), ("created_at", m.get("created_at")),
                                       ("updated_at", m.get("updated_at"))]))
        all_handles = {records[o]["handle"] for o in all_oids}
        listing_by_handle = {c.get("handle"): c for c in listing_colours}
        pdp_by_handle = {c.get("handle"): c for c in pdp_colours}
        picker_pos = {c.get("handle"): i for i, c in enumerate(pdp_colours, 1)}
        for hd in OrderedDict.fromkeys([c.get("handle") for c in pdp_colours] + [c.get("handle") for c in listing_colours]):
            pc, lc = pdp_by_handle.get(hd), listing_by_handle.get(hd)
            c = pc or lc
            sib = rec_by_handle.get(hd) or {}
            swatches.append(OrderedDict([("handle", handle), ("sibling_handle", hd),
                                         ("sibling_colour_sku", (pc or {}).get("sku") or bv_colour_sku(lc, sib)),
                                         ("sibling_colour_name", (pc or {}).get("colourName") or (lc or {}).get("colourName")),
                                         ("sibling_canonical_colour", sib.get("canonicalColour") or (lc or {}).get("canonicalColour")),
                                         ("sibling_swatch_image", (c.get("featuredImage") or {}).get("src")),
                                         ("shown_in_pdp_colour_picker", pc is not None), ("pdp_picker_position", picker_pos.get(hd)),
                                         ("sibling_in_stock", (pc or {}).get("inStock")),
                                         ("in_listing_record_availableColours", lc is not None),
                                         ("listing_record_colour_name", (lc or {}).get("colourName")),
                                         ("sibling_is_self", hd == handle), ("sibling_in_this_dataset", hd in all_handles)]))
        for b in blocks:
            base = OrderedDict([("handle", handle), ("block_type", b["type"]), ("block_label", b["label"]), ("block_title", b["title"]),
                                ("block_subtitle", b["subtitle"]), ("block_copy", b["copy"] or b["description"]), ("block_link", b["link"]),
                                ("block_media", LIST_SEP.join(m["url"] for m in b["media"]))])
            if not b["cards"]:
                content_rows.append(OrderedDict(base, card_title=None, card_description=None, card_media=None, card_products=None))
            for c in b["cards"]:
                content_rows.append(OrderedDict(base, card_title=c["title"], card_description=c["description"],
                                                card_media=LIST_SEP.join(m["url"] for m in c["media"]),
                                                card_products=LIST_SEP.join(x for x in c["shopTheLookProducts"] if x)))
        for g in pdp.get("getTheLookProducts") or []:
            look_rows.append(OrderedDict([("handle", handle), ("look_sku", g.get("sku")), ("look_title", g.get("title")),
                                          ("look_colour", g.get("colour")), ("look_handle", g.get("handle")), ("look_price", g.get("price")),
                                          ("look_in_stock", g.get("inStock")), ("look_image", (g.get("featuredMedia") or {}).get("src"))]))
        for attr, vals in filt.items():
            for v in vals:
                a = "collections" if attr == "product-type" else attr
                product_filters.append(OrderedDict([("handle", handle), ("objectID", oid), ("filter_attribute", attr),
                                                    ("filter_label", "Product Type" if attr == "product-type" else FILTER_LABELS.get(attr, attr)),
                                                    ("value", v), ("value_label", value_label(a, v)),
                                                    ("shown_in_site_panel", (a, norm(v)) in panel_pos)]))
        if in_default:
            collection_rows.append(OrderedDict([("collection_handle", collection), ("collection_title", f"{collection_title} ({gender})"),
                                                ("relationship", "main collection (default view)"), ("url", collection_url),
                                                ("handle", handle), ("position", row["position"])]))
        if pos["highest_discount"].get(oid):
            collection_rows.append(OrderedDict([("collection_handle", collection), ("collection_title", f"{collection_title} ({gender})"),
                                                ("relationship", "sort view: Discount: High to Low"), ("url", f"{collection_url}?sortBy=discountHTL"),
                                                ("handle", handle), ("position", pos["highest_discount"][oid])]))
        for c in pt_for:
            if in_default:
                collection_rows.append(OrderedDict([("collection_handle", c), ("collection_title", pt_handles[c]),
                                                    ("relationship", "Product Type filter (default view)"),
                                                    ("url", site_url(collection_url, collections=c)), ("handle", handle),
                                                    ("position", pt_rank["relevance"][c].get(oid))]))
            if pos["highest_discount"].get(oid):
                collection_rows.append(OrderedDict([("collection_handle", c), ("collection_title", pt_handles[c]),
                                                    ("relationship", "Product Type filter (Discount: High to Low view)"),
                                                    ("url", site_url(collection_url, sortBy="discountHTL", collections=c)), ("handle", handle),
                                                    ("position", pt_rank["highest_discount"][c].get(oid))]))
        for s, ps in stand_for:
            collection_rows.append(OrderedDict([("collection_handle", s["handle"]), ("collection_title", s["name"]),
                                                ("relationship", "standalone product-type collection page"),
                                                ("url", f"{BASE}/collections/{s['handle']}/{gender}"), ("handle", handle), ("position", ps)]))
        for c in as_list(h.get("collections")):
            collection_rows.append(OrderedDict([("collection_handle", c), ("collection_title", None), ("relationship", "shopify collection"),
                                                ("url", None), ("handle", handle), ("position", None)]))
        for c in as_list(h.get("genderedCollections")):
            collection_rows.append(OrderedDict([("collection_handle", c), ("collection_title", None), ("relationship", "gendered collection"),
                                                ("url", None), ("handle", handle), ("position", None)]))

        dist = {d.get("ratingValue"): d.get("count") for d in ssr_stats.get("ratingDistribution") or []}
        rs = OrderedDict([("handle", handle), ("colour_sku", pid), ("review_family", h.get("sku")),
                          ("site_average_rating", ssr_stats.get("averageRating")), ("site_total_reviews", ssr_stats.get("totalReviews")),
                          ("site_recommended", ssr_stats.get("recommendedCount")), ("site_not_recommended", ssr_stats.get("notRecommendedCount"))])
        for star in (5, 4, 3, 2, 1):
            rs[f"stars_{star}_count"] = dist.get(star)
        for sr in ssr_stats.get("secondaryRatingsAverages") or []:
            rs[f"avg_{sr['id']}"] = sr.get("averageRating")
            rs[f"avg_{sr['id']}_scale"] = f"{sr.get('label')}: 1={sr.get('minLabel')} … {sr.get('valueRange')}={sr.get('maxLabel')}"
        rs["bv_all_locales_avg"], rs["bv_all_locales_count"] = bvs.get("AverageOverallRating"), bvs.get("TotalReviewCount")
        rs["bv_en_avg"], rs["bv_en_count"] = bvf.get("AverageOverallRating"), bvf.get("TotalReviewCount")
        review_stat_rows.append(rs)
        for dim, d in (ssr_stats.get("ContextDataDistribution") or {}).items():
            for v in d.get("Values") or []:
                context_rows.append(OrderedDict([("handle", handle), ("dimension", d.get("Label") or dim), ("dimension_id", dim),
                                                 ("value", v.get("ValueLabel") or v.get("Value")), ("count", v.get("Count"))]))
    checks["every_product_has_colour_swatches"] = (not colour_missing, str(colour_missing))

    # ---- reviews (deduped by review Id; family = style sku)
    handles_by_style = defaultdict(list)
    handle_by_pid = {}
    for pr in products:
        handles_by_style[pr["row"]["style_sku"]].append(pr["row"]["handle"])
        handle_by_pid[(pr["row"]["colour_sku"] or "").lower()] = pr["row"]["handle"]
    sec_ids, ctx_ids = [], []
    for fam in rv["families"]:
        for r in fam["Results"]:
            for k in (r.get("SecondaryRatingsOrder") or list((r.get("SecondaryRatings") or {}).keys())):
                sec_ids.append(k) if k not in sec_ids else None
            for k in (r.get("ContextDataValuesOrder") or list((r.get("ContextDataValues") or {}).keys())):
                ctx_ids.append(k) if k not in ctx_ids else None
    reviews, seen, dup_conflicts = [], {}, []
    for fam in rv["families"]:
        for r in fam["Results"]:
            if r["Id"] in seen:
                if seen[r["Id"]] != fam["family"]:
                    dup_conflicts.append((r["Id"], seen[r["Id"]], fam["family"]))
                continue
            seen[r["Id"]] = fam["family"]
            resp = r.get("ClientResponses") or []
            row = OrderedDict([("review_id", r["Id"]), ("review_family", fam["family"]),
                               ("reviewed_colour_sku", r.get("ProductId")), ("reviewed_product_name", r.get("OriginalProductName")),
                               ("reviewed_handle_in_dataset", handle_by_pid.get((r.get("ProductId") or "").lower())),
                               ("shown_on_handles", LIST_SEP.join(handles_by_style.get(fam["family"], []))),
                               ("rating", r.get("Rating")), ("rating_range", r.get("RatingRange")), ("title", r.get("Title")),
                               ("review_text", r.get("ReviewText")), ("is_recommended", r.get("IsRecommended")),
                               ("nickname", r.get("UserNickname")), ("location", r.get("UserLocation")),
                               ("submitted_at", r.get("SubmissionTime")), ("last_modified_at", r.get("LastModificationTime")),
                               ("content_locale", r.get("ContentLocale")), ("is_ratings_only", r.get("IsRatingsOnly")),
                               ("is_featured", r.get("IsFeatured")), ("is_syndicated", r.get("IsSyndicated")),
                               ("campaign_id", r.get("CampaignId")), ("helpful_yes", r.get("TotalPositiveFeedbackCount")),
                               ("helpful_no", r.get("TotalNegativeFeedbackCount")), ("helpfulness", r.get("Helpfulness")),
                               ("photo_urls", LIST_SEP.join(((ph.get("Sizes") or {}).get("large") or (ph.get("Sizes") or {}).get("normal") or {}).get("Url", "") for ph in (r.get("Photos") or []))),
                               ("photo_count", len(r.get("Photos") or [])),
                               ("gymshark_response", "\n".join(x.get("Response", "") for x in resp) or None),
                               ("gymshark_response_date", resp[0].get("Date") if resp else None)])
            for k in sec_ids:
                v = (r.get("SecondaryRatings") or {}).get(k) or {}
                row[f"rating_{k}"] = v.get("Value")
                row[f"rating_{k}_label"] = v.get("ValueLabel")
            for k in ctx_ids:
                v = (r.get("ContextDataValues") or {}).get(k) or {}
                row[f"reviewer_{k}"] = v.get("ValueLabel") or v.get("Value")
            for k, v in (r.get("AdditionalFields") or {}).items():
                row[f"extra_{k}"] = v.get("Value") if isinstance(v, dict) else v
            reviews.append(row)
    checks["reviews_no_cross_family_duplicates"] = (not dup_conflicts, str(dup_conflicts[:5]))
    checks["reviews_fully_paginated"] = (all(len(f["Results"]) == f["TotalResults"] for f in rv["families"]),
                                         str([(f["family"], len(f["Results"]), f["TotalResults"]) for f in rv["families"] if len(f["Results"]) != f["TotalResults"]]))
    checks["review_family_equals_bv_family"] = (not rv.get("family_mismatch"), json.dumps(rv.get("family_mismatch"))[:400])
    unmapped = sum(1 for r in reviews if not r["reviewed_handle_in_dataset"])
    fam_styles = {r["review_family"] for r in reviews}
    checks["every_review_family_links_to_a_product"] = (fam_styles <= set(handles_by_style), str(fam_styles - set(handles_by_style)))

    # ---- filters per view: definitions, counts, membership cross-check
    by_oid = {pr["row"]["objectID"]: pr for pr in products}
    filters_rows = []
    url_params = {g["attribute"] for g in panel["groups"] if g["attribute"] not in (None, "sortBy")} | {"collections"}
    for vname, view in fviews.items():
        pool = set(view["objectIDs"])
        view_sort = None if "relevance" in view["sorts"] else SORTS[view["sorts"][0]][0]
        local = defaultdict(lambda: defaultdict(set))
        for o in pool:
            for attr, vals in by_oid[o]["nested"]["filters"].items():
                for v in vals:
                    local[attr][v].add(o)
        mismatches = []
        top20 = view["facet_counts"]["ui_top20"]
        for attr, vals in view["facet_members"].items():
            shown_order = list((top20.get(attr) or {}).keys())
            for v, info in sorted(vals.items(), key=lambda kv: -kv[1]["nbHits"]):
                mine = local[attr].get(norm(v), set())
                ok = set(info["objectIDs"]) == mine
                if not ok:
                    mismatches.append((attr, v, info["nbHits"], len(mine)))
                in_panel = (attr, norm(v)) in panel_pos
                filters_rows.append(OrderedDict([
                    ("view", vname), ("view_sorts", LIST_SEP.join(SORT_LABELS[s] for s in view["sorts"])),
                    ("filter_attribute", attr), ("filter_label", "Product Type" if attr == "collections" and v in pt_handles else FILTER_LABELS.get(attr, attr)),
                    ("value", norm(v)), ("value_raw", v), ("value_label", value_label(attr, v)), ("site_count", info["nbHits"]), ("local_count", len(mine)),
                    ("membership_matches_site", ok),
                    ("site_facet_rank", shown_order.index(v) + 1 if v in shown_order else None),
                    ("rendered_in_site_panel", in_panel if vname == "default" else None),
                    ("panel_group_position", panel_pos[(attr, norm(v))][0] if in_panel else None),
                    ("panel_option_position", panel_pos[(attr, norm(v))][1] if in_panel else None),
                    ("site_url_param", attr in url_params),
                    ("url", site_url(collection_url, sortBy=view_sort, **{attr: v}) if attr in url_params else None)]))
        for b in view["price_buckets"]:
            mine = {o for o in pool if b["range"][0] <= (records[o].get("price") or 0) <= b["range"][1]}
            ok = set(b["objectIDs"]) == mine
            if not ok:
                mismatches.append(("price", b["value"], b["nbHits"], len(mine)))
            in_panel = ("price", b["value"]) in panel_pos
            filters_rows.append(OrderedDict([("view", vname), ("view_sorts", LIST_SEP.join(SORT_LABELS[s] for s in view["sorts"])),
                                             ("filter_attribute", "price"), ("filter_label", "Price"), ("value", b["value"]), ("value_raw", b["value"]),
                                             ("value_label", value_label("price", b["value"]) if in_panel else f"${b['range'][0]} - ${b['range'][1]}"),
                                             ("site_count", b["nbHits"]), ("local_count", len(mine)), ("membership_matches_site", ok),
                                             ("site_facet_rank", None), ("rendered_in_site_panel", in_panel if vname == "default" else None),
                                             ("panel_group_position", panel_pos[("price", b["value"])][0] if in_panel else None),
                                             ("panel_option_position", panel_pos[("price", b["value"])][1] if in_panel else None),
                                             ("site_url_param", True), ("url", site_url(collection_url, sortBy=view_sort, price=b["value"]))]))
        checks[f"filter_membership_matches_site_view_{vname}"] = (not mismatches, str(mismatches[:10]))
        # website SSR facet counts for this view
        sort0 = view["sorts"][0]
        ssr_f = site_views[sort0][0]["pageProps"]["ssrQuery"]["facets"]
        bad = []
        for attr, vals in ssr_f.items():
            for v, c in vals.items():
                n_local = sum(1 for o in pool if float(records[o].get("price") or 0) == float(v)) if attr == "price" else len(local[attr].get(norm(v), set()))
                if n_local != c:
                    bad.append((attr, v, c, n_local))
        checks[f"website_facet_counts_match_local_view_{vname}"] = (not bad, str(bad[:10]))

    # rendered panel == site facets (top 16 per group, same order) for the default view
    top20 = fviews["default"]["facet_counts"]["ui_top20"]
    panel_bad = []
    for g in panel["groups"]:
        attr = g["attribute"]
        rendered = [norm(o["value"]) for o in g["options"]]
        if attr in (None, "sortBy"):
            continue
        if attr == "collections":
            expected = [x["handle"] for x in product_type_filters][:MAX_VALUES_SHOWN]
        elif attr == "price":
            expected = [b["value"] for b in fviews["default"]["price_buckets"]][:MAX_VALUES_SHOWN]
        elif attr == "sizeInStock":
            expected = sorted((norm(v) for v in (top20.get(attr) or {})), key=size_key)[:MAX_VALUES_SHOWN]
        else:
            expected = [norm(v) for v in (top20.get(attr) or {})][:MAX_VALUES_SHOWN]
        if rendered != expected:
            panel_bad.append({"group": g["title"], "rendered": rendered, "expected": expected})
    checks["rendered_filter_panel_matches_facets"] = (not panel_bad, json.dumps(panel_bad)[:800])
    pdp_err = [hd for hd, d in B["pdp"].items() if d.get("error")]
    checks["all_pdps_fetched"] = (not pdp_err, str(pdp_err))
    pdp_mismatch = [pr["row"]["handle"] for pr in products if (pr["nested"]["pdp_product"] or {}).get("id") not in (None, pr["nested"]["algolia_record"]["id"])]
    checks["pdp_ids_match_listing"] = (not pdp_mismatch, str(pdp_mismatch))

    panel_rows = []
    for g in panel["groups"]:
        for i, o in enumerate(g["options"], 1):
            attr = g["attribute"]
            cnt = None
            if attr == "price":
                cnt = next((b["nbHits"] for b in fviews["default"]["price_buckets"] if b["value"] == o["value"]), None)
            elif attr not in (None, "sortBy"):
                cnt = (fviews["default"]["facet_counts"]["all"].get(attr) or {}).get(o["value"])
            panel_rows.append(OrderedDict([("group_position", g["position"]), ("group_title", g["title"]), ("url_param", attr),
                                           ("option_position", i), ("option_value", o["value"]), ("option_label", o["label"]),
                                           ("input_type", o["type"]), ("product_count_default_view", cnt),
                                           ("url", site_url(collection_url, **{attr: o["value"]}) if attr and attr != "sortBy" else site_url(collection_url, sortBy=o["value"]))]))

    panel_by_sort = []
    all_titles = list(OrderedDict.fromkeys(g["title"] for k in SORTS for g in (site_views[k][0].get("panel") or {}).get("groups", [])))
    for t in all_titles:
        r = OrderedDict([("group_title", t)])
        for k in SORTS:
            grp = next((g for g in (site_views[k][0].get("panel") or {}).get("groups", []) if g["title"] == t), None)
            r[f"shown_when_sorted_by: {SORT_LABELS[k]}"] = bool(grp)
            r[f"option_count: {SORT_LABELS[k]}"] = len(grp["options"]) if grp else 0
        attr = next((g["attribute"] for k in SORTS for g in (site_views[k][0].get("panel") or {}).get("groups", []) if g["title"] == t), None)
        r["url_param"] = attr
        r["filterable_on_indices"] = LIST_SEP.join(SORT_LABELS[k] for k in SORTS if attr in (alg[k].get("facetable_attributes") or []) or attr in ("sortBy", "price"))
        panel_by_sort.append(r)

    disc_oids = site_order["highest_discount"]
    counts_default = fviews["default"]["facet_counts"]["all"].get("collections") or {}
    counts_disc = (fviews["highest_discount"]["facet_counts"]["all"].get("collections") or {}) if "highest_discount" in fviews else {}

    def summary(handle_, title, rel, url, site_default, site_disc, members):
        return OrderedDict([("collection_handle", handle_), ("title", title), ("relationship", rel), ("url", url),
                            ("site_count_default_view", site_default), ("site_count_discount_view", site_disc),
                            ("dataset_count_default_view", sum(1 for o in default_oids if o in members)),
                            ("dataset_count_discount_view", sum(1 for o in disc_oids if o in members)),
                            ("dataset_count_all_products", sum(1 for o in all_oids if o in members))])
    collection_summary = [summary(collection, collection_title, "main collection", collection_url, pp0["ssrQuery"]["nbHits"],
                                  site_views["highest_discount"][0]["pageProps"]["ssrQuery"]["nbHits"], set(all_oids))]
    for x in product_type_filters:
        members = {o for o in all_oids if x["handle"] in as_list(records[o].get("collections"))}
        collection_summary.append(summary(x["handle"], x["name"], "Product Type filter on this page", site_url(collection_url, collections=x["handle"]),
                                          counts_default.get(x["handle"], 0), counts_disc.get(x["handle"], 0), members))
    for st in standalone:
        collection_summary.append(summary(st["handle"], st["name"], "standalone product-type collection page",
                                          f"{BASE}/collections/{st['handle']}/{gender}", st["site_nbHits"], None, set(st["site_order"])))
    all_colls = OrderedDict()
    for o in all_oids:
        for c in as_list(records[o].get("collections")):
            all_colls.setdefault(c, set()).add(o)
    for c, members in sorted(all_colls.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        collection_summary.append(summary(c, None, "shopify collection", None, counts_default.get(c, 0), counts_disc.get(c, 0), members))
    cs_bad = [r["collection_handle"] for r in collection_summary if r["relationship"] in ("shopify collection", "Product Type filter on this page")
              and (r["site_count_default_view"] != r["dataset_count_default_view"] or r["site_count_discount_view"] != r["dataset_count_discount_view"])]
    checks["collection_summary_counts_match_site_facets"] = (not cs_bad, str(cs_bad[:10]))

    sort_rows = [OrderedDict([("handle", pr["row"]["handle"]), ("title", pr["row"]["title"]), ("colour", pr["row"]["colour"]),
                              ("price", pr["row"]["price"]), ("discount_percentage", pr["row"]["discount_percentage"])] +
                             [(f"pos_{k} ({SORT_LABELS[k]})", pr["row"][f"sort_pos_{k}"]) for k in SORTS]) for pr in products]

    cc = pp0.get("collectionContent") or {}
    cf = cc.get("fields") or {}
    header = (cf.get("header") or {}).get("fields") or {}
    page_rows = [OrderedDict([("field", k), ("value", v)]) for k, v in [
        ("url", collection_url), ("title", collection_title), ("gender", pp0.get("gender")),
        ("meta_title", (pp0.get("meta") or {}).get("title")), ("meta_description", (pp0.get("meta") or {}).get("description")),
        ("seo_title", (pp0.get("seo") or {}).get("title")), ("seo_body_html", (pp0.get("seo") or {}).get("description")),
        ("header_heading", header.get("heading")), ("header_description", header.get("description")),
        ("header_links", LIST_SEP.join(f"{(l.get('fields') or {}).get('title') or (l.get('fields') or {}).get('label')} -> {(l.get('fields') or {}).get('url') or (l.get('fields') or {}).get('link')}" for l in header.get("links") or [])),
        ("product_count_text", panel.get("product_count_text")), ("default_view_products", len(default_oids)),
        ("discount_sort_view_products", len(site_order["highest_discount"])),
        ("top10_carousel_handles", LIST_SEP.join(x.get("handle", "") for x in pp0.get("top10Products") or [])),
        ("subcategory_tiles", LIST_SEP.join(f"{(s.get('fields') or {}).get('title')} -> /collections/{(s.get('fields') or {}).get('slug')}/{gender}" for s in cf.get("subcategories") or [])),
        ("product_type_filters", LIST_SEP.join(f"{x['name']} ({x['handle']})" for x in product_type_filters)),
        ("filter_value_display_cap", f"each filter group renders at most {MAX_VALUES_SHOWN} values (site code: index > 15 hidden)"),
    ]]
    def card_text(entry):
        f = (entry or {}).get("fields") or {}
        title = clean(f.get("title") or f.get("label") or f.get("heading") or f.get("contentfulLabel"))
        link = f.get("link") or f.get("url") or f.get("buttonLink") or f.get("href") or f.get("labelLink")
        img = next((media_url(f.get(k))[0] for k in ("image", "desktopImage", "mobileImage", "desktopMedia", "mobileMedia", "media")
                    if media_url(f.get(k))[0]), None)
        return f"{title} -> {link}" + (f" [img: {img}]" if img else "")
    for tab in cf.get("linkCardCarouselTabs") or []:
        tf = tab.get("fields") or {}
        page_rows.append(OrderedDict([("field", f"link_card_tab: {tf.get('tabTitle') or tf.get('title')}"),
                                      ("value", LIST_SEP.join(card_text(c) for c in tf.get("linkCards") or []))]))
    lcc = (cf.get("linkCardCarousel") or {}).get("fields") or {}
    if lcc:
        page_rows.append(OrderedDict([("field", f"link_card_carousel: {lcc.get('title')}"),
                                      ("value", LIST_SEP.join(card_text(c) for c in lcc.get("linkCards") or []))]))
    for tile in cf.get("heroTiles") or []:
        tf = tile.get("fields") or {}
        page_rows.append(OrderedDict([("field", f"hero_tile: {clean(tf.get('title'))}"),
                                      ("value", f"{clean(tf.get('copy'))} | {tf.get('buttonLabel')} -> {tf.get('buttonLink')} | "
                                                f"desktop: {media_url(tf.get('desktopMedia'))[0]} | mobile: {media_url(tf.get('mobileMedia'))[0]}")]))
    page_rows.append(OrderedDict([("field", "embedded_banner_position"), ("value", cf.get("embeddedBannerPosition"))]))
    for i, faq in enumerate((pp0.get("seo") or {}).get("faqSchema") or [], 1):
        page_rows.append(OrderedDict([("field", f"faq_{i}_question"), ("value", faq.get("name"))]))
        page_rows.append(OrderedDict([("field", f"faq_{i}_answer"), ("value", (faq.get("acceptedAnswer") or {}).get("text"))]))

    guide_rows, fit_rows = [], []
    used_guides = defaultdict(int)
    for pr in products:
        if pr["row"]["size_guide_key"]:
            used_guides[pr["row"]["size_guide_key"]] += 1
    for key, g in size_guides.items():
        if not g:
            continue
        for unit, field in (("cm", "sizesV2"), ("in", "sizesV2Inch")):
            table = g.get(field) or {}
            cols_ = table.get("columns") or []
            for ri, r in enumerate(table.get("rows") or [], 1):
                row_ = OrderedDict([("size_guide_key", key), ("guide_title", g.get("title")), ("gender", g.get("gender")),
                                    ("product_type", g.get("productType")), ("products_using_guide", used_guides.get(key, 0)),
                                    ("unit", unit), ("row", ri)])
                for ci, cell in enumerate(r.get("cells") or []):
                    row_[cols_[ci].strip().upper() if ci < len(cols_) else f"COL_{ci + 1}"] = clean(cell)
                guide_rows.append(row_)
        for sec in (((g.get("fitGuide") or {}).get("sectionsCollection") or {}).get("items") or []):
            for item in ((sec.get("contentCollection") or {}).get("items") or []):
                base_ = [("size_guide_key", key), ("section", sec.get("title")), ("section_type", sec.get("type"))]
                if item.get("__typename") == "FitGuideInstructions":
                    fit_rows.append(OrderedDict(base_ + [("item_type", "instructions"), ("title", None), ("text", clean(item.get("tip"))),
                                                         ("media", (item.get("videogif") or {}).get("url"))]))
                    for st in ((item.get("stepsCollection") or {}).get("items") or []):
                        fit_rows.append(OrderedDict(base_ + [("item_type", "instruction step"), ("title", clean(st.get("title"))),
                                                             ("text", rich(st.get("description"))), ("media", (st.get("image") or {}).get("url"))]))
                else:
                    fit_rows.append(OrderedDict(base_ + [("item_type", "card"), ("title", clean(item.get("title"))),
                                                         ("text", rich(item.get("description"))), ("media", (item.get("image") or {}).get("url"))]))
    missing_guides = [pr["row"]["handle"] for pr in products if not pr["row"]["size_guide_key"]]
    checks["size_guide_found_for_every_product"] = (not missing_guides, str(missing_guides[:10]))
    size_heading = re.compile(r"SIZ(?:E|ING)\s*(?:&amp;|&|AND)\s*(?:FIT|CARE)", re.I)
    bad_parse = [pr["row"]["handle"] for pr in products if size_heading.search(pr["row"]["description_html"] or "") and not pr["row"]["size_and_fit"]]
    checks["description_size_and_fit_parsed_when_present"] = (not bad_parse, str(bad_parse[:10]))
    en_mismatch = [(pr["row"]["handle"], pr["row"]["bv_review_count_en"], pr["row"]["reviews_en_count"]) for pr in products
                   if (pr["row"]["reviews_en_count"] or 0) > 0 and pr["row"]["bv_review_count_en"] != pr["row"]["reviews_en_count"]]
    checks["english_review_stats_match_review_rows"] = (not en_mismatch, str(en_mismatch[:10]))
    swatch_style_skus = [r["handle"] for r in swatches if r["sibling_colour_sku"] and "-" not in r["sibling_colour_sku"]]
    checks["swatch_skus_are_colour_level"] = (not swatch_style_skus, str(swatch_style_skus[:5]))
    listing_rating_anomalies = [(pr["row"]["handle"], pr["row"]["rating_count"], pr["row"]["bv_review_count_all_locales"]) for pr in products
                                if pr["row"]["listing_rating_matches_reviews"] is False]

    tables = OrderedDict([
        ("products", [p["row"] for p in products]), ("variants_sizes", variants), ("images", images), ("colour_swatches", swatches),
        ("reviews", reviews), ("review_stats", review_stat_rows), ("reviewer_context", context_rows),
        ("filter_panel", panel_rows), ("filter_panel_by_sort", panel_by_sort), ("filters", filters_rows), ("product_filters", product_filters),
        ("collections", collection_rows), ("collections_summary", collection_summary), ("sort_orders", sort_rows),
        ("collection_page", page_rows), ("size_guides", guide_rows), ("size_guide_fit_guide", fit_rows),
        ("content_blocks", content_rows), ("get_the_look", look_rows),
    ])
    meta = {"source_collection_url": collection_url,
            "page_param_note": "The site's ?page= parameter is 0-indexed: ?page=0 shows products 1-60, ?page=1 shows products 61-120+.",
            "scrape_started_at": B.get("scrape_started_at"), "scraped_at": B["scraped_at"], "collection_title": collection_title,
            "gender": gender, "default_view_product_count": len(default_oids), "discount_sort_extra_products": len(extra_oids),
            "total_products_in_dataset": len(all_oids), "seo": pp0.get("meta"), "algolia_index": "production_us_products_v2",
            "collection_filter": f"genderedCollections:{B['gender_code']}_{collection}",
            "sorts": {k: {"label": SORT_LABELS[k], "url_param": SORTS[k][0], "index": alg[k]["index"], "nbHits": alg[k]["nbHits"], "view": view_of_sort[k],
                          "facetable_attributes": alg[k].get("facetable_attributes"),
                          "panel_groups": [g["title"] for g in (site_views[k][0].get("panel") or {}).get("groups", [])]} for k in SORTS},
            "views": {k: {"sorts": v["sorts"], "index": v["index"], "product_count": len(v["objectIDs"]),
                          "price_buckets": [{kk: b[kk] for kk in ("range", "value", "nbHits")} for b in v["price_buckets"]]} for k, v in fviews.items()},
            "filter_panel": panel, "product_type_filters": product_type_filters, "toggles": toggles, "size_guides": size_guides,
            "upstream_anomalies": {"listing_rating_count_differs_from_bazaarvoice": listing_rating_anomalies},
            "checks": {k: {"pass": bool(v[0]), "detail": v[1]} for k, v in checks.items()}}
    save_json(os.path.join(out_dir, "products.json"), {"meta": meta, "products": [p["nested"] for p in products]}, indent=1)
    save_json(os.path.join(out_dir, "reviews.json"), {"meta": {k: meta[k] for k in ("source_collection_url", "scraped_at")}, "families": rv["families"]})
    save_json(os.path.join(out_dir, "checks.json"), meta["checks"], indent=1)
    csv_dir = os.path.join(out_dir, "csv")
    os.makedirs(lp(csv_dir), exist_ok=True)
    for name, rows in tables.items():
        cols = list(OrderedDict.fromkeys(k for r in rows for k in r))
        with open(lp(os.path.join(csv_dir, f"{name}.csv")), "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            for r in rows:
                w.writerow({k: (CONTROL_CHARS.sub("", r.get(k)) if isinstance(r.get(k), str) else r.get(k)) for k in cols})
    write_xlsx(os.path.join(out_dir, f"gymshark_{collection}_{gender}.xlsx"), tables, meta)
    return meta, tables


def write_xlsx(path, tables, meta):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill
    from openpyxl.utils import get_column_letter
    wb = Workbook()
    ws = wb.active
    ws.title = "README"
    ws.append(["Gymshark collection scrape"])
    ws["A1"].font = Font(bold=True, size=14)
    for k in ("source_collection_url", "page_param_note", "scrape_started_at", "scraped_at", "collection_title",
              "default_view_product_count", "discount_sort_extra_products", "total_products_in_dataset", "algolia_index", "collection_filter"):
        ws.append([k, str(meta[k])])
    ws.append([])
    ws.append(["Sort option", "url param", "products shown"])
    for k, v in meta["sorts"].items():
        ws.append([v["label"], f"?sortBy={v['url_param']}", v["nbHits"]])
    ws.append([])
    ws.append(["Validation check", "pass", "detail"])
    for k, v in meta["checks"].items():
        ws.append([k, v["pass"], v["detail"]])
    ws.append([])
    ws.append(["Sheet", "rows"])
    for name, rows in tables.items():
        ws.append([name, len(rows)])
    ws.column_dimensions["A"].width = 52
    ws.column_dimensions["B"].width = 70
    illegal = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")
    for name, rows in tables.items():
        sh = wb.create_sheet(name[:31])
        cols = list(OrderedDict.fromkeys(k for r in rows for k in r))
        sh.append(cols)
        for c in sh[1]:
            c.font = Font(bold=True, color="FFFFFF")
            c.fill = PatternFill("solid", fgColor="1F2937")
        for r in rows:
            vals = []
            for k in cols:
                v = r.get(k)
                if isinstance(v, (list, dict)):
                    v = json.dumps(v, ensure_ascii=False)
                if isinstance(v, str):
                    v = illegal.sub("", v)
                    if len(v) > 32767:
                        v = v[:32700] + " …[truncated; full value in CSV/JSON]"
                vals.append(v)
            sh.append(vals)
        sh.freeze_panes = "B2"
        if rows:
            sh.auto_filter.ref = sh.dimensions
        for i, k in enumerate(cols, 1):
            sh.column_dimensions[get_column_letter(i)].width = min(60, max(10, len(k) + 2))
    wb.save(lp(path))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--collection", default="leggings")
    ap.add_argument("--gender", default="womens")
    a = ap.parse_args()
    meta, tables = build(a.collection, a.gender)
    print(f"products: default view {meta['default_view_product_count']} + discount-sort extras {meta['discount_sort_extra_products']}")
    for name, rows in tables.items():
        print(f"{name:22s} {len(rows)} rows")
    print("\nCHECKS")
    for k, v in meta["checks"].items():
        print(("PASS " if v["pass"] else "FAIL ") + k, "" if v["pass"] else v["detail"])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
