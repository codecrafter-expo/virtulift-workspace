#!/usr/bin/env python3
"""
build_matrixify.py  --  Turn the scraped Halara leggings data into a
Matrixify-ready Products import CSV (standard columns).

  * Image URLs are re-extracted live from each product page's __NEXT_DATA__
    (the originals weren't persisted) and the CDN URLs are used directly in
    Image Src / Variant Image, so Matrixify pulls them at import time.
  * Variants: Color only  (Option1 Name = Color).
  * Layout (Matrixify standard): one product spans multiple rows --
      - one variant row per color  (carries Variant Image = that color's hero)
      - one image row per image in the gallery (Image Src + Image Position)
    Product-level fields (Title, Body, Vendor, Tags, ...) appear on the
    product's first row only.

Run:  python build_matrixify.py            # full set from download_report.json
      python build_matrixify.py --limit 3  # quick test
"""
import argparse
import concurrent.futures as cf
import csv
import json
import os
import re
import time
import urllib.parse

import grab_images_js as g

ROOT = r"C:\Users\keita\OneDrive\Desktop\Claude Code"
REPORT = os.path.join(ROOT, "download_report.json")
OUT_CSV = os.path.join(ROOT, "halara_matrixify.csv")
VENDOR = "Celeste-L'Amour"          # rebrand for the duplicate products
HANDLE_PREFIX = "celeste-l-amour-"  # dup-handle convention
SKU_PREFIX = "CLA"                  # was HAL
INVENTORY_QTY = "1000"
# NOTE: size is NOT associated with a different image -- imagery is per-COLOR
# only. If a Color x Size grid is added later, all sizes of a color reuse that
# color's gallery / Variant Image (never duplicate images per size).

COLUMNS = [
    "Handle", "Title", "Body (HTML)", "Vendor", "Type", "Tags",
    "Published", "Status", "Command",
    "Option1 Name", "Option1 Value",
    "Variant SKU", "Variant Price", "Variant Inventory Qty",
    "Variant Inventory Policy", "Variant Inventory Tracker",
    "Variant Fulfillment Service", "Variant Requires Shipping",
    "Variant Taxable", "Variant Command",
    "Image Src", "Image Position", "Image Alt Text", "Variant Image",
]


def to_handle(slug):
    """Shopify-safe, brand-prefixed dup handle."""
    h = slug.lower()
    h = re.sub(r"[^a-z0-9]+", "-", h).strip("-")
    return HANDLE_PREFIX + (h or "product")


def parse_full(obj):
    """Return dict(title, price, colors[{label, skcId, price, images[]}]) or None."""
    try:
        basic = (obj["props"]["pageProps"]["dataResult"]["props"]
                 ["reqGoodsBasicInfo"])
    except Exception:
        return None
    if not basic:
        return None
    base_price = (basic.get("price") or basic.get("basePrice") or "").replace("$", "")
    title = (basic.get("title") or "").replace("�", "").strip()
    tags = basic.get("category4Name") or ""
    colors = []
    for c in basic.get("colors", []) or []:
        urls, seen = [], set()
        for im in c.get("imgs", []) or []:
            u = im.get("skcImageUrl") if isinstance(im, dict) else None
            if u and u not in seen:
                seen.add(u)
                urls.append(u)
        if not urls:
            continue
        cprice = (c.get("price") or base_price or "").replace("$", "")
        colors.append({
            "label": (c.get("label") or str(c.get("skcId"))).replace("�", "").strip(),
            "skcId": c.get("skcId"),
            "price": cprice,
            "images": urls,
        })
    if not colors:
        return None
    return {"title": title, "price": base_price, "tags": tags, "colors": colors}


def fetch_product(slug):
    url = g.BASE + "/products/" + urllib.parse.quote(slug, safe="-_./")
    html = g.http_get(url, retries=3)
    obj = g.extract_next_data(html)
    return parse_full(obj) if obj else None


