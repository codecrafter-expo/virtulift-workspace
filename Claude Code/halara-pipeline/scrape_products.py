"""Stage B -- Product page extraction.

Network mode (default): fetch https://www.halara.com/products/<slug> with a full
browser Accept header, parse window.__NEXT_DATA__, locate reqGoodsBasicInfo, and
write:
    data/raw/<slug>/next_data.json     full __NEXT_DATA__ dump
    data/halara-products.json          normalized records (dict keyed by slug)
    data/variant-images.json           { slug: { color: [img urls...] } }

Disk-bootstrap mode (--from-disk): no network. Builds normalized records and
variant-images.json from the ~6,299 already-downloaded images and their
images/<slug>/_meta.json sidecars, so build_import has real data on the first
run even before the live scrape.

Skips slugs already scraped (next_data.json present) unless --force.

Usage:
    python scrape_products.py --from-disk
    python scrape_products.py                       # all slugs from collection-*.json
    python scrape_products.py <slug> [<slug> ...]
    python scrape_products.py --collection leggings
"""
import sys
import os
import re
import json
import time
import urllib.request
import urllib.error
import urllib.parse

import halara_common as hc

LOG = hc.setup_logger("scrape_products")

PRODUCT_URL = "https://www.halara.com/products/%s"
BROWSER_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": ("text/html,application/xhtml+xml,application/xml;q=0.9,"
               "image/avif,image/webp,image/apng,*/*;q=0.8"),
    "Accept-Language": "en-US,en;q=0.9",
    "Upgrade-Insecure-Requests": "1",
}

NEXT_DATA_RE = re.compile(
    r'<script[^>]+id="__NEXT_DATA__"[^>]*>(.*?)</script>', re.DOTALL)

DEFAULT_SIZES = ["XS", "S", "M", "L", "XL", "XXL"]


# --------------------------------------------------------------------------- #
# Network fetch + __NEXT_DATA__ parse
# --------------------------------------------------------------------------- #
def fetch_html(slug, retries=4, backoff=1.5):
    # slugs may contain non-ASCII (e.g. TM U+2122) -> percent-encode the path
    url = PRODUCT_URL % urllib.parse.quote(slug, safe="-_./")
    last = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=BROWSER_HEADERS)
            with urllib.request.urlopen(req, timeout=40) as resp:
                return resp.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            last = e
            if e.code in (404, 410):  # permanent
                raise RuntimeError("fetch %s -> HTTP %d" % (slug, e.code))
            # 403/405/429/5xx -> WAF/throttle, retry with backoff + jitter
            LOG.warning("fetch %s HTTP %s (attempt %d)", slug, e.code, attempt + 1)
            time.sleep(backoff * (attempt + 1) + (0.3 * attempt))
        except urllib.error.URLError as e:
            last = e
            LOG.warning("fetch %s failed (%d): %s", slug, attempt + 1, e)
            time.sleep(backoff * (attempt + 1))
    raise RuntimeError("fetch failed for %s: %s" % (slug, last))


def extract_next_data(html):
    m = NEXT_DATA_RE.search(html)
    if not m:
        raise ValueError("__NEXT_DATA__ script not found")
    return json.loads(m.group(1))


def find_key(obj, target):
    """Depth-first search for the first value under key == target."""
    stack = [obj]
    while stack:
        cur = stack.pop()
        if isinstance(cur, dict):
            if target in cur:
                return cur[target]
            stack.extend(cur.values())
        elif isinstance(cur, list):
            stack.extend(cur)
    return None


def _first(d, *keys, default=None):
    for k in keys:
        if isinstance(d, dict) and d.get(k) not in (None, "", []):
            return d[k]
    return default


_BASIC_PATH = ("props", "pageProps", "dataResult", "props", "reqGoodsBasicInfo")
_EXT_PATH = ("props", "pageProps", "dataResult", "props",
             "goodsDetailExtendedInfo")


def _path(nd, path, fallback_key):
    cur = nd
    for k in path:
        if isinstance(cur, dict) and k in cur:
            cur = cur[k]
        else:
            cur = None
            break
    if isinstance(cur, dict):
        return cur
    return find_key(nd, fallback_key) or {}


def _money(v):
    """'$39.95' / '34.95' -> '39.95'; None/empty -> None."""
    if v is None:
        return None
    s = str(v).replace("$", "").replace(",", "").strip()
    return s or None


