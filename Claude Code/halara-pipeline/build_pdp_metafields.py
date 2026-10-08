"""Stage G -- PDP metafield transform.

Reads the scraped next_data.json for a fixed set of products, computes a set of
deterministic Shopify *product* metafield VALUES that drive the rebranded
"Celeste L'Amour UltraSculpt" product detail page (PDP), and emits a
Matrixify-importable Products sheet plus the metafield definitions for the
six NEW keys.

Pure stdlib + openpyxl. Deterministic, idempotent and re-runnable: re-running
overwrites the three artifacts byte-for-byte (modulo openpyxl's xlsx zip
timestamps). Reuses halara_common (paths, slugify, IO).

Data shape (verified against the actual 15 files; the original spec was partly
wrong):
  props.pageProps.dataResult.props.reqGoodsBasicInfo      -> basic
  props.pageProps.dataResult.props.goodsDetailExtendedInfo-> ext
  ext.feature.tags / .title          (ALL products)
  ext.spuFabricSeries                (SOME products; branded-fabric only)
  ext.spuMaterialFabricCareDesc      (ALL products; HTML Materials/Care)
  ext.productHighlights.data         (can be empty)
  basic.colors[]                     {label, productSkuList[], imgs[], ...}
  basic.score / .totalReview / .seo.seoDesc

Usage:  PYTHONUTF8=1 python build_pdp_metafields.py
"""
import sys
import csv
import json
import re
import html
import pathlib

import openpyxl

import halara_common as hc

LOG = hc.setup_logger("build_pdp_metafields")

PRODUCTS_SHEET = "Products"

BRAND_NAME = "Celeste L'Amour UltraSculpt"

# Fabric-technology tokens (search substring -> display). Brand line on the PDP
# becomes "Celeste L'Amour <technology>" derived from THIS product's title, so a
# SoftlyZero product reads "SoftlyZero(TM)", not "UltraSculpt". First match wins;
# order = most specific first. No match -> plain "Celeste L'Amour".
TECH_TOKENS = [
    ("ecocloudful", "EcoCloudful™"), ("cloudful", "Cloudful™"),
    ("ultrasculpt", "UltraSculpt™"), ("softlyzero", "SoftlyZero™"),
    ("breezeful", "Breezeful™"), ("spacertek", "SpacerTek™"),
    ("speedwave", "SpeedWave™"), ("patitoff", "Patitoff™"),
    ("cooltopia", "Cooltopia™"), ("oneform", "OneForm™"),
    ("seamless flow", "Seamless Flow"), ("daystretch", "DayStretch™"),
    ("halaramagic", "Magic™"), ("halara flex", "Flex"),
]


def brand_name_for(title):
    t = (title or "").lower()
    for key, disp in TECH_TOKENS:
        if key in t:
            return "Celeste L'Amour " + disp
    return "Celeste L'Amour"

# The 15 product slugs to transform (folder names under runs/main/data/raw/).
SLUGS = [
    "SoCinched-High-Waisted-Butt-Lifting-Tummy-Control-Side-Pocket-Shaping-Yoga-UltraSculpt-Bootcut-Leggings-10-771",
    "everyday-leggings-high-rise-full-length-side-pocket",
    "body-shaping-crossover-pocket-leggings-7-8",
    "SoCinched-High-Waisted-Tummy-Control-Side-Pocket-Shaping-Yoga-UltraSculpt-Slight-Flare-Leggings-10-642",
    "High-Waisted-Drawstring-Side-Pocket-Wide-Leg-Casual-Pants-10-602",
    "Halara-Flex-High-Waisted-Side-Zipper-Pocket-Work-Flare-Pants-10-566",
    "high-waisted-back-side-pocket-slight-flare-work-pants",
    "ecocloudful™-fabric-high-waisted-plicated-side-pocket-straight-leg-work-pants",
    "high-waisted-button-multiple-pockets-straight-leg-casual-pants",
    "high-waisted-plicated-side-pocket-wide-leg-solid-palazzo-waffle-casual-pants",
    "Softlyzero-Airy-High-Waisted-Multiple-Pockets-Cool-Touch-Yoga-Bermuda-Shorts-10-63",
    "SoCinched-High-Waisted-Butt-Lifting-Tummy-Control-Side-Pocket-Shaping-Workout-UltraSculpt-Biker-Shorts-5-10-573",
    "in-my-feels-waistband-pocket-2-in-1-shorts",
    "Softlyzero-Airy-Super-High-Waisted-2-in-1-Cool-Touch-Yoga-Shorts-7-with-Pockets-10-807",
    "super-high-waisted-back-pocket-2-in-1-side-pocket-yoga-shorts-longer-length",
]

