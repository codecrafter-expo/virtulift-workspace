# -*- coding: utf-8 -*-
"""Find competitor-brand wording in a product's MEDIA - in the alt text and in the pixels.

READ-ONLY. This tool never writes a metafield, a product, a theme file or a discount. It
downloads images to a cache directory, reads them, and prints a report. Nothing else.

WHY
Every Celeste legging PDP in this family was duplicated from a Halara source page, and the
donor's brand name came with it in three different places, each of which needs a different fix:

  1. MEDIA ALT TEXT - a data fix (productUpdate / fileUpdate). Measured 2026-10-08:
     140 of 140 bootcut alts read "Halara UltraSculpt(TM) High Waisted ... Bootcut Leggings - <colour>".
  2. THE PIXELS - not fixable by any script. The word is baked into the JPEG, so the file has to
     be re-rendered or replaced before the page can ship. This is why the tool OCRs.
  3. PRODUCT TEXT - title, description, metafields. Reported separately (--text), because it is a
     different owner and a different fix from the media.

A watermark or a brand name in a frame is also a rights problem, not only a copy problem: a
Celeste watermark does not mean Celeste owns the footage (see MEMORY: creative asset provenance).

OCR
Uses rapidocr_onnxruntime if it is importable, else pytesseract, else no OCR at all. It installs
NOTHING. With no OCR engine the tool still does the useful half: it lists EVERY image a human has to
eyeball, with the media id and a direct CDN URL, ordered by how much text-like structure each
one contains. That order is a reading order, not a shortlist - measured on the flare library,
the one image that really carries "Halara" ranked 40th of 113, because its card holds three
short lines while the dense infographics score far higher. Say in the report that the pixels
were not read, rather than implying they were cleared.

OCR is lossy. "Halara UltraSculpt" came back as "Halara | Uitra | Sculpt" in testing, so matching
is done on a normalised string and tolerates one wrong character per brand token. Every hit
carries the raw OCR text so a human can confirm it; treat a hit as a pointer, never as proof, and
treat a clean result as "nothing found at this resolution", not "clean".

    python tools/audit_pack_copy_claims.py                     # the five pack-family products
    python tools/audit_pack_copy_claims.py --product 7844806590515
    python tools/audit_pack_copy_claims.py --alt-only           # skip every download (fast)
    python tools/audit_pack_copy_claims.py --min-px 300 --ocr-width 900
    python tools/audit_pack_copy_claims.py --text               # also scan title/description/metafields
    python tools/audit_pack_copy_claims.py --json audit/data/defects/copy_claims.json
"""
import argparse
import io
import json
import os
import re
import sys
import time
import urllib.request

sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop",
                                "celeste-pdp-rebuild", "tools"))
from shopify_api import gql  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DEFECTS = os.path.join(ROOT, "audit", "data", "defects")
CACHE = os.path.join(os.environ.get("TEMP", os.path.join(ROOT, "audit", "data")), "celeste_media_cache")

# Global instruction: anything that loads the Celeste store identifies itself as CelesteQAbot, or
# Shopify counts the run as a real shopper. The CDN is not the storefront, but the images belong to
# the same shop and the tag costs nothing, so it goes on every request this tool makes.
QA_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
         "Chrome/141.0.0.0 Safari/537.36 "
         "(compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)")

# The pack family. Any product id works via --product; these are the five the audit covers.
PRODUCTS = [
    ("pack_straight_copy", 7999863226419, "UNLISTED pack copy - the straight pack page"),
    ("pack_plus_copy", 8003770712115, "UNLISTED pack copy - the 1X-4X pack page"),
    ("plus_donor_live", 7988999553075, "LIVE plus donor PDP"),
    ("flare_live", 7847409844275, "LIVE flare PDP"),
    ("bootcut_live", 7844806590515, "LIVE bootcut PDP"),
]

# Competitor / donor brands. "UltraSculpt" is NOT here: it is Celeste's own product line name,
# and flagging it would bury the one term that matters. "Halara UltraSculpt" is caught on Halara.
BRANDS = [
    "halara", "lululemon", "lulu lemon", "gymshark", "alo yoga", "vuori", "fabletics",
    "athleta", "aerie", "offline by aerie", "shein", "crz yoga", "sweaty betty",
    "set active", "buffbunny", "oner active", "popflex", "spanx", "skims", "torrid",
    "nike", "adidas", "under armour", "puma", "reebok", "true classic", "temu",
]
# Phrases that are not a brand but are still a donor fingerprint worth a look.
SUSPECT_PHRASES = ["made in china", "aliexpress", "dsers", "autods", "as seen on halara"]


