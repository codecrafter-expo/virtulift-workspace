#!/usr/bin/env python3
"""
grab_images_js.py
Download all product images, across all color variants, for every product in a
Halara collection.

Data source (discovered via Playwright network/SSR inspection):
  * Collection product list:
      GET https://api-proxy.halara.com/mall-goods-rest/api/v1/product-list
          ?searchKey=<collection>&pageNum=N&pageSize=100&style=collection&listId=x
      -> data.count, data.hasNext, data.data[] each with id(spuId), title, searchKey(slug)
  * Per-product images (all colors) are embedded in the product page SSR JSON:
      https://www.halara.com/products/<slug>
      <script id="__NEXT_DATA__"> ... props.pageProps.dataResult.props
          .reqGoodsBasicInfo.colors[] -> {skcId, label, imgs[].skcImageUrl}

Images are saved full-resolution, organized as:
      images/<product_slug>/<color_label>/<index>__<filename>

Stdlib only (urllib). Resumable (skips files already on disk). Concurrent.
A JSON report (download_report.json) records per-product/color counts and failures.

Playwright fallback: if a product page returns no usable SSR JSON over plain
HTTP (e.g. anti-bot block), --use-browser renders it with Chromium and reads the
same __NEXT_DATA__ / intercepts the product API instead.
"""

import argparse
import concurrent.futures as cf
import json
import os
import re
import sys
import time
import urllib.request
import urllib.error
import urllib.parse
from collections import OrderedDict

BASE = "https://www.halara.com"
LIST_API = "https://api-proxy.halara.com/mall-goods-rest/api/v1/product-list"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
# NOTE: Halara's WAF intermittently returns HTTP 405 for requests that lack a
# browser-like Accept header, so it is required here.
HEADERS = {
    "User-Agent": UA,
    "Accept": ("text/html,application/xhtml+xml,application/xml;q=0.9,"
               "image/avif,image/webp,*/*;q=0.8"),
    "Accept-Language": "en-US,en;q=0.9",
}

OUT_ROOT = "images"
REPORT = "download_report.json"


# ----------------------------- http helpers --------------------------------
def http_get(url, headers=None, timeout=40, retries=4, binary=False):
    h = dict(HEADERS)
    if headers:
        h.update(headers)
    last = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=h)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                data = r.read()
            return data if binary else data.decode("utf-8", "ignore")
        except urllib.error.HTTPError as e:
            last = e
            # 404/410 are permanent; everything else (403/405/429/5xx) retried
            if e.code in (404, 410):
                raise
            time.sleep(1.5 * (attempt + 1))
        except Exception as e:  # noqa
            last = e
            time.sleep(1.5 * (attempt + 1))
    raise last


def sanitize(name, maxlen=80):
    if not name:
        name = "unknown"
    # strip trademark / registered symbols and other noise
    name = name.replace("™", "").replace("®", "").replace("�", "")
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "", name)
    name = re.sub(r"\s+", " ", name).strip().strip(".")
    if len(name) > maxlen:
        name = name[:maxlen].strip()
    return name or "unknown"


# ----------------------------- discovery ------------------------------------
def get_collection_products(collection, page_size=20, max_pages=200):
    """Return list of dicts: {spuId, title, slug, skcTotal}.

    NOTE: the collection (CMS) listing REQUIRES handleName + isCmsList=true,
    otherwise the endpoint returns a non-paginating recommendation list.
    Effective max pageSize is ~21.
    """
    products = OrderedDict()
    page = 1
    total = None
    empty_streak = 0
    while page <= max_pages:
        url = (f"{LIST_API}?handleName={collection}&isCmsList=true"
               f"&searchKey={collection}&pageNum={page}"
               f"&pageSize={page_size}&style=collection&listId=grab")
        raw = http_get(url, headers={"Accept": "application/json"})
        obj = json.loads(raw)
        data = obj.get("data", {})
        if total is None:
            total = data.get("count")
            print(f"  collection '{collection}': {total} products reported")
        items = data.get("data", []) or []
        before = len(products)
        for it in items:
            slug = it.get("searchKey")
            if not slug:
                continue
            products.setdefault(slug, {
                "spuId": it.get("id"),
                "title": it.get("title", ""),
                "slug": slug,
                "skcTotal": it.get("skcTotal"),
            })
        new = len(products) - before
        print(f"  page {page}: +{len(items)} items ({new} new, "
              f"total unique {len(products)})")
        if new == 0:
            empty_streak += 1
        else:
            empty_streak = 0
        # stop on end-of-list, or if several pages add nothing new
        if not data.get("hasNext") or empty_streak >= 3:
            break
        if total and len(products) >= total:
            break
        page += 1
        time.sleep(0.3)
    return list(products.values())


_NEXT_RE = re.compile(
    r'<script[^>]*id="__NEXT_DATA__"[^>]*>(.*?)</script>', re.S)


def extract_next_data(html):
    m = _NEXT_RE.search(html)
    if not m:
        return None
    try:
        return json.loads(m.group(1))
    except Exception:
        return None


