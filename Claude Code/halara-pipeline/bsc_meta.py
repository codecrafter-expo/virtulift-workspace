# -*- coding: utf-8 -*-
"""Populate every PDP metafield for the Best Seller Clone product set.

Two sources are merged, because Halara splits them:
  * _bsc_halara.json ["ext"]  - the PDP copy blocks (fabric story, highlights,
    fit tags, materials/care, AI summary) lifted from goodsDetailExtendedInfo.
  * runs/<run>/data/halara-products.json - the older scrape, which still has
    community points, designed-for items and care lists that the new payload
    does not expose.

It also writes the LINK-TILE metafields. Halara's picker shows other Lengths,
Warmth levels and Plus sizes as tiles that navigate to a different product;
those are stored here as {label, handle, sold_out} lists pointing at the
sibling's handle in THIS store, so the theme can render them as real tiles
without inventing variants.

Every shopper-visible string has the Halara wordmark stripped. Image and icon
URLs are assets, never copy, so they are left untouched.

  python bsc_meta.py defs      # create the new metafield definitions
  python bsc_meta.py plan      # show what would be written for one/all
  python bsc_meta.py push [--limit N] [--only <substr>]
"""
from __future__ import annotations

import json
import re
import sys
import pathlib
import html as htmllib

import bsc_option_policy as OPT
import halara_common as hc
import upload_shopify_draft as U
from bsc_build import handle_for, clean_title, load_state, DATA

OLD = hc.read_json(hc.HALARA_PRODUCTS, {})
OLD_LOW = {k.lower(): k for k in OLD}

_SWATCH_FILE = pathlib.Path("config/pdp_swatch_hex_map_interpreted.json")
INTERPRETED = {
    k: v for k, v in (json.loads(_SWATCH_FILE.read_text(encoding="utf-8"))
                      if _SWATCH_FILE.exists() else {}).items()
    if not k.startswith("_") and isinstance(v, str) and v.startswith("#")
}

NAMED_COLORS = {
    "black": "#000000", "white": "#FFFFFF", "gray": "#808080", "grey": "#808080",
    "silver": "#C0C0C0", "red": "#FF0000", "green": "#008000", "blue": "#0000FF",
    "navy": "#000080", "yellow": "#FFFF00", "orange": "#FFA500", "purple": "#800080",
    "pink": "#FFC0CB", "brown": "#A52A2A", "beige": "#F5F5DC", "tan": "#D2B48C",
    "teal": "#008080", "maroon": "#800000", "olive": "#808000", "ivory": "#FFFFF0",
    "khaki": "#F0E68C", "coral": "#FF7F50", "gold": "#FFD700", "lavender": "#E6E6FA",
    "cream": "#FFFDD0", "charcoal": "#36454F", "burgundy": "#800020", "mint": "#98FF98",
    "turquoise": "#40E0D0", "indigo": "#4B0082",
}

# New keys this build introduces. Everything else already exists on the store.
NEW_DEFS = [
    ("custom", "pdp_length_links", "json", "PDP Length Links"),
    ("custom", "pdp_warmth_links", "json", "PDP Warmth Links"),
    ("custom", "pdp_plus_size_links", "json", "PDP Plus Size Links"),
    ("custom", "pdp_us_size_map", "json", "PDP US Size Map"),
    ("custom", "pdp_size_axis_name", "single_line_text_field", "PDP Size Axis Name"),
    ("custom", "pdp_model_note", "single_line_text_field", "PDP Model Note"),
    ("custom", "pdp_ai_summary", "multi_line_text_field", "PDP AI Summary"),
    ("custom", "pdp_series_blocks", "json", "PDP Series Blocks"),
    ("custom", "pdp_source_slug", "single_line_text_field", "PDP Source Slug"),
    ("custom", "pdp_size_order", "json", "PDP Size Order"),
    ("custom", "pdp_axis_order", "json", "PDP Axis Order"),
]


# ---------------------------------------------------------------- text helpers
def debrand(s):
    """Strip the Halara wordmark from copy. URLs are assets - never touched."""
    if not isinstance(s, str) or not s:
        return s
    if re.match(r"^https?://", s.strip()):
        return s
    out = re.sub(r"\bHalaraMagic\b", "Celeste", s, flags=re.I)
    out = re.sub(r"\bHalara\s*", "", out)
    out = re.sub(r"[ \t]{2,}", " ", out)
    return out.strip(" -–—")