# --------------------------------------------------------------------------- #
# Metafield column spec. (namespace, key, type)
# json / list.* cells are written as a JSON STRING via json.dumps.
# --------------------------------------------------------------------------- #
EXISTING_FIELDS = [
    ("custom", "pdp_brand_name", "single_line_text_field"),
    ("custom", "pdp_title_override", "single_line_text_field"),
    ("custom", "pdp_rating", "single_line_text_field"),
    ("custom", "pdp_review_count", "single_line_text_field"),
    ("custom", "pdp_fabric_title", "single_line_text_field"),
    ("custom", "pdp_fabric_description", "multi_line_text_field"),
    ("custom", "pdp_fabric_features", "json"),
    ("custom", "pdp_enable_size_chart", "boolean"),
    ("custom", "pdp_size_chart_title", "single_line_text_field"),
    ("custom", "pdp_size_chart_data", "json"),
    ("descriptors", "short_description", "multi_line_text_field"),
]

# NEW keys -> these (and only these) go into metafield_definitions.csv.
NEW_FIELDS = [
    ("custom", "pdp_swatch_hex_map", "json", "Swatch Hex Map"),
    ("custom", "pdp_highlight_cards", "json", "Highlight Cards"),
    ("custom", "pdp_fit_features_title", "single_line_text_field", "Fit Features Title"),
    ("custom", "pdp_feature_tags", "list.single_line_text_field", "Feature Tags"),
    ("custom", "pdp_materials_text", "multi_line_text_field", "Materials Text"),
    ("custom", "pdp_care_text", "multi_line_text_field", "Care Text"),
]

# Full ordered column spec used to build the sheet header + cells.
ALL_FIELDS = EXISTING_FIELDS + [(ns, k, t) for (ns, k, t, _n) in NEW_FIELDS]


# --------------------------------------------------------------------------- #
# Named-color table -- confident mappings ONLY.
#
# Halara color labels are mostly novel marketing names ("Dawn Brown",
# "Mood Indigo", ...). The product data carries no usable hex (skcColorRgb is
# always ""). Per spec we DO NOT invent hex for a label we can't map with
# confidence; such labels are left out of the map and logged to
# unmapped_colors.log.
#
# We only assert a hex when the label is (case-insensitively) a basic/standard
# color name whose appearance is unambiguous. Multi-word marketing names are
# deliberately NOT guessed.
# --------------------------------------------------------------------------- #
NAMED_COLORS = {
    "black": "#000000",
    "white": "#FFFFFF",
    "gray": "#808080",
    "grey": "#808080",
    "silver": "#C0C0C0",
    "red": "#FF0000",
    "green": "#008000",
    "blue": "#0000FF",
    "navy": "#000080",
    "yellow": "#FFFF00",
    "orange": "#FFA500",
    "purple": "#800080",
    "pink": "#FFC0CB",
    "brown": "#A52A2A",
    "beige": "#F5F5DC",
    "tan": "#D2B48C",
    "teal": "#008080",
    "maroon": "#800000",
    "olive": "#808000",
    "ivory": "#FFFFF0",
    "khaki": "#F0E68C",
    "coral": "#FF7F50",
    "gold": "#FFD700",
    "lavender": "#E6E6FA",
    "cream": "#FFFDD0",
    "charcoal": "#36454F",
    "burgundy": "#800020",
    "mint": "#98FF98",
    "turquoise": "#40E0D0",
    "indigo": "#4B0082",
}