def _strip_html(html):
    if not html:
        return None
    import re as _re
    txt = _re.sub(r"<[^>]+>", " ", html)
    txt = txt.replace("&nbsp;", " ")
    txt = _re.sub(r"\s+", " ", txt).strip()
    return txt or None


def _li_items(html):
    import re as _re
    if not html:
        return []
    items = _re.findall(r"<li[^>]*>(.*?)</li>", html, _re.S | _re.I)
    out = []
    for it in items:
        t = _strip_html(it)
        if t:
            out.append(t)
    return out


def _parse_care(html):
    """Care list = <li> items appearing after a 'Care' heading."""
    if not html:
        return None
    low = html.lower()
    idx = low.find("care")
    seg = html[idx:] if idx != -1 else html
    items = _li_items(seg)
    return items or None


def _compose_body(short, feature_tags, fabric_html):
    parts = []
    if short:
        parts.append("<p>%s</p>" % short)
    if feature_tags:
        parts.append("<ul>" + "".join("<li>%s</li>" % t for t in feature_tags)
                     + "</ul>")
    if fabric_html:
        parts.append(fabric_html)
    return "\n".join(parts) if parts else None


def normalize_from_next_data(nd, slug, collection=None):
    info = _path(nd, _BASIC_PATH, "reqGoodsBasicInfo")
    ext = _path(nd, _EXT_PATH, "goodsDetailExtendedInfo")

    title = _first(info, "title", "spuName", "goodsName", "name")
    spu = _first(info, "id", "spuId", "spu_id")
    price = _money(_first(info, "price", "basePrice"))
    compare = _money(_first(info, "linePrice"))
    rating = info.get("score")
    review_count = info.get("totalReview")
    category = _first(info, "category4Name", "categoryName")

    # colors[] -> {label, skcId, images:[skcImageUrl...]}; sizes from productSkuList
    colors = []
    size_order, size_seen = [], set()
    promo = None
    for c in (info.get("colors") or []):
        if not isinstance(c, dict):
            continue
        label = _first(c, "label", "colorName", "name")
        skc = _first(c, "skcId", "skc_id", "id")
        imgs, seen = [], set()
        for im in (c.get("imgs") or []):
            u = im.get("skcImageUrl") if isinstance(im, dict) else (
                im if isinstance(im, str) else None)
            if u and u not in seen:
                seen.add(u)
                imgs.append(u)
        colors.append({"label": label, "skcId": skc, "images": imgs})
        for sku in (c.get("productSkuList") or []):
            if not isinstance(sku, dict):
                continue
            sz = _first(sku, "sizeMainDesc", "sizeName")
            if sz and sz not in size_seen:
                size_seen.add(sz)
                size_order.append(sz)
            if promo is None and isinstance(sku.get("activity"), dict):
                promo = sku["activity"].get("label") or promo
        if promo is None and isinstance(c.get("activity"), dict):
            promo = c["activity"].get("label") or promo

    if size_order:
        sizes, sizes_source = size_order, "scraped"
    else:
        sizes, sizes_source = list(DEFAULT_SIZES), "fallback"

    # extended copy blocks
    feature = ext.get("feature") if isinstance(ext.get("feature"), dict) else {}
    fabric = (ext.get("spuMaterialFabricCareDesc")
              if isinstance(ext.get("spuMaterialFabricCareDesc"), dict) else {})
    series = ext.get("spuSeries") if isinstance(ext.get("spuSeries"), dict) else {}
    highlights = (ext.get("productHighlights")
                  if isinstance(ext.get("productHighlights"), dict) else {})

    feature_tags = feature.get("tags") or None
    fabric_title = fabric.get("title") or None
    fabric_html = fabric.get("content") or None

    community_title = community_points = None
    designed_for_title = designed_for_items = None
    for blk in (series.get("data") or []):
        if not isinstance(blk, dict):
            continue
        t = (blk.get("title") or "")
        tl = t.lower()
        if ("community" in tl or "loves" in tl) and not community_title:
            community_title, community_points = t, blk.get("desc")
        elif "designed" in tl and not designed_for_title:
            designed_for_title, designed_for_items = t, blk.get("desc")

    hl_data = highlights.get("data") if isinstance(highlights.get("data"), list) else None
    short = None
    if hl_data:
        d0 = hl_data[0]
        if isinstance(d0, dict):
            desc = d0.get("desc")
            short = (desc[0] if isinstance(desc, list) and desc
                     else desc if isinstance(desc, str) else None)
    if not short and feature_tags:
        short = ", ".join(feature_tags)

    rec = {
        "slug": slug,
        "collection": collection,
        "spuId": str(spu) if spu is not None else None,
        "title": title,
        "category": category,
        "price": price,
        "compare_at_price": compare,
        "price_source": "scraped" if price else "missing",
        "promo_text": promo,
        "short_description": short,
        "body_html": _compose_body(short, feature_tags, fabric_html),
        "fabric_title": fabric_title,
        "fabric_description": fabric_html,
        "community_title": community_title,
        "community_points": community_points,
        "designed_for_title": designed_for_title,
        "designed_for_items": designed_for_items,
        "care_instruction": _parse_care(fabric_html),
        "fit_features": (", ".join(feature_tags) if feature_tags else None),
        "feature_tags": feature_tags,
        "product_highlights": hl_data,
        "colors": colors,
        "sizes": sizes,
        "sizes_source": sizes_source,
        "size_chart": {
            "enabled": False, "title": None, "body_measurements": None,
            "product_measurements": None, "note": None, "data": None,
            "source": "not-in-next-data",
        },
        "reviews": {
            "aggregate": {"rating": rating, "count": review_count},
            "rating_object": ({"scale_min": "1.0", "scale_max": "5.0",
                               "value": str(rating)} if rating is not None
                              else None),
            "source": "next_data:score/totalReview",
        },
        "source": "next_data",
    }
    return rec, info


