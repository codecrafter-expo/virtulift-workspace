# -*- coding: utf-8 -*-
"""Build the Best Seller Clone product set in Shopify from _bsc_halara.json.

WHAT THIS BUILDS
  One Shopify product per Halara SPU, with the THREE real variant axes:
      Color  x  (Size Type | Length)  x  Size
  Variants are created sparsely, straight from Halara's own SKU list, so we
  never invent a combination Halara does not actually sell.

WHAT THIS DOES NOT BUILD AS VARIANTS
  Halara's picker also shows tiles for other Lengths (Capri, Pedal Pusher,
  3/5/7/9 inches), Warmth levels and Plus sizes. Those are SEPARATE PRODUCTS on
  Halara - the tile navigates. They are recorded in metafields as link tiles
  pointing at the sibling product's handle in THIS store.

ISOLATION
  Everything lands in its own handle namespace (HANDLE_PREFIX) as DRAFT, so no
  existing product, collection or live template is touched.

  python bsc_build.py plan               # dry run, no writes
  python bsc_build.py build [--limit N] [--only <slug-substr>]
  python bsc_build.py media  [--limit N] # attach images (separate, resumable)
  python bsc_build.py meta   [--limit N] # attach metafields
  python bsc_build.py verify
"""
from __future__ import annotations

import json
import sys
import re
import pathlib
import urllib.parse
import time

import halara_common as hc
import upload_shopify_draft as U

DATA = pathlib.Path("_bsc_halara.json")
STATE = pathlib.Path("_bsc_state.json")
OLD = None  # lazily loaded legacy scrape (PDP copy for metafields)

HANDLE_PREFIX = "hl"
VENDOR = "Celeste L'Amour"
TEMPLATE_SUFFIX = "buy-2-get-1-free"
IMAGES_PER_COLOR = 8          # matches the density of the existing reference PDP
VARIANT_BATCH = 250           # Shopify bulk limit

FIT_WORDS = {"extra petite", "petite", "regular", "tall", "extra tall", "ultra tall"}

# Halara renders these in a fixed order. Insertion order off the scrape is the
# order colours happen to appear, which puts XXS after XL and Ultra Tall first -
# correct data, nonsense picker. Sort to the brand's own sequence.
SIZE_ORDER = ["XXXS", "XXS", "XS", "S", "M", "L", "XL", "XXL", "XXXL",
              "1X", "2X", "3X", "4X", "5X", "One Size"]
FIT_ORDER = ["Extra Petite", "Petite", "Regular", "Tall", "Extra Tall", "Ultra Tall"]
LENGTH_ORDER = ["3 inches", "5 inches", "7 inches", "9 inches", "Capri",
                "Pedal Pusher", "7/8 Length", "Full Length"]


def _rank(seq: list[str]):
    idx = {v.lower(): i for i, v in enumerate(seq)}
    return lambda v: (idx.get((v or "").strip().lower(), len(seq)), (v or "").lower())


def order_sizes(vals):
    return sorted(vals, key=_rank(SIZE_ORDER))


def order_axis(vals, axis_name):
    return sorted(vals, key=_rank(FIT_ORDER if axis_name == "Size Type" else LENGTH_ORDER))


# --------------------------------------------------------------------------- naming
def clean_title(t: str) -> str:
    """Drop the Halara wordmark, keep the rest of the name exactly as it was."""
    if not t:
        return t
    s = re.sub(r"\bHalara\s*", "", t)          # "Halara Flex(TM) ..." -> "Flex(TM) ..."
    s = re.sub(r"\bHalaraMagic\b", "", s, flags=re.I)
    s = re.sub(r"\s{2,}", " ", s).strip()
    s = re.sub(r"^[\s\-–—]+", "", s)
    return s


def handle_for(slug: str) -> str:
    return f"{HANDLE_PREFIX}-{hc.slugify(urllib.parse.unquote(slug))}"[:255]


def slugpart(s: str) -> str:
    return hc.slugify(s or "")


# --------------------------------------------------------------------------- state
def load_state() -> dict:
    return json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {}


def save_state(st: dict) -> None:
    STATE.write_text(json.dumps(st, indent=1, ensure_ascii=False), encoding="utf-8")


def shop():
    s, t = hc.require_env("SHOPIFY_SHOP", "SHOPIFY_ADMIN_TOKEN")
    return U.Shopify(s, t, U.API_VERSION)


# --------------------------------------------------------------------------- shaping
def axis_values(rec: dict) -> list[str]:
    return [v for v in (rec.get("own_lengths") or []) if v]


def has_axis(rec: dict) -> bool:
    """Some SPUs (mostly Plus Size) ship no sizeGroup at all - they are plain
    Colour x Size. Requiring the middle axis there drops every SKU and yields an
    option-less product, so detect it and fall back to two options."""
    return bool([v for v in (rec.get("own_lengths") or []) if v])


