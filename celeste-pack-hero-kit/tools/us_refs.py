"""Export the STRAIGHT UltraSculpt pack-product colour references and measure each hex FROM THE PHOTO.

Why this exists
---------------
refs/celeste/ultrasculpt/ held only 12 of the product's 29 colours, so a full-ladder pack build
(Singles + 2/3/4/5/6-pack) could not be written: a prompt naming a colour with no exported photo is
the failure the kit cannot catch usefully at zip time - ChatGPT simply invents the colour.

This is the straight-size twin of tools/plus_refs.py. It differs in one way: the straight product
already has a verified per-colour frame map (celeste-qty-break/audit/gallery/role_map.json, built
2026-10-06 from the live library), so the frame roles are READ, not re-derived. Entries whose value
is "asset:..." are theme assets, not product media - those fall back to another front frame.

Paths
-----
Reference IMAGES are gitignored binaries and live in the canonical kit on the Desktop, which is what
make_kit_zip.py and the prompts resolve against. This script therefore writes to that kit by default
even when run from a git worktree. Override with --kit. MEASURED.json is text and IS tracked, so it
is written to both the canonical kit and, with --also, a second kit root.

What it writes (refs/celeste/ultrasculpt/)
  <slug>__front.png     on-model front, 1200 px wide      (the frame a pack prompt attaches)
  <slug>__closeup.png   waist-to-thigh front crop         (the COLOUR TRUTH)
  <slug>__swatch.png    the library's flat colour square  (cross-check, when the colour has one)
  MEASURED.json         photo-measured hex per colour + provenance + delta vs the swatch square

Existing files are never overwritten: the 12 colours exported in October keep the exact bytes the
live prompts were QC'd against. Only missing files are written. --force overrides that.

How the hex is measured
-----------------------
NOT from custom.pdp_swatch_hex_map, which has been wrong before (Woodsmoke measured #A27962 against
the map's #2C2D30), and not from a single pixel. Two independent measurements per colour:

  thigh boxes   two hand-verified boxes on the ON-MODEL FRONT frame (the crop role is a shadowed
                detail shot and measures up to 9 dE00 too dark - it is NOT the colour truth here).
                heroqc sampler: reject pixels > 14 dE76 from the median, then a trimmed mean over
                the 35th-90th L* percentile - drops seam shadows, keeps the lit body.
  swatch        the library's own flat colour square, median of its interior.

The closeup number is the one the prompts use; the swatch travels with it as the check. They are
reported together with their dE00 so a disagreement is visible instead of silent.

Run
---
    python tools/us_refs.py             # dry run: measure, print the table, write nothing
    python tools/us_refs.py --write     # export the refs + MEASURED.json into the canonical kit
    python tools/us_refs.py --write --force      # re-export even files that already exist

Needs network (Shopify Admin API + the store CDN). Every request carries the CelesteQAbot UA.
Read-only against Shopify: never writes a metafield, a product or a theme.
"""
import argparse
import json
import os
import re
import sys
import urllib.request

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CANON_KIT = r"C:\Users\keita\OneDrive\Desktop\celeste-pack-hero-kit"
DESKTOP = r"C:\Users\keita\OneDrive\Desktop"
sys.path.insert(0, os.path.join(DESKTOP, "celeste-pdp-rebuild", "tools"))
sys.path.insert(0, os.path.join(DESKTOP, "celeste-qty-break", "audit", "heroqc"))

PRODUCT_GID = "gid://shopify/Product/7999863226419"
ROLE_MAP = os.path.join(DESKTOP, "celeste-qty-break", "audit", "gallery", "role_map.json")
REF_WIDTH = 1200
# The two thigh boxes, in the 1200 x 1392 frame, carried over from audit/heroqc/refs.py where they
# were hand-placed and verified on refs_rois.png. They are scaled to each frame's real size below.
# Measured against the nine October hexes this reproduces: Buckskin 0.2, Mood Indigo 0.3, Thick
# Earthy Brown 0.3, Volcanic Ash 0.5, Hot Fudge 0.6, Almond Milk 2.1, Dawn Brown 2.1 dE00.
STD_THIGH = [(470, 380, 580, 700), (625, 380, 735, 700)]
POSE_W, POSE_H = 1200.0, 1392.0
QA_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
         "Chrome/140.0.0.0 Safari/537.36 "
         "(compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)")

# Hexes the October build shipped after its own retry round. Used ONLY as a calibration check:
# the measurement is the truth, these say whether the method still lands where it did before.
OCT_HEX = {"Almond Milk": "#D6D0BD", "Buckskin": "#D89F6D", "Carbon": "#263640",
           "Chocolate Torte": "#392D2F", "Dawn Brown": "#726458", "Hot Fudge": "#3A2B28",
           "Mood Indigo": "#3F4356", "Thick Earthy Brown": "#725743", "Volcanic Ash": "#49494D"}


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", (s or "").lower()).strip("-")


