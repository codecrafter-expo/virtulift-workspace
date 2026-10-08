#!/usr/bin/env python3
"""
sample_swatch_hex.py
Derive a representative hex per color by SAMPLING the actual Halara swatch/variant
image, rather than guessing from the color name. Output is measured, not fabricated.

Reads one or more Halara __NEXT_DATA__ JSON files, for each color picks the best
image (skcUrl preferred, else imgs[0]), extracts the dominant FABRIC color
(discarding near-white background, near-black, and skin-tone clusters), and writes:
  - pdp_swatch_hex_sampled.json   {colorLabel: "#RRGGBB"}
  - pdp_swatch_sample_review.csv  label, hex, image_url, confidence, runner_up
The CSV is for human QA: confidence='low' rows are the ones to eyeball.

Run locally (Halara CDN must be reachable). Deps: pip install pillow numpy requests
Usage: python sample_swatch_hex.py inputs/*.json --crop center --out out/
"""
import sys, os, json, glob, csv, io, argparse, colorsys, hashlib, time
import concurrent.futures as cf
from collections import Counter

def load_colors(path):
    d = json.load(open(path, encoding="utf-8"))
    try:
        b = d["props"]["pageProps"]["dataResult"]["props"]["reqGoodsBasicInfo"]
    except KeyError:
        return []
    out = []
    for c in b.get("colors", []):
        label = (c.get("label") or "").strip()
        url = c.get("skcUrl") or (c.get("imgs") or [None])[0]
        if label and url:
            out.append((label, url))
    return out

def is_skin(r, g, b):
    h, s, v = colorsys.rgb_to_hsv(r/255, g/255, b/255)
    return (0.02 <= h <= 0.11) and (0.18 <= s <= 0.68) and (v >= 0.40)