def strip_html(frag):
    if not frag:
        return ""
    t = re.sub(r"<br\s*/?>", "\n", frag, flags=re.I)
    t = re.sub(r"</(p|li|div|ul)>", "\n", t, flags=re.I)
    t = re.sub(r"<[^>]+>", "", t)
    t = htmllib.unescape(t)
    t = re.sub(r"[ \t]+", " ", t)
    return "\n".join(l.strip() for l in t.splitlines() if l.strip())


def split_materials_care(html_frag):
    """`Fabric & Care` is one HTML blob with a Materials list then a Care list."""
    txt = strip_html(html_frag)
    if not txt:
        return "", ""
    low = txt.lower()
    ci = low.find("care")
    mi = low.find("materials")
    if mi >= 0 and ci > mi:
        mats = txt[mi + len("materials"):ci]
        care = txt[ci + len("care"):]
    elif ci >= 0:
        mats, care = txt[:ci], txt[ci + len("care"):]
    else:
        mats, care = txt, ""
    return mats.strip(), care.strip()


def brand_line(title):
    """Celeste L'Amour <sub-brand>, mirroring the existing pdp_brand_name."""
    t = title or ""
    for mark in ("UltraSculpt™", "Flex™", "SoftlyZero™", "Breezeful™", "Cloudful™"):
        if mark.lower() in t.lower():
            return f"Celeste L'Amour {mark}"
    return "Celeste L'Amour"


def old_rec(slug):
    return OLD.get(OLD_LOW.get(slug.lower(), ""), {}) or {}


# --- family inheritance -------------------------------------------------------
# Halara publishes the fabric story and product highlights on the PARENT SPU and
# leaves the Capri / Warmth / Plus Size siblings without them. A sibling that
# renders with no fabric block looks broken next to its parent, and it is the
# same garment in a different length, so inherit those blocks rather than
# shipping an empty PDP. Only ever fills a gap - never overwrites real data.
INHERITABLE = ("fabric_title", "fabric_description", "fabric_features",
               "highlights", "highlights_title", "series_title", "series_blocks")

_PARENT: dict[str, str] = {}


def build_parent_index(data):
    """child slug -> parent slug, from the parent's own family link lists."""
    import urllib.parse
    if _PARENT:
        return _PARENT
    for slug, rec in data.items():
        rows = []
        for items in (rec.get("families") or {}).values():
            rows += items or []
        rows += rec.get("plus_size_links") or []
        for it in rows:
            h = it.get("handle")
            if not h or it.get("current"):
                continue
            child = urllib.parse.unquote(h)
            # richest parent wins when several families point at the same child
            cur = _PARENT.get(child)
            if not cur or len((data.get(slug, {}).get("ext") or {}).get("highlights") or []) > \
                          len((data.get(cur, {}).get("ext") or {}).get("highlights") or []):
                _PARENT[child] = slug
    return _PARENT


def inherited_ext(slug, rec, data):
    """rec['ext'] with any missing inheritable block filled from the parent."""
    ext = dict(rec.get("ext") or {})
    parent = build_parent_index(data).get(slug)
    seen = set()
    while parent and parent not in seen and any(not ext.get(k) for k in INHERITABLE):
        seen.add(parent)
        pext = (data.get(parent) or {}).get("ext") or {}
        for k in INHERITABLE:
            if not ext.get(k) and pext.get(k):
                ext[k] = pext[k]
                ext.setdefault("_inherited", []).append(k)
        parent = build_parent_index(data).get(parent)
    return ext


def link_rows(items, known):
    """{label, handle, sold_out} with handles remapped into THIS store."""
    out, seen = [], set()
    for it in items or []:
        h = it.get("handle")
        lab = it.get("label")
        if not h or not lab or it.get("current"):
            continue
        key = (lab, h)
        if key in seen:
            continue
        seen.add(key)
        target = handle_for(h)
        out.append({
            "label": debrand(lab),
            "handle": target,
            "sold_out": bool(it.get("sold_out")),
            "exists": target in known,
        })
    return out