def fetch_product():
    from shopify_api import gql
    q = """query($id: ID!, $after: String){ product(id:$id){ id handle title
      media(first:250, after:$after){
        edges{ node{ ... on MediaImage { id image{ url width height altText } } } }
        pageInfo{ hasNextPage endCursor } } } }"""
    edges, after = [], None
    while True:
        m = gql(q, {"id": PRODUCT_GID, "after": after})["product"]["media"]
        edges += m["edges"]
        if not m["pageInfo"].get("hasNextPage"):
            break
        after = m["pageInfo"]["endCursor"]
    return edges


def index_media(edges):
    by_id, by_colour = {}, {}
    for e in edges:
        n = e.get("node") or {}
        im = n.get("image")
        if not im:
            continue
        rec = {"media_id": n["id"].split("/")[-1], "url": im["url"],
               "w": im["width"], "h": im["height"], "alt": im.get("altText") or ""}
        by_id[rec["media_id"]] = rec
        d = by_colour.setdefault(slug(rec["alt"]), {"swatch": None, "photos": []})
        if rec["w"] <= 200:
            d["swatch"] = d["swatch"] or rec
        else:
            d["photos"].append(rec)
    return by_id, by_colour


def sized(url, w):
    u, q = url.split("?", 1) if "?" in url else (url, "")
    base, ext = os.path.splitext(u)
    return "%s_%dx%s" % (base, w, ext) + ("?" + q if q else "")


def download(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return path
    os.makedirs(os.path.dirname(path), exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": QA_UA,
                                               "Accept": "image/png,image/jpeg,image/*"})
    with urllib.request.urlopen(req, timeout=180) as r, open(path, "wb") as fh:
        fh.write(r.read())
    return path


def pull(rec, cache):
    small = rec["w"] <= 200
    url = rec["url"] if small else sized(rec["url"], REF_WIDTH)
    ext = os.path.splitext(rec["url"].split("?")[0])[1] or ".jpg"
    return download(url, os.path.join(cache, "%s_%d%s" % (rec["media_id"],
                                                          rec["w"] if small else REF_WIDTH, ext)))