def real_variants(rec: dict) -> list[dict]:
    """Sparse variant list, straight off Halara's per-colour SKU list."""
    out, seen = [], set()
    axis = rec.get("axis_name") or "Length"
    two_option = not has_axis(rec)
    for c in rec.get("colors") or []:
        cname = (c.get("name") or "").strip()
        if not cname:
            continue
        for s in c.get("skus") or []:
            size = s.get("size")
            length = s.get("length")
            if not size:
                continue
            if two_option:
                length = None
            elif not length:
                continue
            key = (cname, length, size)
            if key in seen:
                continue
            seen.add(key)
            out.append({
                "color": cname,
                "axis": length,
                "size": size,
                "axis_name": axis,
                "price": s.get("price") or rec.get("price"),
                "compare_at": s.get("line_price") or rec.get("line_price"),
                "sold_out": s.get("sold_out"),
                "halara_code": s.get("code"),
                "us_size": s.get("us_size"),
            })
    return out


def _money(v) -> str | None:
    if v is None:
        return None
    m = re.search(r"[\d.]+", str(v))
    return m.group(0) if m else None


def product_payload(rec: dict) -> dict:
    vs = real_variants(rec)
    colors = []
    for c in rec.get("colors") or []:
        n = (c.get("name") or "").strip()
        if n and n not in colors:
            colors.append(n)
    axis = rec.get("axis_name") or "Length"
    axis_vals = [a for a in axis_values(rec)]
    sizes = [s for s in (rec.get("own_sizes") or []) if s]

    # keep only option values that some real variant uses
    used_c = {v["color"] for v in vs}
    used_a = {v["axis"] for v in vs}
    used_s = {v["size"] for v in vs}
    colors = [c for c in colors if c in used_c]           # keep Halara's colour order
    axis_vals = order_axis([a for a in axis_vals if a in used_a], axis)
    sizes = order_sizes([s for s in sizes if s in used_s])

    opts = [{"name": "Color", "values": colors}]
    if has_axis(rec):
        opts.append({"name": axis, "values": axis_vals})
    opts.append({"name": "Size", "values": sizes})

    # Shopify derives an option's value ORDER from the order variants first
    # reference each value, so the variant list must be emitted in the same
    # canonical order the options declare - otherwise the picker comes out
    # scrambled even though productCreate was given the right sequence.
    ci = {c: i for i, c in enumerate(colors)}
    ai = {a: i for i, a in enumerate(axis_vals)}
    si = {x: i for i, x in enumerate(sizes)}
    vs.sort(key=lambda v: (ci.get(v["color"], 9999),
                           ai.get(v.get("axis"), 9999),
                           si.get(v["size"], 9999)))

    return {
        "slug": rec["slug"],
        "handle": handle_for(rec["slug"]),
        "title": clean_title(rec.get("title") or ""),
        "axis_name": axis,
        "has_axis": has_axis(rec),
        "options": opts,
        "variants": vs,
        "price": _money(rec.get("price")),
        "compare_at": _money(rec.get("line_price")),
        "rating": rec.get("rating"),
        "review_count": rec.get("review_count"),
    }


# --------------------------------------------------------------------------- plan
def cmd_plan(argv):
    data = json.loads(DATA.read_text(encoding="utf-8"))
    tot_v = tot_i = 0
    print(f"{'HANDLE':<58}{'C':>3}{'A':>3}{'S':>3}{'VARIANTS':>10}{'IMGS':>6}  TITLE")
    print("-" * 150)
    for slug, rec in data.items():
        p = product_payload(rec)
        imgs = sum(min(len(c.get("images") or []), IMAGES_PER_COLOR)
                   for c in rec.get("colors") or [])
        tot_v += len(p["variants"])
        tot_i += imgs
        o = p["options"]
        print(f"{p['handle'][:56]:<58}{len(o[0]['values']):>3}{len(o[1]['values']):>3}"
              f"{len(o[2]['values']):>3}{len(p['variants']):>10}{imgs:>6}  {p['title'][:52]}")
    print("-" * 150)
    print(f"{len(data)} products   {tot_v} variants   ~{tot_i} images")
    over = [(handle_for(s), len(product_payload(r)['variants']))
            for s, r in data.items() if len(product_payload(r)['variants']) > 2048]
    print("OVER 2048-VARIANT CEILING:", over or "none")
    dupes = {}
    for s in data:
        dupes.setdefault(handle_for(s), []).append(s)
    col = {k: v for k, v in dupes.items() if len(v) > 1}
    print("HANDLE COLLISIONS:", col or "none")


# --------------------------------------------------------------------------- build
P_CREATE = """mutation($p:ProductCreateInput!){productCreate(product:$p){
  product{id handle} userErrors{field message}}}"""

