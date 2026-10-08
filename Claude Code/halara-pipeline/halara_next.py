# -*- coding: utf-8 -*-
"""Fetch and parse Halara PDP __NEXT_DATA__ into a normalised product record.

Halara's PDP option picker is a MERGED view of two different things:

  * IN-PRODUCT variants -- `colors[].sizeGroup[]` x `colors[].productSkuList[]`.
    A colour carries 1..n size groups (e.g. "7/8 Length", "Full Length"); each
    group holds the real, buyable sizes. The selected group travels in the URL
    as ?groupName=Full+Length, so it is a variant axis, not a separate page.

  * CROSS-PRODUCT links -- `sizeGroupSpu[].items[]` (other lengths: Capri,
    Pedal Pusher, 5/7/9 inches) and `mappingSpus[]` (plus sizes 1X/2X/3X).
    These are OTHER products. Halara renders them in the same tile grid with a
    small corner arrow; clicking one navigates. Recreating them as variants
    would invent SKUs that do not exist.

So a faithful clone needs both: the real matrix as Shopify variants, and the
links as metafield-driven tiles that navigate to the sibling product.
"""
from __future__ import annotations

import json
import re
import time
import pathlib
import random

import requests

BASE = "https://www.halara.com"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
HEADERS = {
    "User-Agent": UA,
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "Cache-Control": "no-cache",
    "Pragma": "no-cache",
    "Sec-Fetch-Dest": "document",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-Site": "none",
    "Sec-Fetch-User": "?1",
    "Upgrade-Insecure-Requests": "1",
}