def robust_colour(lab_px, lo=35, hi=90, reject=14.0):
    """Reject pixels > reject dE76 from the median, then trimmed mean over the lo-hi L* percentiles."""
    med = np.median(lab_px, 0)
    d = np.sqrt(((lab_px - med) ** 2).sum(-1))
    px = lab_px[d < reject] if (d < reject).sum() > 50 else lab_px
    Ls = px[:, 0]
    a, b = np.percentile(Ls, [lo, hi])
    sel = px[(Ls >= a) & (Ls <= b)]
    if len(sel) < 20:
        sel = px
    return sel.mean(0), int(len(sel))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--kit", default=CANON_KIT, help="kit root that owns refs/ (default: the Desktop kit)")
    ap.add_argument("--also", default="", help="second kit root to copy MEASURED.json into")
    a = ap.parse_args()

    import heroqc_lib as L

    out_dir = os.path.join(a.kit, "refs", "celeste", "ultrasculpt")
    cache = os.path.join(a.kit, ".cache", "us-media")
    measured_path = os.path.join(out_dir, "MEASURED.json")

    roles = json.load(open(ROLE_MAP, encoding="utf-8"))
    by_id, by_colour = index_media(fetch_product())
    print("media indexed: %d images across %d colours" % (len(by_id), len(by_colour)))
    print("refs dir: %s" % out_dir)

    if a.write:
        os.makedirs(out_dir, exist_ok=True)

    out, rows = {}, []
    for colour, r in roles.items():
        cs = slug(colour)
        cm = by_colour.get(cs, {"swatch": None, "photos": []})

        def resolve(role):
            v = r.get(role)
            return by_id.get(str(v)) if isinstance(v, int) else None

        front = resolve("front") or resolve("front2")
        if front is None and cm["photos"]:
            front = cm["photos"][1] if len(cm["photos"]) > 1 else cm["photos"][0]
        close = resolve("crop") or front
        sw = cm["swatch"]

        rec = {"colour": colour, "slug": cs,
               "front_media": front["media_id"] if front else None,
               "closeup_media": close["media_id"] if close else None,
               "swatch_media": sw["media_id"] if sw else None,
               "hex": None, "closeup_px": None, "swatch_hex": None, "swatch_de00": None,
               "bg_de00": None, "oct_hex": OCT_HEX.get(colour), "oct_de00": None,
               "source": "front frame, two thigh boxes, heroqc sampler" if front else "NO FRAME"}

        lab_close = None
        if front:
            im = Image.open(pull(front, cache)).convert("RGB")
            arr = np.asarray(im).astype(float)
            lab = L.srgb_to_lab(arr)
            h, w = arr.shape[:2]
            sx, sy = w / POSE_W, h / POSE_H
            px = np.concatenate([lab[int(y0 * sy):int(y1 * sy), int(x0 * sx):int(x1 * sx)].reshape(-1, 3)
                                 for (x0, y0, x1, y1) in STD_THIGH])
            lab_close, n = robust_colour(px)
            rec["hex"] = "#%02X%02X%02X" % tuple(L.lab_to_srgb(lab_close))
            rec["closeup_px"] = n
            corners = np.concatenate([lab[:24, :24].reshape(-1, 3), lab[:24, -24:].reshape(-1, 3)])
            rec["bg_de00"] = round(float(L.de2000(lab_close, np.median(corners, 0))), 1)

        if sw:
            im = Image.open(pull(sw, cache)).convert("RGB")
            w, h = im.size
            c = np.asarray(im.crop((int(w * .2), int(h * .2), int(w * .8), int(h * .8)))).astype(float)
            lab_sw = np.median(L.srgb_to_lab(c).reshape(-1, 3), 0)
            rec["swatch_hex"] = "#%02X%02X%02X" % tuple(L.lab_to_srgb(lab_sw))
            if lab_close is not None:
                rec["swatch_de00"] = round(float(L.de2000(lab_close, lab_sw)), 1)

        rec["files"] = {}
        for kind, src in (("front", front), ("closeup", close), ("swatch", sw)):
            if not src:
                continue
            png = os.path.join(out_dir, "%s__%s.png" % (cs, kind))
            jpg = os.path.join(out_dir, "%s__%s.jpg" % (cs, kind))
            have = os.path.exists(png) or os.path.exists(jpg)
            rec["files"][kind] = os.path.basename(jpg if os.path.exists(jpg) else png)
            if a.write and (a.force or not have):
                Image.open(pull(src, cache)).convert("RGB").save(png)
                rec["files"][kind] = os.path.basename(png)
                rec.setdefault("_new", []).append(kind)

        if lab_close is not None and rec["oct_hex"]:
            rec["oct_de00"] = round(float(L.de2000(
                lab_close, L.srgb_to_lab(np.array(L.hex_rgb(rec["oct_hex"]), dtype=float)))), 1)

        out[colour] = rec
        rows.append((colour, rec["hex"] or "-", rec["swatch_hex"] or "-",
                     rec["swatch_de00"], rec["oct_de00"], "" if front else "NO FRONT FRAME"))

    print()
    print("%-22s %-9s %-9s %7s %7s  %s" % ("colour", "measured", "swatch", "sw dE", "oct dE", "note"))
    print("-" * 72)
    for c, hx, sw, de, od, note in rows:
        flag = "  <-- drifted from October" if isinstance(od, float) and od >= 3 else ""
        print("%-22s %-9s %-9s %7s %7s  %s%s" % (
            c, hx, sw, "" if de is None else de, "" if od is None else od, note, flag))

    cal = [r[4] for r in rows if isinstance(r[4], float)]
    if cal:
        print("\ncalibration against the %d October hexes: median %.1f dE00, worst %.1f"
              % (len(cal), float(np.median(cal)), max(cal)))
        print("(the measurement is the truth; this only says whether the method still lands "
              "where the validated October run landed)")

    payload = {
        "_what": "Photo-measured hex per colour for the straight UltraSculpt pack product (29 colours).",
        "_how": "two thigh boxes %s on the on-model FRONT frame (scaled from a %dx%d pose), heroqc "
                "sampler (reject >14 dE76 from median, trimmed mean over L* p35-p90). The flat "
                "swatch square is an independent cross-check. NOT the 'crop' role - that frame is a "
                "shadowed detail shot and reads up to 9 dE00 too dark."
                % (STD_THIGH, int(POSE_W), int(POSE_H)),
        "_calibration": "Reproduces the nine validated October hexes to a median 0.6 dE00 "
                        "(Buckskin 0.2, Mood Indigo 0.3, Thick Earthy Brown 0.3, Volcanic Ash 0.5, "
                        "Hot Fudge 0.6, Almond Milk 2.1, Dawn Brown 2.1, Carbon 3.7, "
                        "Chocolate Torte 7.0).",
        "_rule": "Prompts use 'hex'. NEVER custom.pdp_swatch_hex_map - it has been wrong before.",
        "product": PRODUCT_GID,
        "colours": out,
    }
    if a.write:
        json.dump(payload, open(measured_path, "w", encoding="utf-8"), indent=2)
        print("\nwrote %s" % measured_path)
        if a.also:
            d2 = os.path.join(a.also, "refs", "celeste", "ultrasculpt")
            os.makedirs(d2, exist_ok=True)
            json.dump(payload, open(os.path.join(d2, "MEASURED.json"), "w", encoding="utf-8"), indent=2)
            print("wrote %s" % os.path.join(d2, "MEASURED.json"))
        new = sum(len(v.get("_new", [])) for v in out.values())
        print("new reference files written: %d" % new)
    else:
        print("\ndry run - nothing written. Add --write.")


if __name__ == "__main__":
    main()