# ---------------------------------------------------------------- value builder
def values_for(slug, rec, known_handles, data=None):
    ext = inherited_ext(slug, rec, data) if data else (rec.get("ext") or {})
    old = old_rec(slug)
    title = clean_title(rec.get("title") or "")

    from bsc_build import product_payload
    _pp = product_payload(rec)
    _picker = {"sizes": next((o["values"] for o in _pp["options"] if o["name"] == "Size"), []),
               "axis": next((o["values"] for o in _pp["options"]
                             if o["name"] not in ("Color", "Size")), [])}

    mats, care = split_materials_care(ext.get("materials_care_html"))

    highlights = []
    for hcard in ext.get("highlights") or []:
        highlights.append({
            "title": debrand(hcard.get("title")),
            "desc": [debrand(d) for d in (hcard.get("desc") or [])],
            "image": hcard.get("pcImg") or hcard.get("h5Img"),
        })

    fabric_features = [
        {"icon": f.get("icon"), "text": debrand(f.get("text"))}
        for f in (ext.get("fabric_features") or []) if f.get("text")
    ]

    series = [
        {"title": debrand(b.get("title")), "desc": [debrand(d) for d in (b.get("desc") or [])]}
        for b in (ext.get("series_blocks") or [])
    ]

    # Hex comes from the run's already-resolved map first, then the conservative
    # basic-colour table. A label we cannot map confidently is LEFT OUT on
    # purpose (same policy as build_pdp_metafields.py) so the theme falls back to
    # the colour's own thumbnail rather than showing an invented swatch.
    swatch = {}
    for c in rec.get("colors") or []:
        n = (c.get("name") or "").strip()
        if not n:
            continue
        hexv = INTERPRETED.get(n) or NAMED_COLORS.get(n.lower())
        if hexv:
            swatch[n] = hexv

    fams = rec.get("families") or {}
    # Curated products deliberately show fewer sibling tiles than Halara - see bsc_option_policy.
    # Filtering here, at the source, means every consumer of values_for() sees the curated truth.
    _handle = handle_for(slug)
    length_links = OPT.curate(_handle, "length", link_rows(fams.get("Length"), known_handles))
    warmth_links = OPT.curate(_handle, "warmth", link_rows(fams.get("Warmth"), known_handles))
    plus_links = link_rows(rec.get("plus_size_links"), known_handles)

    tags = [debrand(t) for t in (ext.get("feature_tags") or old.get("feature_tags") or []) if t]
    care_list = old.get("care_instruction") or ([l for l in care.splitlines() if l] if care else [])
    community = old.get("community_points") or []
    designed = old.get("designed_for_items") or []

    v = {
        ("custom", "pdp_source_slug", "single_line_text_field"): slug,
        ("custom", "pdp_brand_name", "single_line_text_field"): brand_line(title),
        ("custom", "pdp_title_override", "single_line_text_field"): title,
        ("custom", "pdp_rating", "number_decimal"): (str(rec.get("rating")) if rec.get("rating") else None),
        ("custom", "pdp_review_count", "number_integer"): (str(rec.get("review_count")) if rec.get("review_count") else None),

        ("custom", "pdp_fabric_title", "single_line_text_field"): debrand(ext.get("fabric_title")),
        ("custom", "pdp_fabric_description", "multi_line_text_field"): debrand(ext.get("fabric_description")),
        ("custom", "pdp_fabric_features", "json"): fabric_features or None,
        ("custom", "pdp_highlight_cards", "json"): highlights or None,
        ("custom", "pdp_series_blocks", "json"): series or None,

        ("custom", "pdp_fit_features_title", "single_line_text_field"): debrand(ext.get("fit_features_title")) or "Fit & Features",
        ("custom", "pdp_feature_tags", "list.single_line_text_field"): tags or None,
        ("custom", "pdp_materials_text", "multi_line_text_field"): mats or None,
        ("custom", "pdp_care_text", "multi_line_text_field"): care or None,
        ("custom", "care_instruction", "list.single_line_text_field"): care_list or None,

        ("custom", "pdp_community_title", "single_line_text_field"): debrand(old.get("community_title")) or None,
        ("custom", "pdp_community_points", "list.single_line_text_field"): [debrand(x) for x in community] or None,
        ("custom", "pdp_designed_for_title", "single_line_text_field"): debrand(old.get("designed_for_title")) or None,
        ("custom", "pdp_designed_for_items", "list.single_line_text_field"): [debrand(x) for x in designed] or None,

        ("descriptors", "short_description", "multi_line_text_field"):
            debrand(ext.get("ai_summary") or old.get("short_description")) or None,
        ("custom", "pdp_ai_summary", "multi_line_text_field"): debrand(ext.get("ai_summary")) or None,

        ("custom", "pdp_swatch_hex_map", "json"): swatch or None,
        ("custom", "pdp_us_size_map", "json"): rec.get("us_size_map") or None,
        ("custom", "pdp_size_axis_name", "single_line_text_field"): rec.get("axis_name"),
        # Shopify derives an option's value order from first-encounter across the
        # variant list, so on a SPARSE matrix a size that only exists on later
        # colours (XXS here) cannot be forced to the front. The picker renders
        # from these explicit lists instead of product.options order.
        ("custom", "pdp_size_order", "json"): _picker["sizes"] or None,
        ("custom", "pdp_axis_order", "json"): _picker["axis"] or None,

        ("custom", "pdp_length_links", "json"): length_links,
        ("custom", "pdp_warmth_links", "json"): warmth_links,
        ("custom", "pdp_plus_size_links", "json"): plus_links or None,

        ("custom", "pdp_enable_size_chart", "boolean"): "true",
        ("custom", "pdp_size_chart_title", "single_line_text_field"): "Size Chart",
    }
    # An empty value normally means "nothing to say, write nothing". For a SUPPRESSED family it
    # means the opposite - write [] and wipe what is there - so those keys are exempt from the strip.
    _force = {("custom", key, "json")
              for fam, key in (("length", "pdp_length_links"), ("warmth", "pdp_warmth_links"))
              if OPT.is_curated(_handle, fam)}
    return {k: val for k, val in v.items()
            if k in _force or val not in (None, "", [], {})}