def parse_colors_from_next(obj):
    """Return (title, [ {skcId,label,images[]} ]) from product __NEXT_DATA__."""
    try:
        basic = (obj["props"]["pageProps"]["dataResult"]["props"]
                 ["reqGoodsBasicInfo"])
    except Exception:
        return None, []
    title = basic.get("title", "")
    colors = []
    for c in basic.get("colors", []) or []:
        urls = []
        seen = set()
        for im in c.get("imgs", []) or []:
            u = im.get("skcImageUrl") if isinstance(im, dict) else None
            if u and u not in seen:
                seen.add(u)
                urls.append(u)
        colors.append({
            "skcId": c.get("skcId"),
            "label": c.get("label") or str(c.get("skcId")),
            "images": urls,
        })
    return title, colors


def get_product_colors(slug, use_browser=False, browser_page=None):
    """Fetch a product's colors+images. Tries plain HTTP, then optional browser."""
    # slugs may contain non-ASCII (e.g. ™ U+2122) -> percent-encode the path
    url = f"{BASE}/products/{urllib.parse.quote(slug, safe='-_./')}"
    html = None
    try:
        html = http_get(url)
        obj = extract_next_data(html)
        if obj:
            title, colors = parse_colors_from_next(obj)
            if colors:
                return title, colors, "http"
    except Exception:
        pass
    if use_browser and browser_page is not None:
        title, colors = _browser_fetch(browser_page, url)
        if colors:
            return title, colors, "browser"
    return None, [], "failed"


# ----------------------------- browser fallback -----------------------------
def _browser_fetch(page, url):
    """Render with Chromium; read __NEXT_DATA__ from the live DOM."""
    try:
        page.goto(url, wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(3500)
        data = page.evaluate(
            "() => document.getElementById('__NEXT_DATA__')?.textContent")
        if data:
            obj = json.loads(data)
            return parse_colors_from_next(obj)
    except Exception:
        pass
    return None, []


# ----------------------------- download -------------------------------------
def ext_from_url(u):
    m = re.search(r"\.(jpe?g|png|webp|gif|bmp)(?:\?|$)", u, re.I)
    return ("." + m.group(1).lower()) if m else ".jpg"


def download_one(url, dest):
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        return "skipped"
    tmp = dest + ".part"
    data = http_get(url, binary=True)
    if not data or len(data) < 200:
        raise ValueError(f"tiny/empty response ({len(data) if data else 0} bytes)")
    with open(tmp, "wb") as f:
        f.write(data)
    os.replace(tmp, dest)
    return "downloaded"


def process_product(prod, workers, use_browser, browser_page):
    slug = prod["slug"]
    title, colors, source = get_product_colors(
        slug, use_browser=use_browser, browser_page=browser_page)
    rec = {
        "slug": slug,
        "spuId": prod.get("spuId"),
        "title": title or prod.get("title", ""),
        "source": source,
        "colors": {},
        "downloaded": 0,
        "skipped": 0,
        "failed_images": [],
        "error": None,
    }
    if not colors:
        rec["error"] = "no colors/images found"
        return rec

    folder_title = sanitize(rec["title"]) or slug
    prod_dir = os.path.join(OUT_ROOT, sanitize(slug, 100))
    # write a small meta file with title mapping
    os.makedirs(prod_dir, exist_ok=True)

    tasks = []  # (url, dest, color_label)
    for c in colors:
        clabel = sanitize(c["label"])
        cdir = os.path.join(prod_dir, clabel)
        os.makedirs(cdir, exist_ok=True)
        n_for_color = 0
        for i, u in enumerate(c["images"], 1):
            fname = f"{i:02d}{ext_from_url(u)}"
            dest = os.path.join(cdir, fname)
            tasks.append((u, dest, clabel))
            n_for_color += 1
        rec["colors"][clabel] = {"expected": len(c["images"]), "skcId": c["skcId"]}

    with cf.ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(download_one, u, d): (u, lbl) for (u, d, lbl) in tasks}
        for fut in cf.as_completed(futs):
            u, lbl = futs[fut]
            try:
                res = fut.result()
                if res == "downloaded":
                    rec["downloaded"] += 1
                elif res == "skipped":
                    rec["skipped"] += 1
            except Exception as e:  # noqa
                rec["failed_images"].append({"url": u, "color": lbl, "error": str(e)})

    with open(os.path.join(prod_dir, "_meta.json"), "w", encoding="utf-8") as f:
        json.dump({"title": rec["title"], "spuId": rec["spuId"],
                   "slug": slug, "colors": rec["colors"]}, f,
                  indent=2, ensure_ascii=False)
    return rec


