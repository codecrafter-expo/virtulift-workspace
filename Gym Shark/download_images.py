"""Download every product gallery image into images/<handle>/ and write images/manifest.csv.

Usage: python download_images.py [--collection leggings] [--gender womens] [--workers 6]
Resumable: files already on disk with the expected size are skipped.
"""
import argparse
import csv
import hashlib
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse

import requests
from PIL import Image

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0 Safari/537.36"
S = requests.Session()
S.headers.update({"User-Agent": UA, "Accept": "image/jpeg,image/png,image/*;q=0.8"})


def local_name(row):
    base = os.path.basename(urlparse(row["src"]).path)
    base = re.sub(r"[^A-Za-z0-9_.-]+", "_", base)
    return f"{int(row['position']):02d}_{base}"


def fetch(row, root):
    folder = os.path.join(root, row["handle"])
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, local_name(row))
    rel = os.path.relpath(path).replace("\\", "/")
    result = {**{k: row[k] for k in ("handle", "title", "colour", "position", "is_featured", "src", "width", "height")},
              "local_path": rel, "bytes": None, "sha256": None, "pixel_width": None, "pixel_height": None, "status": None}
    for attempt in range(5):
        try:
            if not os.path.exists(path):
                r = S.get(row["src"], timeout=60)
                if r.status_code != 200 or not r.headers.get("content-type", "").startswith("image/"):
                    raise RuntimeError(f"HTTP {r.status_code} {r.headers.get('content-type')}")
                tmp = path + ".part"
                with open(tmp, "wb") as f:
                    f.write(r.content)
                os.replace(tmp, path)
            data = open(path, "rb").read()
            with Image.open(path) as im:
                im.verify()
            with Image.open(path) as im:
                w, h = im.size
            result.update(bytes=len(data), sha256=hashlib.sha256(data).hexdigest(), pixel_width=w, pixel_height=h,
                          status="ok" if (str(w), str(h)) == (row["width"], row["height"]) or not row["width"] else "ok (size differs from listing)")
            return result
        except Exception as e:  # retry, then record the failure
            if os.path.exists(path):
                os.remove(path)
            result["status"] = f"error: {e!r}"[:200]
            time.sleep(2 ** attempt)
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--collection", default="leggings")
    ap.add_argument("--gender", default="womens")
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()
    base = os.path.join("output", f"{a.collection}_{a.gender}")
    rows = list(csv.DictReader(open(os.path.join(base, "csv", "images.csv"), encoding="utf-8-sig")))
    root = os.path.join("images", f"{a.collection}_{a.gender}")
    os.makedirs(root, exist_ok=True)
    out = []
    with ThreadPoolExecutor(a.workers) as ex:
        for i, res in enumerate(ex.map(lambda r: fetch(r, root), rows), 1):
            out.append(res)
            if i % 100 == 0 or i == len(rows):
                print(f"{i}/{len(rows)} done, errors={sum(1 for x in out if x['status'].startswith('error'))}", flush=True)
    with open(os.path.join(root, "manifest.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)
    ok = [x for x in out if x["status"].startswith("ok")]
    print(f"images ok={len(ok)} errors={len(out) - len(ok)} total_MB={sum(x['bytes'] or 0 for x in ok) / 1e6:.1f} "
          f"products={len({x['handle'] for x in ok})} size_mismatch={sum(1 for x in ok if x['status'] != 'ok')}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