CACHE = pathlib.Path("halara_cache")
NEXT_RE = re.compile(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', re.S)

_session = None


COOKIE_FILE = pathlib.Path("halara_cookies.txt")


def session() -> requests.Session:
    """A session that passes Halara's CDN bot check.

    A cold requests session gets the challenge shell (HTTP 200, no __NEXT_DATA__).
    Replaying an anonymous browsing cookie jar harvested from a real browser pane
    is what makes the PDP render server-side. No account is involved.
    """
    global _session
    if _session is None:
        s = requests.Session()
        s.headers.update(HEADERS)
        if COOKIE_FILE.exists():
            for part in COOKIE_FILE.read_text(encoding="utf-8").strip().split("; "):
                if "=" in part:
                    k, v = part.split("=", 1)
                    s.cookies.set(k.strip(), v.strip(), domain=".halara.com")
        try:
            s.get(BASE + "/", timeout=45)
        except Exception:
            pass
        _session = s
    return _session


def product_url(slug: str) -> str:
    return f"{BASE}/products/{slug}"


def fetch_html(slug: str, tries: int = 4, use_cache: bool = True) -> str | None:
    """Raw PDP HTML, cached on disk. Returns None if every attempt failed."""
    CACHE.mkdir(exist_ok=True)
    safe = re.sub(r"[^A-Za-z0-9._-]", "_", slug)[:150]
    cached = CACHE / f"{safe}.html"
    if use_cache and cached.exists() and cached.stat().st_size > 50_000:
        return cached.read_text(encoding="utf-8", errors="replace")

    s = session()
    for attempt in range(tries):
        try:
            r = s.get(product_url(slug), timeout=60)
            if r.status_code == 200 and NEXT_RE.search(r.text):
                cached.write_text(r.text, encoding="utf-8")
                return r.text
            # 200 without __NEXT_DATA__ means we got the bot-check shell.
        except Exception:
            pass
        time.sleep(1.5 * (attempt + 1) + random.random())
    return None


def parse_props(html: str) -> dict | None:
    m = NEXT_RE.search(html or "")
    if not m:
        return None
    try:
        return json.loads(m.group(1))["props"]["pageProps"]["dataResult"]["props"]
    except Exception:
        return None


def parse_goods(html: str) -> dict | None:
    p = parse_props(html)
    return (p or {}).get("reqGoodsBasicInfo")


def _color_name(c: dict) -> str:
    for k in ("colorName", "name", "color", "skcName", "colourName", "label", "title"):
        v = c.get(k)
        if isinstance(v, str) and v.strip():
            return v.strip()
    return ""


def _color_images(c: dict) -> list[str]:
    urls: list[str] = []

    def walk(o, depth=0):
        if depth > 4:
            return
        if isinstance(o, str):
            if re.match(r"^https?://\S+\.(jpg|jpeg|png|webp|avif)(\?|$)", o, re.I):
                urls.append(o)
        elif isinstance(o, dict):
            for v in o.values():
                walk(v, depth + 1)
        elif isinstance(o, list):
            for v in o[:60]:
                walk(v, depth + 1)

    for key in ("imageList", "images", "skcImageList", "detailImages", "mainImages",
                "pictureList", "spuImageList", "colorImage", "image"):
        if key in c:
            walk(c[key])
    if not urls:
        walk(c)
    seen, out = set(), []
    for u in urls:
        u = u.split("?")[0]
        if u not in seen:
            seen.add(u)
            out.append(u)
    return out


def extended(props: dict) -> dict:
    """goodsDetailExtendedInfo -- the PDP copy blocks that feed the metafields.

    Halara keeps the buy-box data (colours/SKUs) and the marketing copy in two
    different places; the copy lives here, so a clone that only reads
    reqGoodsBasicInfo ships a PDP with no fabric story, highlights or care text.
    """
    e = (props or {}).get("goodsDetailExtendedInfo") or {}
    fs = e.get("spuFabricSeries") or {}
    return {
        "product_code": ((e.get("productId") or {}).get("productId")),
        "fabric_title": fs.get("fabricSeriesDesc"),
        "fabric_description": fs.get("fabricIntroduction"),
        "fabric_features": [
            {"icon": f.get("icon"), "text": f.get("fabricFeatureDesc")}
            for f in (fs.get("fabricFeatureList") or [])
        ],
        "materials_care_title": (e.get("spuMaterialFabricCareDesc") or {}).get("title"),
        "materials_care_html": (e.get("spuMaterialFabricCareDesc") or {}).get("content"),
        "fit_features_title": (e.get("feature") or {}).get("title"),
        "feature_tags": (e.get("feature") or {}).get("tags") or [],
        "series_title": (e.get("spuSeries") or {}).get("title"),
        "series_blocks": (e.get("spuSeries") or {}).get("data") or [],
        "highlights_title": (e.get("productHighlights") or {}).get("title"),
        "highlights": (e.get("productHighlights") or {}).get("data") or [],
        "ai_summary_title": (e.get("shoppingGuide") or {}).get("title"),
        "ai_summary": (e.get("shoppingGuide") or {}).get("tip"),
        "material_pic_html": (e.get("spuMaterialPicDesc") or {}).get("content"),
    }


def normalise(goods: dict, slug: str) -> dict:
    """Flatten Halara's shape into the fields a Shopify clone actually needs."""
    colors_in = goods.get("colors") or []
    colors = []
    for c in colors_in:
        groups = [
            {
                "label": g.get("label") or g.get("groupName"),
                "size_ids": g.get("sizeIdList") or [],
                "price": g.get("price"),
                "line_price": g.get("linePriceValue") or g.get("linePrice"),
                "sold_out": bool(g.get("soldOut")),
            }
            for g in (c.get("sizeGroup") or [])
        ]
        skus = [
            {
                "sku_id": s.get("productSkuId"),
                "shopify_sku_id": s.get("shopifySkuId"),
                "code": s.get("skuProductSkuCode"),
                "size_id": s.get("sizeId"),
                "size_name": s.get("sizeName"),      # e.g. "XS(7/8)"
                "us_size": s.get("ussize"),          # e.g. "0/2"
                "price": s.get("price"),
                "line_price": s.get("linePrice"),
                "sold_out": bool(s.get("soldOut")),
                "stock": s.get("stockNum"),
            }
            for s in (c.get("productSkuList") or [])
        ]
        # Map each SKU to its group by size_id so Length becomes a clean axis.
        id2group = {}
        for g in groups:
            for sid in g["size_ids"]:
                id2group[sid] = g["label"]
        for s in skus:
            s["length"] = id2group.get(s["size_id"])
            base = re.sub(r"\s*\(.*\)\s*$", "", s["size_name"] or "").strip()
            s["size"] = base
            s["size_label"] = f"{base}({s['us_size']})" if s.get("us_size") else base

        colors.append({
            "name": _color_name(c),
            "skc_id": c.get("skcId") or c.get("id"),
            "sold_out": bool(c.get("soldOut")),
            "groups": groups,
            "skus": skus,
            "images": _color_images(c),
        })

    # Halara ships several sibling FAMILIES in the same tile grid, each keyed by
    # combinationType: "Length" (Capri, Pedal Pusher, 3/5/7/9 inches) and
    # "Warmth" (Standard, Light/Medium/Extra/Ultra Warm). Every item is a
    # different product; only the one flagged `current` is this page.
    families: dict[str, list] = {}
    length_links, length_current = [], None
    for blk in goods.get("sizeGroupSpu") or []:
        kind = blk.get("combinationType") or "Other"
        for it in blk.get("items") or []:
            entry = {
                "label": it.get("label"),
                "handle": it.get("handle"),
                "sold_out": bool(it.get("soldOut")),
                "current": bool(it.get("current")),
                "family": kind,
            }
            families.setdefault(kind, []).append(entry)
            if kind.lower() == "length":
                if entry["current"]:
                    length_current = entry["label"]
                length_links.append(entry)

    plus_links = [
        {"label": it.get("label"), "handle": it.get("handle"), "sold_out": bool(it.get("soldOut"))}
        for it in (goods.get("mappingSpus") or [])
    ]

    # The in-product second axis. NOT always "Length": for most trousers Halara
    # uses fit height (Petite / Regular / Tall / Extra Tall / Ultra Tall); for the
    # leggings it really is length (7/8, Full). Name it from what the data says.
    own_lengths, seen = [], set()
    for c in colors:
        for g in c["groups"]:
            if g["label"] and g["label"] not in seen:
                seen.add(g["label"])
                own_lengths.append(g["label"])
    FIT = {"extra petite", "petite", "regular", "tall", "extra tall", "ultra tall"}
    axis_name = "Size Type" if own_lengths and all(l.lower() in FIT for l in own_lengths) else "Length"

    own_sizes, seen_s = [], set()
    for c in colors:
        for s in c["skus"]:
            if s["size"] and s["size"] not in seen_s:
                seen_s.add(s["size"])
                own_sizes.append(s["size"])

    us_map = {}
    for c in colors:
        for s in c["skus"]:
            if s["size"] and s.get("us_size"):
                us_map.setdefault(s["size"], s["us_size"])

    return {
        "slug": slug,
        "title": goods.get("title"),
        "spu_id": goods.get("id"),
        "shopify_spu_id": goods.get("shopifySpuId"),
        "price": goods.get("price"),
        "display_price": goods.get("displayPrice"),
        "line_price": goods.get("linePriceValue") or goods.get("linePrice"),
        "rating": goods.get("score"),
        "review_count": goods.get("totalReview"),
        "activity": goods.get("activity"),
        "seo": goods.get("seo"),
        "product_url": goods.get("productUrl"),
        "cover_badges": goods.get("spuCoverList"),
        "colors": colors,
        "axis_name": axis_name,              # "Size Type" or "Length"
        "own_lengths": own_lengths,          # real variant axis values
        "own_sizes": own_sizes,              # real variant axis values
        "us_size_map": us_map,               # XS -> 0/2
        "length_current": length_current,
        "length_links": length_links,        # OTHER products (arrow tiles)
        "families": families,                # all sibling families incl. Warmth
        "plus_size_links": plus_links,       # OTHER products (arrow tiles)
        "variant_count": sum(len(c["skus"]) for c in colors),
    }


def get(slug: str, use_cache: bool = True) -> dict | None:
    html = fetch_html(slug, use_cache=use_cache)
    if not html:
        return None
    props = parse_props(html)
    goods = (props or {}).get("reqGoodsBasicInfo")
    if not goods:
        return None
    rec = normalise(goods, slug)
    rec["ext"] = extended(props)
    return rec


if __name__ == "__main__":
    import sys
    for slug in sys.argv[1:]:
        rec = get(slug)
        if not rec:
            print(f"FAIL  {slug}")
            continue
        print(f"\n=== {rec['title']}")
        print(f"    slug      {rec['slug']}")
        print(f"    price     {rec['display_price']}  (was {rec['line_price']})")
        print(f"    colors    {len(rec['colors'])}")
        print(f"    lengths   {rec['own_lengths']}   current={rec['length_current']}")
        print(f"    sizes     {rec['own_sizes']}  us={rec['us_size_map']}")
        print(f"    variants  {rec['variant_count']}")
        print(f"    length links (other products):")
        for l in rec["length_links"]:
            print(f"        {'CURRENT ' if l['current'] else 'link    '}{l['label']:<16} {l['handle']}")
        print(f"    plus-size links (other products):")
        for l in rec["plus_size_links"]:
            print(f"        {l['label']:<6} {l['handle']}")