def serialise(mtype, value):
    if mtype == "json" or mtype.startswith("list."):
        return json.dumps(value, ensure_ascii=False)
    return str(value)


# ---------------------------------------------------------------- commands
DEF_CREATE = """mutation($d:MetafieldDefinitionInput!){metafieldDefinitionCreate(definition:$d){
  createdDefinition{id key} userErrors{field message code}}}"""

MSET = """mutation($m:[MetafieldsSetInput!]!){metafieldsSet(metafields:$m){
  metafields{key namespace} userErrors{field message}}}"""


def shop():
    s, t = hc.require_env("SHOPIFY_SHOP", "SHOPIFY_ADMIN_TOKEN")
    return U.Shopify(s, t, U.API_VERSION)


def cmd_defs(argv):
    sp = shop()
    for ns, key, typ, name in NEW_DEFS:
        r = sp.call(DEF_CREATE, {"d": {"namespace": ns, "key": key, "name": name,
                                       "type": typ, "ownerType": "PRODUCT"}})
        ue = r["metafieldDefinitionCreate"]["userErrors"]
        if ue and any(e.get("code") == "TAKEN" for e in ue):
            print(f"  exists  {ns}.{key}")
        elif ue:
            print(f"  ERROR   {ns}.{key}: {ue}")
        else:
            print(f"  created {ns}.{key}  [{typ}]")


def _load():
    data = json.loads(pathlib.Path(DATA).read_text(encoding="utf-8"))
    st = load_state()
    known = {h for h, row in st.items() if row.get("product_id")}
    return data, st, known


def cmd_plan(argv):
    only = argv[0] if argv else ""
    data, st, known = _load()
    for slug, rec in data.items():
        if only and only.lower() not in slug.lower():
            continue
        vals = values_for(slug, rec, known, data)
        print(f"\n=== {handle_for(slug)}   ({len(vals)} metafields)")
        for (ns, k, t), v in vals.items():
            s = serialise(t, v)
            print(f"   {ns}.{k:28s} [{t[:22]:24s}] {s[:96]}")
        if only:
            break


def cmd_push(argv):
    limit = int(argv[argv.index("--limit") + 1]) if "--limit" in argv else 0
    only = argv[argv.index("--only") + 1] if "--only" in argv else ""
    data, st, known = _load()
    sp = shop()
    n = 0
    for slug, rec in data.items():
        if only and only.lower() not in slug.lower():
            continue
        h = handle_for(slug)
        row = st.get(h)
        if not row or not row.get("product_id") or row.get("meta_done"):
            continue
        if limit and n >= limit:
            break
        n += 1
        pid = row["product_id"]
        vals = values_for(slug, rec, known, data)
        payload = [{"ownerId": pid, "namespace": ns, "key": k, "type": t,
                    "value": serialise(t, v)} for (ns, k, t), v in vals.items()]
        wrote, errs = 0, []
        for i in range(0, len(payload), 25):
            try:
                r = sp.call(MSET, {"m": payload[i:i + 25]})
                ue = r["metafieldsSet"]["userErrors"]
                if ue:
                    errs.extend(ue[:3])
                wrote += len(r["metafieldsSet"]["metafields"])
            except Exception as e:
                errs.append(str(e)[:200])
        row["meta_written"] = wrote
        row["meta_expected"] = len(payload)
        row["meta_done"] = wrote >= len(payload)
        if errs:
            row["meta_errors"] = errs[:4]
        print(f"[{n}] {h[:56]:58s} metafields {wrote}/{len(payload)}" + (f"  ERR {errs[:1]}" if errs else ""))
        from bsc_build import save_state
        save_state(st)
    print("metafield pass complete")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "plan"
    {"defs": cmd_defs, "plan": cmd_plan, "push": cmd_push}[cmd](sys.argv[2:])