# ---------------------------------------------------------------------------- matching
def norm(s):
    """Lowercase, drop everything that is not a letter or a space, squeeze spaces."""
    s = (s or "").lower().replace("™", " ").replace("®", " ")
    s = re.sub(r"[^a-z ]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def _within_one_edit(a, b):
    """True when a and b differ by at most one substitution/insertion/deletion."""
    if a == b:
        return True
    la, lb = len(a), len(b)
    if abs(la - lb) > 1:
        return False
    if la == lb:
        return sum(1 for x, y in zip(a, b) if x != y) == 1
    if la > lb:
        a, b, la, lb = b, a, lb, la
    for i in range(lb):
        if a == b[:i] + b[i + 1:]:
            return True
    return False


def brand_hits(text, fuzzy=True):
    """Brands found in text. fuzzy=True tolerates one wrong character per token (OCR noise)."""
    n = norm(text)
    if not n:
        return []
    words = n.split(" ")
    out = []
    for brand in BRANDS + SUSPECT_PHRASES:
        bt = brand.split(" ")
        if brand in n:
            out.append({"brand": brand, "match": "exact"})
            continue
        if not fuzzy or len(bt[0]) < 5:
            continue
        for i in range(len(words) - len(bt) + 1):
            if all(_within_one_edit(words[i + j], bt[j]) for j in range(len(bt))):
                out.append({"brand": brand, "match": "fuzzy", "as_read": " ".join(words[i:i + len(bt)])})
                break
    seen, uniq = set(), []
    for h in out:
        if h["brand"] not in seen:
            seen.add(h["brand"])
            uniq.append(h)
    return uniq


# ---------------------------------------------------------------------------- OCR engine
class Ocr(object):
    """rapidocr_onnxruntime -> pytesseract -> none. Installs nothing."""

    def __init__(self, enabled=True):
        self.kind, self._r, self._np, self._cv = None, None, None, None
        # numpy/cv2 load even with OCR disabled: text_density() needs them to RANK the
        # human-review list, which is the only output the no-OCR path has.
        try:
            import numpy as np
            import cv2
            self._np, self._cv = np, cv2
        except Exception:
            pass
        if not enabled:
            return
        try:
            from rapidocr_onnxruntime import RapidOCR
            self._r = RapidOCR()
            self.kind = "rapidocr_onnxruntime"
            return
        except Exception:
            pass
        try:
            import pytesseract
            from PIL import Image  # noqa: F401
            pytesseract.get_tesseract_version()
            self._r = pytesseract
            self.kind = "pytesseract"
        except Exception:
            self.kind = None

    @property
    def available(self):
        return self.kind is not None

    def read(self, raw):
        """bytes -> (text, n_boxes). Raises on an undecodable image."""
        if self.kind == "rapidocr_onnxruntime":
            arr = self._cv.imdecode(self._np.frombuffer(raw, self._np.uint8), self._cv.IMREAD_COLOR)
            if arr is None:
                raise ValueError("undecodable image")
            res, _ = self._r(arr)
            res = res or []
            return " | ".join(str(b[1]) for b in res), len(res)
        from PIL import Image
        im = Image.open(io.BytesIO(raw))
        txt = self._r.image_to_string(im)
        return txt.strip(), len([l for l in txt.splitlines() if l.strip()])


def text_density(raw, np_mod, cv_mod):
    """Count of horizontal, text-line-shaped runs in the image. Higher = more rendered text.

    Used only to RANK the human-eyeball list when there is no OCR engine, so it returns the raw
    count rather than a normalised score - a 0..1 scale saturates and every card ties at 1.0,
    which destroys the ordering that is the whole point. A rendered spec or fabric card scores in
    the hundreds; a model photo on a plain background scores in single digits.
    """
    if np_mod is None or cv_mod is None:
        return None
    arr = cv_mod.imdecode(np_mod.frombuffer(raw, np_mod.uint8), cv_mod.IMREAD_GRAYSCALE)
    if arr is None:
        return None
    h, w = arr.shape[:2]
    if max(h, w) > 900:
        s = 900.0 / max(h, w)
        arr = cv_mod.resize(arr, (int(w * s), int(h * s)), interpolation=cv_mod.INTER_AREA)
    grad = cv_mod.morphologyEx(arr, cv_mod.MORPH_GRADIENT,
                               cv_mod.getStructuringElement(cv_mod.MORPH_RECT, (3, 3)))
    _, bw = cv_mod.threshold(grad, 0, 255, cv_mod.THRESH_BINARY | cv_mod.THRESH_OTSU)
    closed = cv_mod.morphologyEx(bw, cv_mod.MORPH_CLOSE,
                                 cv_mod.getStructuringElement(cv_mod.MORPH_RECT, (9, 1)))
    cnts, _ = cv_mod.findContours(closed, cv_mod.RETR_EXTERNAL, cv_mod.CHAIN_APPROX_SIMPLE)
    hh, ww = arr.shape[:2]
    runs = 0
    for c in cnts:
        x, y, cw, ch = cv_mod.boundingRect(c)
        if 2 <= ch <= hh * 0.08 and cw >= ch * 2.5 and cw <= ww * 0.9:
            runs += 1
    return runs


# ---------------------------------------------------------------------------- Shopify reads
MEDIA_Q = """
query($id:ID!,$cursor:String){
  product(id:$id){
    id legacyResourceId handle title status onlineStoreUrl
    media(first:100, after:$cursor){
      pageInfo{ hasNextPage endCursor }
      nodes{ id alt mediaContentType
        ... on MediaImage{ image{ url width height } }
        ... on Video{ sources{ url } }
        ... on ExternalVideo{ originUrl } }
    }
  }
}
"""
TEXT_Q = """
query($id:ID!){ product(id:$id){ legacyResourceId handle title descriptionHtml
  metafields(first:150){ nodes{ namespace key type value } } } }
"""


def fetch_media(pid):
    cur, nodes, head = None, [], None
    while True:
        d = gql(MEDIA_Q, {"id": "gid://shopify/Product/%d" % pid, "cursor": cur})["product"]
        if d is None:
            raise SystemExit("no such product: %s" % pid)
        head = head or {k: d[k] for k in ("handle", "title", "status", "onlineStoreUrl")}
        nodes.extend(d["media"]["nodes"])
        if not d["media"]["pageInfo"]["hasNextPage"]:
            break
        cur = d["media"]["pageInfo"]["endCursor"]
    return head, nodes


def media_url(node):
    img = node.get("image") or {}
    if img.get("url"):
        return img["url"]
    srcs = node.get("sources") or []
    if srcs:
        return srcs[0].get("url")
    return node.get("originUrl")


def sized(url, width):
    if not url or "cdn.shopify.com" not in url:
        return url
    return url + ("&" if "?" in url else "?") + "width=%d" % width


def download(url, cache_name, timeout=60):
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, cache_name)
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return open(path, "rb").read()
    req = urllib.request.Request(url, headers={"User-Agent": QA_UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = r.read()
    with open(path, "wb") as f:
        f.write(raw)
    return raw


# ---------------------------------------------------------------------------- audit
def audit_product(pid, label, note, ocr, args):
    head, nodes = fetch_media(pid)
    print("\n" + "=" * 100)
    print("%s  %s  (%s)  id=%d  media=%d" % (label, head["handle"][:58], head["status"], pid, len(nodes)))
    print("    %s" % note)

    rows, alt_hits, pixel_hits, eyeball, skipped, errors = [], [], [], [], [], []
    t0 = time.time()
    for i, n in enumerate(nodes):
        mid = n["id"].rsplit("/", 1)[-1]
        url = media_url(n)
        img = n.get("image") or {}
        row = {"media_id": mid, "media_gid": n["id"], "type": n["mediaContentType"],
               "alt": n.get("alt") or "", "url": url,
               "width": img.get("width"), "height": img.get("height"),
               "alt_brand_hits": brand_hits(n.get("alt") or "", fuzzy=False)}
        if row["alt_brand_hits"]:
            alt_hits.append(row)

        longest = max(img.get("width") or 0, img.get("height") or 0)
        if args.alt_only or n["mediaContentType"] != "IMAGE":
            row["pixels"] = "not scanned"
        elif longest and longest < args.min_px:
            row["pixels"] = "skipped (%dpx, below --min-px %d)" % (longest, args.min_px)
            skipped.append(row)
        else:
            try:
                raw = download(sized(url, args.ocr_width), "%s_%s.img" % (pid, mid))
            except Exception as e:
                row["pixels"] = "download failed: %s" % str(e)[:120]
                errors.append(row)
                rows.append(row)
                continue
            row["density"] = text_density(raw, ocr._np, ocr._cv)
            if ocr.available:
                try:
                    txt, boxes = ocr.read(raw)
                    row["ocr_engine"] = ocr.kind
                    row["ocr_text"] = txt
                    row["ocr_boxes"] = boxes
                    hits = brand_hits(txt, fuzzy=True)
                    row["pixel_brand_hits"] = hits
                    row["pixels"] = "ocr"
                    if hits:
                        pixel_hits.append(row)
                except Exception as e:
                    row["pixels"] = "ocr failed: %s" % str(e)[:120]
                    errors.append(row)
            else:
                row["pixels"] = "no ocr engine - needs a human"
                eyeball.append(row)
        rows.append(row)
        if args.progress and (i + 1) % 20 == 0:
            print("      ... %d/%d  (%.0fs)" % (i + 1, len(nodes), time.time() - t0))

    print("    ALT TEXT : %d of %d media carry a competitor brand" % (len(alt_hits), len(nodes)))
    if alt_hits:
        brands = {}
        for r in alt_hits:
            for h in r["alt_brand_hits"]:
                brands[h["brand"]] = brands.get(h["brand"], 0) + 1
        print("               brands: %s" % json.dumps(brands))
        print("               e.g. media %s  alt=%r" % (alt_hits[0]["media_id"], alt_hits[0]["alt"][:90]))
    if args.alt_only:
        print("    PIXELS   : not scanned (--alt-only)")
    elif ocr.available:
        n_ocr = sum(1 for r in rows if r.get("pixels") == "ocr")
        print("    PIXELS   : OCR'd %d images with %s -> %d carry a competitor brand IN THE IMAGE"
              % (n_ocr, ocr.kind, len(pixel_hits)))
        for r in sorted(pixel_hits, key=lambda x: x["media_id"]):
            print("               CANNOT SHIP  media %s  %s" % (r["media_id"],
                  ", ".join(h["brand"] for h in r["pixel_brand_hits"])))
            print("                            alt=%r" % r["alt"][:70])
            print("                            url=%s" % r["url"])
            print("                            ocr=%r" % (r.get("ocr_text") or "")[:220])
    else:
        eyeball.sort(key=lambda r: -(r.get("density") or 0))
        print("    PIXELS   : NO OCR ENGINE INSTALLED - the pixels were NOT read.")
        print("               %d images need a human, most text-like first." % len(eyeball))
        print("               CALIBRATION, measured 2026-10-08: on the flare library (113 media)")
        print("               this heuristic put the ONE image that really carries 'Halara' at")
        print("               rank 40 of 113, score 8, because its card has three short lines while")
        print("               the dense infographics score 90-140. The order is a reading order, NOT")
        print("               a shortlist. Reviewing only the top of this list will miss the defect.")
        shown = eyeball if args.eyeball in (0, None) else eyeball[:args.eyeball]
        for r in shown:
            print("               text-runs=%-5s media %s  alt=%r"
                  % (r.get("density"), r["media_id"], r["alt"][:50]))
            print("                            %s" % r["url"])
        if len(shown) < len(eyeball):
            print("               ... %d more NOT listed (--eyeball %d). Pass --eyeball 0 for all."
                  % (len(eyeball) - len(shown), args.eyeball))
    if skipped:
        print("    skipped %d media under %dpx (swatches)" % (len(skipped), args.min_px))
    if errors:
        print("    %d errors: %s" % (len(errors), "; ".join(r["pixels"] for r in errors[:3])))

    return {"label": label, "note": note, "id": pid, "handle": head["handle"],
            "title": head["title"], "status": head["status"],
            "online_store_url": head["onlineStoreUrl"],
            "media_total": len(nodes),
            "alt_hit_count": len(alt_hits), "pixel_hit_count": len(pixel_hits),
            "needs_human_count": len(eyeball), "skipped_count": len(skipped),
            "error_count": len(errors),
            "ocr_engine": ocr.kind, "pixels_scanned": not args.alt_only,
            "alt_hits": alt_hits,
            "pixel_hits": pixel_hits,
            "needs_human": sorted(eyeball, key=lambda r: -(r.get("density") or 0)),
            "media": rows if args.full else None}


def audit_text(pid, label):
    d = gql(TEXT_Q, {"id": "gid://shopify/Product/%d" % pid})["product"]
    found = []
    for field, val in [("title", d["title"]), ("descriptionHtml", d["descriptionHtml"])]:
        for h in brand_hits(val or "", fuzzy=False):
            found.append({"field": field, "brand": h["brand"],
                          "excerpt": _excerpt(val, h["brand"])})
    for m in d["metafields"]["nodes"]:
        for h in brand_hits(m["value"] or "", fuzzy=False):
            found.append({"field": "%s.%s" % (m["namespace"], m["key"]), "brand": h["brand"],
                          "excerpt": _excerpt(m["value"], h["brand"])})
    print("\n    TEXT     : %s -> %d competitor-brand hits in title/description/metafields" % (label, len(found)))
    agg = {}
    for f in found:
        agg.setdefault(f["field"], set()).add(f["brand"])
    for k in sorted(agg):
        print("               %-40s %s" % (k, ", ".join(sorted(agg[k]))))
    return found


def _excerpt(s, brand, w=70):
    m = re.search(re.escape(brand), s or "", re.I)
    if not m:
        return (s or "")[:w]
    return re.sub(r"\s+", " ", (s or "")[max(0, m.start() - w):m.end() + w])


def main():
    ap = argparse.ArgumentParser(description="Competitor-brand audit of a product's media. Read-only.")
    ap.add_argument("--product", type=int, action="append",
                    help="product id (repeatable). Default: the five pack-family products.")
    ap.add_argument("--alt-only", action="store_true", help="alt text only; download nothing")
    ap.add_argument("--no-ocr", action="store_true", help="download and rank, but do not OCR")
    ap.add_argument("--min-px", type=int, default=300, help="skip media whose longest side is under this")
    ap.add_argument("--ocr-width", type=int, default=900, help="CDN width to fetch for OCR")
    ap.add_argument("--eyeball", type=int, default=0,
                    help="how many human-review candidates to list; 0 (the default) lists ALL of "
                         "them, because the text-density ranking is not reliable enough to be a "
                         "shortlist - see CALIBRATION in the output")
    ap.add_argument("--full", action="store_true", help="include every media row in the JSON")
    ap.add_argument("--text", action="store_true", help="also scan title/description/metafields")
    ap.add_argument("--progress", action="store_true", default=True)
    ap.add_argument("--json", default=os.path.join(DEFECTS, "copy_claims.json"))
    args = ap.parse_args()

    targets = ([(("product_%d" % p), p, "requested with --product") for p in args.product]
               if args.product else PRODUCTS)

    ocr = Ocr(enabled=not (args.no_ocr or args.alt_only))
    print("brands: %d terms | OCR engine: %s" % (len(BRANDS), ocr.kind or "NONE (pixels unread)"))
    print("cache : %s" % CACHE)

    out = {"_generated": time.strftime("%Y-%m-%dT%H:%M:%S"),
           "_tool": "tools/audit_pack_copy_claims.py",
           "_read_only": True,
           "_ocr_engine": ocr.kind,
           "_brands": BRANDS, "_suspect_phrases": SUSPECT_PHRASES,
           "products": []}
    for label, pid, note in targets:
        r = audit_product(pid, label, note, ocr, args)
        if args.text:
            r["text_hits"] = audit_text(pid, label)
        out["products"].append(r)

    print("\n" + "=" * 100)
    print("%-22s %6s %10s %12s %12s" % ("product", "media", "alt hits", "pixel hits", "need human"))
    for r in out["products"]:
        print("%-22s %6d %10d %12s %12d"
              % (r["label"], r["media_total"], r["alt_hit_count"],
                 r["pixel_hit_count"] if r["ocr_engine"] else "n/a", r["needs_human_count"]))
    if not ocr.available and not args.alt_only:
        print("\nNOTE: no OCR engine was available, so the PIXELS WERE NOT READ. The 'need human'")
        print("      column is a ranked eyeball list, not a result. Do not record these products as clean.")

    os.makedirs(os.path.dirname(args.json), exist_ok=True)
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    print("\nwrote %s" % args.json)


if __name__ == "__main__":
    main()