V_BULK = """mutation($id:ID!,$v:[ProductVariantsBulkInput!]!){
  productVariantsBulkCreate(productId:$id,variants:$v,strategy:REMOVE_STANDALONE_VARIANT){
    productVariants{id title} userErrors{field message}}}"""

BY_HANDLE = """query($q:String!){products(first:1,query:$q){edges{node{id handle
  variantsCount{count} mediaCount{count}}}}}"""


def find_by_handle(sp, handle):
    r = sp.call(BY_HANDLE, {"q": f"handle:{handle}"})
    e = r["products"]["edges"]
    return e[0]["node"] if e else None


def cmd_build(argv):
    limit = int(_arg(argv, "--limit", 0))
    only = _arg(argv, "--only", "")
    data = json.loads(DATA.read_text(encoding="utf-8"))
    st = load_state()
    sp = shop()
    n = 0
    for slug, rec in data.items():
        if only and only.lower() not in slug.lower():
            continue
        p = product_payload(rec)
        h = p["handle"]
        rowst = st.setdefault(h, {"slug": slug})
        if rowst.get("variants_done"):
            continue
        if limit and n >= limit:
            break
        n += 1

        existing = find_by_handle(sp, h)
        if existing:
            pid = existing["id"]
            rowst["product_id"] = pid
            print(f"[{n}] EXISTS {h}  ({existing['variantsCount']['count']} variants)")
            if existing["variantsCount"]["count"] >= len(p["variants"]):
                rowst["variants_done"] = True
                save_state(st)
                continue
        else:
            opts = [{"name": o["name"], "values": [{"name": v} for v in o["values"]]}
                    for o in p["options"] if o["values"]]
            r = sp.call(P_CREATE, {"p": {
                "title": p["title"], "handle": h, "status": "DRAFT", "vendor": VENDOR,
                "templateSuffix": TEMPLATE_SUFFIX, "productOptions": opts,
                "tags": ["hl-bsc", "hl-bestsellers", f"hl-src:{urllib.parse.unquote(slug)[:80]}"],
            }})
            ue = r["productCreate"]["userErrors"]
            if ue:
                print(f"[{n}] CREATE FAIL {h}: {ue[:2]}")
                rowst["error"] = ue[:2]
                save_state(st)
                continue
            pid = r["productCreate"]["product"]["id"]
            rowst["product_id"] = pid
            print(f"[{n}] CREATED {h}  -> {pid}")

        made = 0
        vs = p["variants"]
        for i in range(0, len(vs), VARIANT_BATCH):
            chunk = vs[i:i + VARIANT_BATCH]
            payload = []
            for v in chunk:
                ovs = [{"optionName": "Color", "name": v["color"]}]
                if v.get("axis"):
                    ovs.append({"optionName": v["axis_name"], "name": v["axis"]})
                ovs.append({"optionName": "Size", "name": v["size"]})
                payload.append({
                    "optionValues": ovs,
                    "price": _money(v["price"]) or p["price"] or "0.00",
                    "compareAtPrice": _money(v["compare_at"]),
                    "inventoryPolicy": "CONTINUE",
                    "inventoryItem": {"tracked": False, "sku":
                        "-".join(x for x in [h, slugpart(v["color"]), slugpart(v.get("axis") or ""), slugpart(v["size"])] if x)[:255]},
                })
            try:
                rr = sp.call(V_BULK, {"id": pid, "v": payload})
                ue = rr["productVariantsBulkCreate"]["userErrors"]
                if ue:
                    print(f"     batch@{i} userErrors: {ue[:2]}")
                    rowst["variant_errors"] = ue[:3]
                    break
                made += len(rr["productVariantsBulkCreate"]["productVariants"])
            except Exception as e:
                print(f"     batch@{i} EXC {str(e)[:220]}")
                rowst["variant_errors"] = str(e)[:300]
                break
        rowst["variants_made"] = made
        rowst["variants_expected"] = len(vs)
        rowst["variants_done"] = made >= len(vs)
        print(f"     variants {made}/{len(vs)}")
        save_state(st)
    save_state(st)
    print("build pass complete")


def _arg(argv, flag, default):
    return argv[argv.index(flag) + 1] if flag in argv else default


# --------------------------------------------------------------------------- media
MEDIA_CREATE = """mutation($id:ID!,$m:[CreateMediaInput!]!){
  productCreateMedia(productId:$id,media:$m){
    media{... on MediaImage{id status}} mediaUserErrors{field message}}}"""

MEDIA_LIST = """query($id:ID!,$n:Int!,$after:String){product(id:$id){
  media(first:$n,after:$after){pageInfo{hasNextPage endCursor}
    nodes{... on MediaImage{id status image{url altText}}}}}}"""

V_UPDATE = """mutation($id:ID!,$v:[ProductVariantsBulkInput!]!){
  productVariantsBulkUpdate(productId:$id,variants:$v){
    productVariants{id} userErrors{field message}}}"""