def hex_for_label(label):
    """Return a confident hex for ``label`` or None.

    Confident = the label, normalized, is EXACTLY a known basic color name.
    We intentionally do not infer from a multi-word label (e.g. "Dawn Brown")
    because the marketing name is not the literal color.
    """
    if not label:
        return None
    norm = re.sub(r"[^a-z]+", "", label.lower())
    return NAMED_COLORS.get(norm)


# --------------------------------------------------------------------------- #
# Resolved swatch map (measured-first). Loaded once. Precedence handled by
# resolve_swatch_map.py upstream; here we just consume the resolved data file.
# Order of preference for the source-of-truth file:
#   1. runs/<run>/output/pdp/pdp_swatch_hex_map.json   (RESOLVED, measured-first)
#   2. config/pdp_swatch_hex_map_interpreted.json      (interpreted fallback)
#   3. NAMED_COLORS basics                             (last resort)
# --------------------------------------------------------------------------- #
_RESOLVED_SWATCH = None


def load_swatch_map():
    global _RESOLVED_SWATCH
    if _RESOLVED_SWATCH is not None:
        return _RESOLVED_SWATCH
    for path in (hc.OUTPUT / "pdp" / "pdp_swatch_hex_map.json",
                 hc.CONFIG / "pdp_swatch_hex_map_interpreted.json"):
        try:
            d = json.load(open(path, encoding="utf-8"))
            _RESOLVED_SWATCH = {k: v for k, v in d.items() if not k.startswith("_")}
            LOG.info("swatch map source: %s (%d entries)", path.name, len(_RESOLVED_SWATCH))
            return _RESOLVED_SWATCH

        except Exception:
            continue
    _RESOLVED_SWATCH = {}
    LOG.warning("no resolved/interpreted swatch map found; using NAMED_COLORS basics only")
    return _RESOLVED_SWATCH


# --------------------------------------------------------------------------- #
# Rebranding -- swap Halara / fabric-owner naming for Celeste, keep descriptors.
# --------------------------------------------------------------------------- #
_REBRAND_SUBS = [
    # Halara UltraSculpt(R) variants -> Celeste UltraSculpt
    (re.compile(r"Halara\s+UltraSculpt(™|®|\(R\)|\(TM\))?", re.I),
     "Celeste UltraSculpt"),
    # standalone brand word -> Celeste
    (re.compile(r"\bHalara\b", re.I), "Celeste"),
]


def rebrand(text):
    """Replace Halara/owner brand naming with Celeste; keep all descriptors.

    Also normalizes the stray replacement-character (U+FFFD) that the trademark
    glyph degrades to in some scraped strings, and collapses doubled spaces left
    after a substitution.
    """
    if not text:
        return text
    s = str(text)
    # The scrape sometimes stored U+FFFD where a (R)/(TM) trademark glyph was.
    s = s.replace("�", "")
    for pat, repl in _REBRAND_SUBS:
        s = pat.sub(repl, s)
    s = re.sub(r"[ \t]{2,}", " ", s)
    return s.strip()


# --------------------------------------------------------------------------- #
# HTML helpers (stdlib only; no BeautifulSoup).
# --------------------------------------------------------------------------- #
_TAG_RE = re.compile(r"<[^>]+>")


def strip_tags(fragment):
    """Strip all tags from an HTML fragment, unescape entities, collapse WS."""
    if not fragment:
        return ""
    text = _TAG_RE.sub(" ", fragment)
    text = html.unescape(text)
    text = text.replace("�", "")
    return re.sub(r"\s+", " ", text).strip()


def _list_items(html_block):
    """Return the inner text of each <li> in an HTML <ul>/<ol> block."""
    items = []
    for m in re.finditer(r"<li\b[^>]*>(.*?)</li>", html_block, re.I | re.S):
        txt = strip_tags(m.group(1))
        if txt:
            items.append(txt)
    return items