# ----------------------------- main -----------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--collection", default="leggings")
    ap.add_argument("--limit", type=int, default=0,
                    help="only process first N products (0 = all)")
    ap.add_argument("--workers", type=int, default=8,
                    help="parallel image downloads per product")
    ap.add_argument("--product-workers", type=int, default=4,
                    help="parallel products")
    ap.add_argument("--use-browser", action="store_true",
                    help="enable Playwright/Chromium fallback for blocked pages")
    ap.add_argument("--out", default="images")
    ap.add_argument("--report", default=REPORT)
    args = ap.parse_args()

    global OUT_ROOT
    OUT_ROOT = args.out
    os.makedirs(OUT_ROOT, exist_ok=True)

    print(f"[1] Enumerating collection '{args.collection}' ...")
    products = get_collection_products(args.collection)
    if args.limit:
        products = products[:args.limit]
    print(f"[2] Will process {len(products)} products\n")

    browser_page = None
    pw = browser = None
    if args.use_browser:
        from playwright.sync_api import sync_playwright
        pw = sync_playwright().start()
        browser = pw.chromium.launch(headless=True)
        bctx = browser.new_context(user_agent=UA,
                                   viewport={"width": 1366, "height": 900})
        browser_page = bctx.new_page()

    results = []
    t0 = time.time()
    # When using a single shared browser page, products must run serially.
    pworkers = 1 if args.use_browser else args.product_workers

    def run(prod):
        return process_product(prod, args.workers, args.use_browser, browser_page)

    if pworkers == 1:
        for idx, prod in enumerate(products, 1):
            rec = run(prod)
            results.append(rec)
            _print_progress(idx, len(products), rec)
    else:
        with cf.ThreadPoolExecutor(max_workers=pworkers) as ex:
            futs = {ex.submit(run, prod): prod for prod in products}
            for idx, fut in enumerate(cf.as_completed(futs), 1):
                rec = fut.result()
                results.append(rec)
                _print_progress(idx, len(products), rec)

    # ----- serial recovery pass for products throttled (HTTP 405/403) during
    #       the concurrent pass; one at a time with a short delay -----
    failed = [r for r in results if r["error"]]
    if failed:
        print(f"\n[3] Recovery pass for {len(failed)} failed products "
              f"(serial, gentle pacing)...")
        by_slug = {p["slug"]: p for p in products}
        for i, r in enumerate(failed, 1):
            prod = by_slug.get(r["slug"])
            if not prod:
                continue
            time.sleep(1.0)
            new = process_product(prod, max(2, args.workers // 2),
                                  args.use_browser, browser_page)
            # replace the old record in results
            for j, rr in enumerate(results):
                if rr["slug"] == new["slug"]:
                    results[j] = new
                    break
            _print_progress(i, len(failed), new)

    if browser:
        browser.close()
    if pw:
        pw.stop()

    # ----- report -----
    total_dl = sum(r["downloaded"] for r in results)
    total_skip = sum(r["skipped"] for r in results)
    failed_products = [r for r in results if r["error"]]
    products_with_failed_imgs = [r for r in results if r["failed_images"]]
    total_failed_imgs = sum(len(r["failed_images"]) for r in results)

    report = {
        "collection": args.collection,
        "products_processed": len(results),
        "total_images_downloaded": total_dl,
        "total_images_skipped_existing": total_skip,
        "total_failed_images": total_failed_imgs,
        "failed_products": [{"slug": r["slug"], "title": r["title"],
                              "error": r["error"]} for r in failed_products],
        "elapsed_sec": round(time.time() - t0, 1),
        "products": [{
            "slug": r["slug"], "title": r["title"], "spuId": r["spuId"],
            "source": r["source"], "num_colors": len(r["colors"]),
            "downloaded": r["downloaded"], "skipped": r["skipped"],
            "failed_images": len(r["failed_images"]),
            "images_total": r["downloaded"] + r["skipped"],
        } for r in results],
    }
    with open(args.report, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    print("\n" + "=" * 70)
    print(f"DONE in {report['elapsed_sec']}s")
    print(f"Products processed : {len(results)}")
    print(f"Images downloaded  : {total_dl}")
    print(f"Images skipped     : {total_skip} (already on disk)")
    print(f"Failed images      : {total_failed_imgs}")
    print(f"Failed products    : {len(failed_products)}")
    if failed_products:
        for r in failed_products:
            print(f"   !! {r['slug']}: {r['error']}")
    if products_with_failed_imgs:
        print("Products with some failed images:")
        for r in products_with_failed_imgs:
            print(f"   ~ {r['slug']}: {len(r['failed_images'])} failed")
    print(f"\nPer-product report written to {args.report}")


def _print_progress(idx, n, rec):
    tag = "OK " if not rec["error"] else "ERR"
    extra = f" ({rec['source']})" if rec["source"] != "http" else ""
    err = f"  <-- {rec['error']}" if rec["error"] else ""
    print(f"[{idx}/{n}] {tag} {rec['slug'][:55]:<55} "
          f"colors={len(rec['colors']):>2} dl={rec['downloaded']:>3} "
          f"skip={rec['skipped']:>3} fail={len(rec['failed_images'])}{extra}{err}")


if __name__ == "__main__":
    main()