def dominant_hex(img, crop="center"):
    from PIL import Image
    img = img.convert("RGB")
    w, h = img.size
    if crop == "center":               # center 55% — fabric usually fills it
        cw, ch = int(w*0.55), int(h*0.55)
        img = img.crop(((w-cw)//2, (h-ch)//2, (w+cw)//2, (h+ch)//2))
    elif crop == "lower":               # lower-center — for full-body legging shots
        img = img.crop((int(w*0.25), int(h*0.45), int(w*0.75), int(h*0.92)))
    img.thumbnail((120, 120))
    pal = img.convert("P", palette=Image.ADAPTIVE, colors=12).convert("RGB")
    counts = Counter(pal.getdata())
    ranked = []
    for (r, g, b), n in counts.most_common():
        H, s, v = colorsys.rgb_to_hsv(r/255, g/255, b/255)
        if v > 0.92 and s < 0.12:       # near-white background
            continue
        if v < 0.06:                    # near-black void
            continue
        if is_skin(r, g, b):            # model skin
            continue
        ranked.append(((r, g, b), n, s))
    if not ranked:
        ranked = [(c, n, 0) for c, n in counts.most_common()]
    ranked.sort(key=lambda x: (x[1], x[2]), reverse=True)  # population, then saturation
    top = ranked[0]
    total = sum(n for _, n, _ in ranked)
    conf = "high" if total and top[1]/total > 0.45 else ("med" if total and top[1]/total > 0.25 else "low")
    runner = ranked[1][0] if len(ranked) > 1 else None
    return "#%02X%02X%02X" % top[0], conf, ("#%02X%02X%02X" % runner if runner else "")

def fetch(url):
    import requests
    from PIL import Image
    r = requests.get(url if url.startswith("http") else "https://"+url, timeout=20,
                     headers={"User-Agent": "Mozilla/5.0"})
    r.raise_for_status()
    return Image.open(io.BytesIO(r.content))

# --------------------------------------------------------------------------- #
# Importable pipeline API: disk-cached, bounded-concurrency sampling.
# (dominant_hex / is_skin / load_colors / fetch above are UNCHANGED.)
# --------------------------------------------------------------------------- #
def _cache_path(cache_dir, url, crop):
    key = hashlib.sha1(("%s|%s" % (crop, url)).encode("utf-8")).hexdigest()
    return os.path.join(cache_dir, key + ".json")


def _fetch_retry(url, timeout=20, retries=2, delay=0.0):
    last = None
    for attempt in range(retries + 1):
        try:
            if delay:
                time.sleep(delay)
            return fetch(url)
        except Exception as e:                      # noqa - retry transient
            last = e
            time.sleep(0.5 * (attempt + 1))
    raise last


def sample_one(label, url, crop="center", cache_dir=None,
               timeout=20, retries=2, delay=0.0):
    """Sample one color. Returns dict {label,hex,confidence,runner_up,image_url,
    error,cached}. Result cached on disk by (crop,url) so re-runs never refetch."""
    cp = _cache_path(cache_dir, url, crop) if cache_dir else None
    if cp and os.path.exists(cp):
        try:
            d = json.load(open(cp, encoding="utf-8"))
            d["label"] = label
            d["cached"] = True
            return d
        except Exception:
            pass
    try:
        hexv, conf, runner = dominant_hex(_fetch_retry(url, timeout, retries, delay), crop)
        d = {"label": label, "hex": hexv, "confidence": conf,
             "runner_up": runner, "image_url": url, "error": "", "cached": False}
    except Exception as e:                          # noqa
        d = {"label": label, "hex": "", "confidence": "ERROR",
             "runner_up": "", "image_url": url, "error": str(e)[:80], "cached": False}
    if cp:
        os.makedirs(cache_dir, exist_ok=True)
        keep = {k: d[k] for k in ("hex", "confidence", "runner_up", "image_url", "error")}
        try:
            json.dump(keep, open(cp, "w", encoding="utf-8"))
        except Exception:
            pass
    return d


def sample_products(json_paths, crop="center", out_dir=None, cache_dir=None,
                    workers=8, timeout=20, retries=2, delay=0.2,
                    crop_overrides=None, verbose=False):
    """Sample every color across json_paths. Returns {label: result-dict}.
    Bounded concurrency (workers); per-label crop override supported. Writes the
    raw artifacts pdp_swatch_hex_sampled.json + pdp_swatch_sample_review.csv when
    out_dir is given."""
    crop_overrides = crop_overrides or {}
    pairs = {}
    for f in [g for pat in json_paths for g in glob.glob(pat)] or json_paths:
        for label, url in load_colors(f):
            pairs.setdefault(label, url)            # first URL wins, dedupe by label
    items = sorted(pairs.items())

    def task(item):
        label, url = item
        return sample_one(label, url, crop_overrides.get(label, crop),
                          cache_dir, timeout, retries, delay)

    results = {}
    if workers and workers > 1:
        with cf.ThreadPoolExecutor(max_workers=workers) as ex:
            for d in ex.map(task, items):
                results[d["label"]] = d
                if verbose:
                    print("%-28s %s %s%s" % (d["label"], d["hex"] or "----",
                          d["confidence"], " (cache)" if d.get("cached") else ""))
    else:
        for it in items:
            d = task(it)
            results[d["label"]] = d
            if verbose:
                print("%-28s %s %s" % (d["label"], d["hex"] or "----", d["confidence"]))

    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        hexmap = {lbl: results[lbl]["hex"] for lbl, _ in items if results[lbl]["hex"]}
        json.dump(hexmap, open(os.path.join(out_dir, "pdp_swatch_hex_sampled.json"),
                  "w", encoding="utf-8"), indent=1, ensure_ascii=False, sort_keys=True)
        with open(os.path.join(out_dir, "pdp_swatch_sample_review.csv"),
                  "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["label", "hex", "image_url", "confidence", "runner_up"])
            for lbl, _ in items:
                d = results[lbl]
                w.writerow([lbl, d["hex"], d["image_url"], d["confidence"],
                            d["runner_up"] or d["error"]])
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs", nargs="+")
    ap.add_argument("--crop", choices=["center", "lower", "none"], default="center")
    ap.add_argument("--out", default=".")
    ap.add_argument("--cache", default=None, help="cache dir (re-runs skip refetch)")
    ap.add_argument("--workers", type=int, default=1)
    a = ap.parse_args()
    results = sample_products(a.inputs, crop=a.crop, out_dir=a.out,
                              cache_dir=a.cache, workers=a.workers, verbose=True)
    n = sum(1 for d in results.values() if d["hex"])
    print("\n%d colors sampled -> %s/pdp_swatch_hex_sampled.json" % (n, a.out))


if __name__ == "__main__":
    main()