# --------------------------------------------------------------------------- #
# Disk-bootstrap (no network)
# --------------------------------------------------------------------------- #
def _color_images_from_disk(color_dir, slug, color, image_base_url):
    files = sorted(
        p for p in color_dir.iterdir()
        if p.is_file() and p.suffix.lower() in hc.IMAGE_EXTS
    )
    urls = []
    for p in files:
        if image_base_url:
            rel = "%s/%s/%s" % (slug, color, p.name)
            urls.append(image_base_url.rstrip("/") + "/" + rel)
        else:
            urls.append(str(p))
    return urls


def bootstrap_from_disk(image_base_url=""):
    root = hc.images_root()
    LOG.info("Disk-bootstrap from %s", root)
    products = hc.read_json(hc.HALARA_PRODUCTS, default={}) or {}
    var_imgs = hc.read_json(hc.VARIANT_IMAGES, default={}) or {}
    if isinstance(products, list):  # normalize legacy shape
        products = {p["slug"]: p for p in products if p.get("slug")}

    n = 0
    for slug_dir in sorted(root.iterdir()):
        if not slug_dir.is_dir():
            continue
        slug = slug_dir.name
        meta = hc.read_json(slug_dir / "_meta.json", default={}) or {}
        meta_colors = meta.get("colors", {}) or {}
        colors = []
        color_map = {}
        # iterate color subdirs that actually have files
        color_dirs = [d for d in slug_dir.iterdir() if d.is_dir()]
        # prefer meta order, then any extra dirs
        ordered = list(meta_colors.keys()) + [
            d.name for d in color_dirs if d.name not in meta_colors
        ]
        seen = set()
        for color in ordered:
            if color in seen:
                continue
            seen.add(color)
            cdir = slug_dir / color
            if not cdir.is_dir():
                continue
            urls = _color_images_from_disk(cdir, slug, color, image_base_url)
            if not urls:
                continue
            skc = (meta_colors.get(color) or {}).get("skcId")
            colors.append({"label": color, "skcId": skc, "images": urls})
            color_map[color] = urls
        rec = {
            "slug": slug,
            "spuId": str(meta.get("spuId")) if meta.get("spuId") else None,
            "title": meta.get("title") or slug,
            "price": None,
            "compare_at_price": None,
            "promo_text": None,
            "short_description": None,
            "body_html": None,
            "fabric_title": None,
            "fabric_description": None,
            "designed_for_items": None,
            "care_instruction": None,
            "fit_features": None,
            "colors": colors,
            "sizes": list(DEFAULT_SIZES),
            "size_chart": {"enabled": False, "title": None,
                           "body_measurements": None,
                           "product_measurements": None, "note": None,
                           "data": None},
            "source": "disk-bootstrap",
        }
        products[slug] = rec
        var_imgs[slug] = color_map
        n += 1

    hc.write_json(hc.HALARA_PRODUCTS, products)
    hc.write_json(hc.VARIANT_IMAGES, var_imgs)
    LOG.info("Disk-bootstrap wrote %d products -> %s ; %s",
             n, hc.HALARA_PRODUCTS, hc.VARIANT_IMAGES)
    return n