V_PAGE = """query($id:ID!,$n:Int!,$after:String){product(id:$id){
  variants(first:$n,after:$after){pageInfo{hasNextPage endCursor}
    nodes{id selectedOptions{name value}}}}}"""


def cmd_media(argv):
    """Attach Halara's colour imagery, then point every variant at its colour."""
    limit = int(_arg(argv, "--limit", 0))
    only = _arg(argv, "--only", "")
    data = json.loads(DATA.read_text(encoding="utf-8"))
    st = load_state()
    sp = shop()
    n = 0
    for slug, rec in data.items():
        if only and only.lower() not in slug.lower():
            continue
        h = handle_for(slug)
        row = st.get(h)
        if not row or not row.get("product_id") or row.get("media_done"):
            continue
        if limit and n >= limit:
            break
        n += 1
        pid = row["product_id"]

        # alt text carries the colour so the variant mapping can find it again
        media, per_color = [], {}
        for c in rec.get("colors") or []:
            cname = (c.get("name") or "").strip()
            if not cname:
                continue
            urls = (c.get("images") or [])[:IMAGES_PER_COLOR]
            per_color[cname] = urls
            for u in urls:
                media.append({"originalSource": u, "mediaContentType": "IMAGE",
                              "alt": f"{cname}"})
        if not media:
            row["media_done"] = True
            save_state(st)
            continue

        made = 0
        for i in range(0, len(media), 50):
            try:
                r = sp.call(MEDIA_CREATE, {"id": pid, "m": media[i:i + 50]})
                ue = r["productCreateMedia"]["mediaUserErrors"]
                if ue:
                    print(f"   media@{i} errors {ue[:2]}")
                    row["media_errors"] = ue[:3]
                    break
                made += len(r["productCreateMedia"]["media"])
            except Exception as e:
                print(f"   media@{i} EXC {str(e)[:200]}")
                row["media_errors"] = str(e)[:300]
                break
        row["media_made"] = made
        row["media_done"] = True
        print(f"[{n}] {h[:56]:58s} media {made}/{len(media)}")
        save_state(st)
    save_state(st)
    print("media pass complete")


def cmd_mapmedia(argv):
    """Second media pass: bind each variant to the first image of its colour.

    Split from cmd_media because Shopify ingests images asynchronously - the
    media id exists immediately but READY status (and therefore a usable
    attachment) can lag, so this is safe to re-run until every variant is bound.
    """
    limit = int(_arg(argv, "--limit", 0))
    st = load_state()
    sp = shop()
    n = 0
    for h, row in st.items():
        pid = row.get("product_id")
        if not pid or row.get("varmedia_done"):
            continue
        if limit and n >= limit:
            break
        n += 1
        # first READY media per colour (alt text == colour name)
        first, after = {}, None
        while True:
            r = sp.call(MEDIA_LIST, {"id": pid, "n": 250, "after": after})["product"]["media"]
            for m in r["nodes"]:
                alt = ((m.get("image") or {}).get("altText") or m.get("alt") or "").strip()
                if alt and alt not in first and m.get("status") in (None, "READY"):
                    first[alt] = m["id"]
            if not r["pageInfo"]["hasNextPage"]:
                break
            after = r["pageInfo"]["endCursor"]

        updates, after = [], None
        while True:
            r = sp.call(V_PAGE, {"id": pid, "n": 250, "after": after})["product"]["variants"]
            for v in r["nodes"]:
                col = next((o["value"] for o in v["selectedOptions"] if o["name"] == "Color"), None)
                mid = first.get(col)
                if mid:
                    updates.append({"id": v["id"], "mediaId": mid})
            if not r["pageInfo"]["hasNextPage"]:
                break
            after = r["pageInfo"]["endCursor"]

        bound = 0
        for i in range(0, len(updates), VARIANT_BATCH):
            try:
                rr = sp.call(V_UPDATE, {"id": pid, "v": updates[i:i + VARIANT_BATCH]})
                ue = rr["productVariantsBulkUpdate"]["userErrors"]
                if ue:
                    print(f"   map@{i} {ue[:2]}")
                    break
                bound += len(rr["productVariantsBulkUpdate"]["productVariants"])
            except Exception as e:
                print(f"   map@{i} EXC {str(e)[:180]}")
                break
        row["variant_media_bound"] = bound
        row["varmedia_done"] = bound >= len(updates) and len(updates) > 0
        print(f"[{n}] {h[:56]:58s} colours={len(first)} variants bound {bound}/{len(updates)}")
        save_state(st)
    save_state(st)
    print("variant-media pass complete")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "plan"
    rest = sys.argv[2:]
    {"plan": cmd_plan, "build": cmd_build,
     "media": cmd_media, "mapmedia": cmd_mapmedia}[cmd](rest)