def parse_materials_care(content_html):
    """Parse the Materials/Care HTML into (materials_lines, care_lines).

    The markup is a sequence of <p>HEADING</p><ul>...<li>...</li>...</ul>
    pairs. We walk the fragment, track the most recent heading, and assign the
    <li> items of the following <ul> to that heading's bucket.
    """
    materials, care = [], []
    if not content_html:
        return materials, care
    # Tokenize into <p>...</p> headings and <ul>...</ul> lists, in order.
    bucket = None
    for m in re.finditer(r"<p\b[^>]*>(.*?)</p>|<ul\b[^>]*>(.*?)</ul>",
                         content_html, re.I | re.S):
        if m.group(1) is not None:  # heading
            heading = strip_tags(m.group(1)).lower()
            if "material" in heading:
                bucket = materials
            elif "care" in heading:
                bucket = care
            else:
                bucket = None
        else:  # list
            items = _list_items(m.group(0))
            if bucket is not None:
                bucket.extend(items)
    return materials, care


# --------------------------------------------------------------------------- #
# next_data accessors
# --------------------------------------------------------------------------- #
def load_product(slug):
    path = hc.RAW / slug / "next_data.json"
    data = hc.read_json(path)
    if data is None:
        raise FileNotFoundError(path)
    props = data["props"]["pageProps"]["dataResult"]["props"]
    basic = props.get("reqGoodsBasicInfo") or {}
    ext = props.get("goodsDetailExtendedInfo") or {}
    return basic, ext


# --------------------------------------------------------------------------- #
# Per-metafield value computation
# --------------------------------------------------------------------------- #
def compute_values(slug, basic, ext, unmapped_acc):
    """Return {(namespace, key): python_value} for one product.

    json/list values are kept as python objects here; serialization to a JSON
    string happens once, centrally, in serialize_cell().
    """
    feature = ext.get("feature") or {}
    fabric_series = ext.get("spuFabricSeries") or None
    mat_care = ext.get("spuMaterialFabricCareDesc") or {}
    highlights = (ext.get("productHighlights") or {}).get("data") or []
    colors = basic.get("colors") or []
    seo = basic.get("seo") or {}

    out = {}

    # --- brand name: derive the product's OWN fabric technology ------------- #
    # (was hardcoded "UltraSculpt" -> showed UltraSculpt on SoftlyZero products)
    out[("custom", "pdp_brand_name")] = brand_name_for(basic.get("title") or "")

    # --- rebranded title ---------------------------------------------------- #
    out[("custom", "pdp_title_override")] = rebrand(basic.get("title") or "")

    # --- rating / review count (as text) ------------------------------------ #
    out[("custom", "pdp_rating")] = _as_text(basic.get("score"))
    out[("custom", "pdp_review_count")] = _as_text(basic.get("totalReview"))

    # --- fabric title / description / features ------------------------------ #
    if fabric_series:
        out[("custom", "pdp_fabric_title")] = rebrand(
            fabric_series.get("fabricSeriesDesc") or "")
        out[("custom", "pdp_fabric_description")] = rebrand(
            fabric_series.get("fabricIntroduction") or "")
        feats = []
        for f in fabric_series.get("fabricFeatureList") or []:
            feats.append({
                "icon": f.get("icon") or "",
                "text": rebrand(f.get("fabricFeatureDesc") or ""),
            })
        out[("custom", "pdp_fabric_features")] = feats
    else:
        # No branded fabric series for this product. Leave the fabric STORY
        # fields BLANK so Section A's fabric region falls back to its static
        # heading + short description. The Materials/Care content belongs in the
        # accordion (pdp_materials_text/pdp_care_text) -- NOT the fabric story,
        # which is why "Fabric & Care" + wash instructions were appearing here.
        out[("custom", "pdp_fabric_title")] = ""
        out[("custom", "pdp_fabric_description")] = ""
        out[("custom", "pdp_fabric_features")] = []

    # --- size chart --------------------------------------------------------- #
    out[("custom", "pdp_enable_size_chart")] = True
    out[("custom", "pdp_size_chart_title")] = "Size Chart"
    out[("custom", "pdp_size_chart_data")] = _size_chart_rows(colors)

    # --- short description (descriptors namespace) -------------------------- #
    out[("descriptors", "short_description")] = rebrand(seo.get("seoDesc") or "")

    # --- swatch hex map (measured-first via resolve_swatch_map.py) ---------- #
    # Per product, the cell is the subset of the RESOLVED map for this product's
    # colors. Labels absent from the resolved map are omitted (Liquid `case`
    # fallback handles them) and recorded for the review queue / unmapped log.
    resolved = load_swatch_map()
    hex_map = {}
    for c in colors:
        label = c.get("label")
        if not label:
            continue
        hx = resolved.get(label) or hex_for_label(label)
        if hx:
            hex_map[label] = hx
        else:
            unmapped_acc.add(label)
    out[("custom", "pdp_swatch_hex_map")] = hex_map

    # --- NEW: highlight cards ----------------------------------------------- #
    cards = []
    for h in highlights:
        desc = h.get("desc")
        if isinstance(desc, list):
            desc_text = " ".join(str(x) for x in desc if x)
        else:
            desc_text = str(desc) if desc else ""
        cards.append({
            "image": h.get("pcImg") or "",
            "title": rebrand(h.get("title") or ""),
            "description": rebrand(desc_text),
        })
    # When Halara gives no highlight cards (true for ~1/3 of products, e.g.
    # several shorts) we intentionally emit an EMPTY list. The PDP block's
    # Liquid fallback then renders the product's OWN Shopify media (image-only,
    # no overlay) -- preferable to hotlinking Halara CDN gallery URLs here and
    # robust to Halara URL rotation. Never falls back to the static leggings
    # cards (operator decision 2026-06-01).
    out[("custom", "pdp_highlight_cards")] = cards

    # --- NEW: fit features title + tags ------------------------------------- #
    out[("custom", "pdp_fit_features_title")] = feature.get("title") or ""
    tags = []
    for t in feature.get("tags") or []:
        if t and t not in tags:
            tags.append(t)
    out[("custom", "pdp_feature_tags")] = tags

    # --- NEW: materials / care text ----------------------------------------- #
    materials, care = parse_materials_care(mat_care.get("content") or "")
    out[("custom", "pdp_materials_text")] = "\n".join(materials)
    out[("custom", "pdp_care_text")] = "\n".join(care)

    return out