# --------------------------------------------------------------------------- #
# Network driver
# --------------------------------------------------------------------------- #
def _safe(name, maxlen=120):
    s = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "", str(name)).strip()
    return (s[:maxlen] or "unknown")


def scrape_slug(slug, collection=None, force=False):
    raw_path = hc.RAW / _safe(slug) / "next_data.json"
    if raw_path.exists() and not force:
        LOG.info("skip (done): %s", slug)
        return None
    html = fetch_html(slug)
    nd = extract_next_data(html)
    raw_path.parent.mkdir(parents=True, exist_ok=True)
    hc.write_json(raw_path, nd)
    rec, _info = normalize_from_next_data(nd, slug, collection)

    products = hc.read_json(hc.HALARA_PRODUCTS, default={}) or {}
    if isinstance(products, list):
        products = {p["slug"]: p for p in products if p.get("slug")}
    products[slug] = rec
    hc.write_json(hc.HALARA_PRODUCTS, products)

    var_imgs = hc.read_json(hc.VARIANT_IMAGES, default={}) or {}
    color_map = {c["label"]: list(c.get("images") or [])
                 for c in rec["colors"] if c.get("label")}
    var_imgs[slug] = color_map
    hc.write_json(hc.VARIANT_IMAGES, var_imgs)

    n_img = sum(len(v) for v in color_map.values())
    LOG.info("scraped %s [%s]: %d colors, %d sizes(%s), %d imgs, price=%s",
             slug, collection, len(rec["colors"]), len(rec["sizes"]),
             rec["sizes_source"], n_img, rec["price"])
    return rec


def _collection_slugs(handle):
    out = []
    for rec in hc.read_json(hc.DATA / ("collection-%s.json" % handle),
                            default=[]) or []:
        if rec.get("slug"):
            out.append(rec["slug"])
    return out


def _all_collection_handles():
    handles = []
    for f in sorted(hc.DATA.glob("collection-*.json")):
        handles.append(f.stem[len("collection-"):])
    return handles


def scrape_collection_slugs(handle, force=False):
    """Scrape every slug in one collection, serially with jitter, logging
    failures to data/failed-<handle>.txt without aborting the batch."""
    import random
    slugs = _collection_slugs(handle)
    fail_path = hc.DATA / ("failed-%s.txt" % handle)
    ok = skipped = failed = 0
    for i, slug in enumerate(slugs, 1):
        try:
            res = scrape_slug(slug, collection=handle, force=force)
            if res is None:
                skipped += 1
            else:
                ok += 1
                time.sleep(random.uniform(0.4, 1.1))  # jitter vs WAF
        except Exception as e:  # keep going; resumable
            failed += 1
            LOG.error("FAILED [%s] %s: %s", handle, slug, e)
            with fail_path.open("a", encoding="utf-8") as fh:
                fh.write("%s\t%s\n" % (slug, e))
            time.sleep(random.uniform(1.0, 2.0))
        if i % 25 == 0:
            LOG.info("[%s] progress %d/%d (ok=%d skip=%d fail=%d)",
                     handle, i, len(slugs), ok, skipped, failed)
    LOG.info("[%s] DONE: %d scraped, %d skipped, %d failed of %d",
             handle, ok, skipped, failed, len(slugs))
    return {"collection": handle, "total": len(slugs), "scraped": ok,
            "skipped": skipped, "failed": failed}


def main(argv):
    pairing = hc.load_simple_yaml(hc.PAIRING) if hc.PAIRING.exists() else {}
    image_base_url = pairing.get("image_base_url") or ""
    force = "--force" in argv
    argv = [a for a in argv if a != "--force"]

    if "--from-disk" in argv:
        bootstrap_from_disk(image_base_url=image_base_url)
        return 0

    # one explicit slug (smoke test): python scrape_products.py <slug> [collection]
    positional = [a for a in argv if not a.startswith("--")]
    if "--collection" in argv:
        i = argv.index("--collection")
        handles = [argv[i + 1]]
    elif positional:
        # treat positionals as bare slugs (collection optional 2nd arg)
        slug = positional[0]
        coll = positional[1] if len(positional) > 1 else None
        scrape_slug(slug, collection=coll, force=force)
        return 0
    else:
        handles = _all_collection_handles()

    if not handles:
        LOG.warning("No collections. Run scrape_collection.py first.")
        return 0
    summary = [scrape_collection_slugs(h, force=force) for h in handles]
    LOG.info("ALL DONE: %s", summary)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
