#!/usr/bin/env python3
"""
finalize.py  --  Finalize the Halara leggings scrape.

1. Serial recovery pass (concurrency=1) for every product still marked failed
   in download_report.json:
     - full browser-like headers (incl. Accept: text/html,...)
     - 3-5s random jitter delay between products
     - 3 retries per product, exponential backoff 5s / 15s / 30s
     - persistent failures (e.g. still 405) -> failed-final.txt
2. Print final summary.
3. Write halara_index.csv  (one row per color variant per product).
Nothing already on disk is re-downloaded (download_one skips existing files).
"""
import csv
import json
import os
import random
import time
import urllib.parse
import urllib.error

import grab_images_js as g

ROOT = r"C:\Users\keita\OneDrive\Desktop\Claude Code"
OUT_ROOT = os.path.join(ROOT, "images")
REPORT = os.path.join(ROOT, "download_report.json")
FAILED_FINAL = os.path.join(ROOT, "failed-final.txt")
CSV_PATH = os.path.join(ROOT, "halara_index.csv")
g.OUT_ROOT = OUT_ROOT

BACKOFFS = [5, 15, 30]          # waits before retry 1, 2, 3
IMG_EXTS = (".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp")


def fetch_colors_recovery(slug):
    """Fetch a product's colors with exponential backoff. Returns (title, colors)
    or raises the last error."""
    url = g.BASE + "/products/" + urllib.parse.quote(slug, safe="-_./")
    last = None
    for attempt in range(len(BACKOFFS) + 1):   # 1 initial + 3 retries
        try:
            html = g.http_get(url, retries=1)   # single try; we control backoff
            obj = g.extract_next_data(html)
            if obj:
                title, colors = g.parse_colors_from_next(obj)
                if colors:
                    return title, colors
            raise ValueError("no colors/images in page")
        except Exception as e:                  # noqa
            last = e
            if attempt < len(BACKOFFS):
                wait = BACKOFFS[attempt]
                print(f"      retry {attempt + 1}/{len(BACKOFFS)} after {wait}s "
                      f"({type(e).__name__}: {str(e)[:50]})")
                time.sleep(wait)
    raise last


def download_colors(slug, title, colors):
    """Save images for a recovered product. Serial, skips existing files."""
    prod_dir = os.path.join(OUT_ROOT, g.sanitize(slug, 100))
    os.makedirs(prod_dir, exist_ok=True)
    dl = skip = 0
    color_meta = {}
    for c in colors:
        clabel = g.sanitize(c["label"])
        cdir = os.path.join(prod_dir, clabel)
        os.makedirs(cdir, exist_ok=True)
        for i, u in enumerate(c["images"], 1):
            dest = os.path.join(cdir, f"{i:02d}{g.ext_from_url(u)}")
            try:
                res = g.download_one(u, dest)
                if res == "downloaded":
                    dl += 1
                else:
                    skip += 1
            except Exception as e:               # noqa
                print(f"        img fail: {e}")
        color_meta[clabel] = {"expected": len(c["images"]), "skcId": c["skcId"]}
    with open(os.path.join(prod_dir, "_meta.json"), "w", encoding="utf-8") as f:
        json.dump({"title": title, "slug": slug, "colors": color_meta}, f,
                  indent=2, ensure_ascii=False)
    return dl, skip, len(colors)


# --------------------------------------------------------------------------
def recovery_pass():
    with open(REPORT, encoding="utf-8") as f:
        report = json.load(f)
    failed = report.get("failed_products", [])
    print(f"[recovery] {len(failed)} products to recover\n")
    recovered, still_failed = [], []
    for idx, fp in enumerate(failed, 1):
        slug = fp["slug"]
        time.sleep(random.uniform(3, 5))        # jitter between products
        print(f"[{idx}/{len(failed)}] {slug[:60]}")
        try:
            title, colors = fetch_colors_recovery(slug)
            dl, skip, ncol = download_colors(slug, title, colors)
            print(f"      OK  colors={ncol} downloaded={dl} skipped={skip}")
            recovered.append(slug)
        except Exception as e:                   # noqa
            print(f"      FAILED permanently: {type(e).__name__}: {str(e)[:60]}")
            still_failed.append(slug)

    if still_failed:
        with open(FAILED_FINAL, "w", encoding="utf-8") as f:
            f.write("\n".join(still_failed) + "\n")
    elif os.path.exists(FAILED_FINAL):
        os.remove(FAILED_FINAL)
    return recovered, still_failed


# --------------------------------------------------------------------------
def count_color_images(color_dir):
    return sum(1 for fn in os.listdir(color_dir)
               if fn.lower().endswith(IMG_EXTS))


def build_csv(still_failed):
    rows = []
    products_ok = 0
    total_images = 0
    for entry in sorted(os.listdir(OUT_ROOT)):
        pdir = os.path.join(OUT_ROOT, entry)
        if not os.path.isdir(pdir):
            continue
        slug = entry
        meta_path = os.path.join(pdir, "_meta.json")
        if os.path.exists(meta_path):
            try:
                slug = json.load(open(meta_path, encoding="utf-8")).get("slug", entry)
            except Exception:
                pass
        prod_total = 0
        color_dirs = [d for d in sorted(os.listdir(pdir))
                      if os.path.isdir(os.path.join(pdir, d))]
        for cd in color_dirs:
            cdir = os.path.join(pdir, cd)
            n = count_color_images(cdir)
            prod_total += n
            total_images += n
            rows.append({
                "product_slug": slug,
                "color_name": cd,
                "image_count": n,
                "folder_path": cdir,
                "status": "ok" if n > 0 else "failed",
            })
        if prod_total > 0:
            products_ok += 1

    # add rows for products that never produced a folder
    for slug in still_failed:
        if not any(r["product_slug"] == slug for r in rows):
            rows.append({
                "product_slug": slug, "color_name": "", "image_count": 0,
                "folder_path": "", "status": "failed",
            })

    with open(CSV_PATH, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=["product_slug", "color_name",
                                          "image_count", "folder_path", "status"])
        w.writeheader()
        w.writerows(rows)
    return rows, products_ok, total_images


def folder_size_bytes(path):
    total = 0
    for dp, _, files in os.walk(path):
        for fn in files:
            try:
                total += os.path.getsize(os.path.join(dp, fn))
            except OSError:
                pass
    return total


def human(n):
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024:
            return f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} PB"


# --------------------------------------------------------------------------
if __name__ == "__main__":
    recovered, still_failed = recovery_pass()
    rows, products_ok, total_images = build_csv(still_failed)
    size = folder_size_bytes(OUT_ROOT)

    print("\n" + "=" * 70)
    print("FINAL SUMMARY  --  Halara 'leggings' collection")
    print("=" * 70)
    print(f"Products successfully downloaded : {products_ok}")
    print(f"Total images on disk             : {total_images}")
    print(f"Color-variant rows in index      : {len(rows)}")
    print(f"Recovered this pass              : {len(recovered)}")
    print(f"Total folder size                : {human(size)}")
    print(f"Location                         : {ROOT}")
    print(f"Index CSV                        : {CSV_PATH}")
    if still_failed:
        print(f"\nCould NOT recover ({len(still_failed)}) -> failed-final.txt:")
        for s in still_failed:
            print(f"   !! {s}")
    else:
        print("\nNo permanent failures. All products recovered.")