def _as_text(v):
    if v is None:
        return ""
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v)


def _size_chart_rows(colors):
    """Flatten colors[].productSkuList[] into size-chart rows, deduped by
    sizeName, order preserved (first occurrence wins)."""
    rows = []
    seen = set()
    for c in colors:
        for sk in c.get("productSkuList") or []:
            size = sk.get("sizeName")
            if not size or size in seen:
                continue
            seen.add(size)
            rows.append({
                "size": size,
                "us": sk.get("ussize") or "",
                "uk": sk.get("uksize") or "",
                "eu": sk.get("eusize") or "",
                "au": sk.get("ausize") or "",
            })
    return rows


# --------------------------------------------------------------------------- #
# Matrixify serialization
# --------------------------------------------------------------------------- #
def metafield_header(namespace, key, mtype):
    return "Metafield: %s.%s [%s]" % (namespace, key, mtype)


def serialize_cell(mtype, value):
    """Serialize a python value for a Matrixify metafield cell.

    json / list.* -> JSON STRING (json.dumps, ensure_ascii=False).
    boolean       -> "true"/"false".
    everything    -> str().
    """
    if mtype == "json" or mtype.startswith("list."):
        if isinstance(value, str):
            return value
        return json.dumps(value, ensure_ascii=False)
    if mtype == "boolean":
        return "true" if value else "false"
    return "" if value is None else str(value)