def product_rows(slug, spu, data):
    """Yield Matrixify rows for one product."""
    handle = to_handle(slug)
    title = data["title"]
    rows = []
    pos = 1
    first = True
    for c in data["colors"]:
        label = c["label"]
        sku = f"{SKU_PREFIX}-{spu}-{c['skcId']}" if spu else f"{SKU_PREFIX}-{c['skcId']}"
        hero = c["images"][0]
        # ---- variant row (color) ----
        row = {col: "" for col in COLUMNS}
        row["Handle"] = handle
        if first:
            row["Title"] = title
            row["Body (HTML)"] = f"<p>{title}</p>"
            row["Vendor"] = VENDOR
            row["Type"] = "Leggings"
            row["Tags"] = data.get("tags") or "Leggings"
            row["Published"] = "TRUE"
            row["Status"] = "active"
            row["Command"] = "MERGE"
            first = False
        row["Option1 Name"] = "Color"
        row["Option1 Value"] = label
        row["Variant SKU"] = sku
        row["Variant Price"] = c["price"]
        row["Variant Inventory Qty"] = INVENTORY_QTY
        row["Variant Inventory Policy"] = "deny"
        row["Variant Inventory Tracker"] = "shopify"
        row["Variant Fulfillment Service"] = "manual"
        row["Variant Requires Shipping"] = "TRUE"
        row["Variant Taxable"] = "TRUE"
        row["Variant Command"] = "MERGE"
        row["Variant Image"] = hero
        row["Image Src"] = hero
        row["Image Position"] = str(pos)
        row["Image Alt Text"] = f"{title} - {label}"
        rows.append(row)
        pos += 1
        # ---- remaining gallery images for this color ----
        for u in c["images"][1:]:
            r = {col: "" for col in COLUMNS}
            r["Handle"] = handle
            r["Image Src"] = u
            r["Image Position"] = str(pos)
            r["Image Alt Text"] = f"{title} - {label}"
            rows.append(r)
            pos += 1
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--out", default=OUT_CSV)
    args = ap.parse_args()

    rep = json.load(open(REPORT, encoding="utf-8"))
    prods = [p for p in rep["products"] if p.get("images_total", 0) > 0]
    if args.limit:
        prods = prods[:args.limit]
    print(f"Building Matrixify CSV for {len(prods)} products...")

    results = {}
    failed = []

    def work(p):
        try:
            return p["slug"], p.get("spuId"), fetch_product(p["slug"])
        except Exception:
            return p["slug"], p.get("spuId"), None

    with cf.ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = {ex.submit(work, p): p for p in prods}
        for i, fut in enumerate(cf.as_completed(futs), 1):
            slug, spu, data = fut.result()
            if data:
                results[slug] = (spu, data)
            else:
                failed.append(slug)
            if i % 25 == 0:
                print(f"  {i}/{len(prods)} fetched ({len(failed)} failed so far)")

    # serial recovery for any failures (gentle)
    if failed:
        print(f"Recovery for {len(failed)} products (serial)...")
        spu_by_slug = {p["slug"]: p.get("spuId") for p in prods}
        still = []
        for slug in failed:
            time.sleep(2.0)
            try:
                data = fetch_product(slug)
            except Exception:
                data = None
            if data:
                results[slug] = (spu_by_slug.get(slug), data)
            else:
                still.append(slug)
        failed = still

    # write CSV in original product order
    all_rows = []
    total_imgs = total_variants = 0
    for p in prods:
        slug = p["slug"]
        if slug not in results:
            continue
        spu, data = results[slug]
        rws = product_rows(slug, spu, data)
        all_rows.extend(rws)
        total_variants += len(data["colors"])
        total_imgs += sum(len(c["images"]) for c in data["colors"])

    with open(args.out, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(all_rows)

    print("\n" + "=" * 64)
    print(f"Matrixify CSV written: {args.out}")
    print(f"Products  : {len(results)}")
    print(f"Variants  : {total_variants} (color rows)")
    print(f"Image refs: {total_imgs}")
    print(f"Total rows: {len(all_rows)}")
    if failed:
        print(f"Failed to fetch ({len(failed)}): {failed}")


if __name__ == "__main__":
    main()