# --------------------------------------------------------------------------- #
# Handle resolution
# --------------------------------------------------------------------------- #
def load_handle_index():
    """slug -> new_handle from halara_index.csv (legacy default name)."""
    idx_path = hc.OUTPUT / "halara_index.csv"
    mapping = {}
    if not idx_path.exists():
        LOG.warning("halara_index.csv not found at %s; using fallback handles", idx_path)
        return mapping
    with idx_path.open("r", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            slug = row.get("slug")
            nh = row.get("new_handle")
            if slug and nh:
                mapping[slug] = nh
    return mapping


def resolve_handle(slug, handle_index):
    return handle_index.get(slug) or ("celeste-" + hc.slugify(slug))


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #
def main(argv):
    outdir = hc.OUTPUT / "pdp"
    outdir.mkdir(parents=True, exist_ok=True)

    handle_index = load_handle_index()

    # Build header row.
    headers = ["Handle"] + [metafield_header(ns, k, t) for (ns, k, t) in ALL_FIELDS]

    wb = openpyxl.Workbook(write_only=True)
    ws = wb.create_sheet(PRODUCTS_SHEET)
    ws.append(headers)

    unmapped = set()
    per_product = []
    processed = 0

    for slug in SLUGS:
        try:
            basic, ext = load_product(slug)
        except FileNotFoundError as e:
            LOG.error("slug %s: next_data.json missing (%s); skipping", slug, e)
            continue

        handle = resolve_handle(slug, handle_index)
        values = compute_values(slug, basic, ext, unmapped)

        row = [handle]
        for (ns, key, mtype) in ALL_FIELDS:
            row.append(serialize_cell(mtype, values.get((ns, key))))
        ws.append(row)
        processed += 1

        # Per-product provenance for the structured result.
        fabric_src = "spuFabricSeries" if (ext.get("spuFabricSeries")) else \
            "spuMaterialFabricCareDesc"
        per_product.append({
            "slug": slug,
            "handle": handle,
            "feature_tags": len(values[("custom", "pdp_feature_tags")]),
            "highlight_cards": len(values[("custom", "pdp_highlight_cards")]),
            "fabric_source": fabric_src,
            "sizes": len(values[("custom", "pdp_size_chart_data")]),
            "materials_lines": len(
                [l for l in values[("custom", "pdp_materials_text")].split("\n") if l]),
            "care_lines": len(
                [l for l in values[("custom", "pdp_care_text")].split("\n") if l]),
        })
        LOG.info("ok %s -> %s (tags=%d cards=%d sizes=%d fabric=%s)",
                 slug, handle, per_product[-1]["feature_tags"],
                 per_product[-1]["highlight_cards"], per_product[-1]["sizes"],
                 fabric_src)

    xlsx_path = outdir / "pdp-metafields-import.xlsx"
    wb.save(xlsx_path)

    # metafield_definitions.csv -- ONLY the 6 NEW keys.
    defs_path = outdir / "metafield_definitions.csv"
    with defs_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["name", "namespace", "key", "type", "owner"])
        for (ns, key, mtype, name) in NEW_FIELDS:
            w.writerow([name, ns, key, mtype, "PRODUCT"])

    # unmapped_colors.log -- one deduped label per line (sorted for determinism).
    unmapped_path = outdir / "unmapped_colors.log"
    with unmapped_path.open("w", encoding="utf-8", newline="") as fh:
        for label in sorted(unmapped):
            fh.write(label + "\n")

    # Console summary.
    print("\n===== PDP METAFIELDS SUMMARY =====")
    print("Products processed : %d / %d" % (processed, len(SLUGS)))
    print("Metafield columns  : %d" % len(ALL_FIELDS))
    print("Unmapped colors    : %d" % len(unmapped))
    print("Sheet              : %s" % xlsx_path)
    print("Definitions        : %s" % defs_path)
    print("Unmapped log       : %s" % unmapped_path)

    return {
        "script_path": str(pathlib.Path(__file__).resolve()),
        "sheet_path": str(xlsx_path),
        "defs_path": str(defs_path),
        "unmapped_log_path": str(unmapped_path),
        "products_processed": processed,
        "per_product": per_product,
        "unmapped_colors": sorted(unmapped),
    }


if __name__ == "__main__":
    result = main(sys.argv[1:])
    # Emit a machine-readable result line for the orchestrator/debugging.
    print("\nRESULT_JSON " + json.dumps(result, ensure_ascii=False))
    sys.exit(0)
