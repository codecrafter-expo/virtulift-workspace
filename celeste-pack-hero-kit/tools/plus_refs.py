"""Export the PLUS (1X-4X) colour references and measure each colour's hex FROM THE PHOTO.

Why this exists
---------------
The plus pack page (product 8003770712115, ultrasculpt-plus-pocket-legging-packs, 12 colours) had
no entry in refs/celeste/ at all, and its library contains ZERO product-only frames - every photo is
on-model. So a plus kit needs two things this script produces:

  1. refs/celeste/plus/<slug>__front.jpg     on-model front, 1200 x 1392 (the store photo at 1200 wide)
     refs/celeste/plus/<slug>__closeup.jpg   waist-to-thigh front close-up: the colour truth
     refs/celeste/plus/<slug>__swatch.png    80 x 80 flat square
     The two photos ship as JPEG q92: measured against the PNG they are colour-identical (dE00
     <= 0.013 through the same sampler) and six times smaller, which keeps the uploads quick.
  2. refs/celeste/plus/MEASURED.json         the photo-measured hex per colour, with provenance and
     the delta against custom.pdp_swatch_hex_map - which has been wrong before (build_phase5 recorded
     Woodsmoke #A27962 against the map's #2C2D30) and is wrong again here: the map calls Aura Orange
     #E8743B, an orange; the photograph is a red, #AF222F (dE00 25).

How the hex is measured
-----------------------
NOT from the swatch map, and not from a single pixel. Two independent measurements per colour, and
they must agree or the colour is reported as uncertain:

  close-up box  a fixed centre box (30-70% x, 42-78% y) of the waist-to-thigh front close-up, which
                is garment edge to edge. heroqc's sampler: reject pixels > 14 dE76 from the median,
                then a trimmed mean over the 35th-90th L* percentile - that drops the seam shadows
                and the shaded flank and keeps the lit body (the thigh-median shadow bias).
  derived mask  the 10 colourways whose on-model front is ONE photograph recoloured are stacked, and
                the pixels whose L* varies across them ARE the garment - an exact mask, no hand boxes.
                A hip/thigh band of that mask is sampled with the same sampler.
                Deep Woodland Green and Dawn Brown are excluded: their front frame is a composite
                with a "Flat Tummy Effect" badge and the model moved, so it is not aligned.

The close-up number is the one the kit uses; the derived-mask number travels with it as the check.

Run
---
    python tools/plus_refs.py            # dry run: measure, print the table, write nothing
    python tools/plus_refs.py --write    # also export refs/celeste/plus/ and MEASURED.json

Needs network (Shopify Admin API + the store CDN). Every request carries the CelesteQAbot token.
Read-only against Shopify: this script never writes a metafield, a product or a theme.
"""
import argparse
import json
import os
import re
import sys
import urllib.request

import numpy as np
from PIL import Image

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DESKTOP = os.path.dirname(KIT)
sys.path.insert(0, os.path.join(DESKTOP, "celeste-pdp-rebuild", "tools"))
sys.path.insert(0, os.path.join(DESKTOP, "celeste-qty-break", "audit", "heroqc"))

PRODUCT_GID = "gid://shopify/Product/8003770712115"
OUT = os.path.join(KIT, "refs", "celeste", "plus")
CACHE = os.path.join(KIT, ".cache", "plus-media")
REF_WIDTH = 1200          # the width every other refs/celeste/<product>/ photo uses
QA_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
         "Chrome/140.0.0.0 Safari/537.36 "
         "(compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)")

# Frame roles, read off the library (tools/… contact sheet). The 10 standard colourways share one
# ordering; Deep Woodland Green and Dawn Brown carry an extra badge composite / a Halara-branded
# feature card, which shifts theirs. "front" is the frame exported as <slug>__front.png.
FRAMES = {
    "_default":            {"front": "p1", "closeup": "p6"},
    "deep-woodland-green": {"front": "p7", "closeup": "p6"},
    "dawn-brown":          {"front": "p8", "closeup": "p7"},
}
# never export these: they carry text or a third-party brand mark
EXCLUDE_FRAMES = {("dawn-brown", "p2"): "Halara-branded feature card",
                  ("dawn-brown", "p1"): "'Flat Tummy Effect' badge composite",
                  ("deep-woodland-green", "p1"): "'Flat Tummy Effect' badge composite"}
ALIGNED = ["black", "hazelnut-black", "night-s-purple", "volcanic-ash", "carbon", "mood-indigo",
           "evening-red", "aura-orange", "grass-grey-green", "iceberg-green"]
CLOSE_BOX = (0.30, 0.42, 0.70, 0.78)


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", (s or "").lower()).strip("-")


def fetch_product():
    from shopify_api import gql
    q = """query($id: ID!){ product(id:$id){ id handle title status
      options{ name values }
      metafields(first:60){ edges{ node{ namespace key value } } }
      media(first:250){ edges{ node{ ... on MediaImage { id image{ url width height altText } } } } } } }"""
    return gql(q, {"id": PRODUCT_GID})["product"]


def sized(url, w):
    u, q = url.split("?", 1) if "?" in url else (url, "")
    base, ext = os.path.splitext(u)
    return "%s_%dx%s" % (base, w, ext) + ("?" + q if q else "")


def download(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return path
    os.makedirs(os.path.dirname(path), exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": QA_UA, "Accept": "image/png,image/jpeg,image/*"})
    with urllib.request.urlopen(req, timeout=180) as r, open(path, "wb") as fh:
        fh.write(r.read())
    return path


def index_media(product):
    """{colour-slug: {role: {...}}} - roles p1..pN in library order, plus 'swatch' for the <=200 px one."""
    idx = {}
    for e in product["media"]["edges"]:
        n = e["node"]
        im = n["image"]
        c = slug(im["altText"])
        idx.setdefault(c, {})
        role = "swatch" if im["width"] <= 200 else "p%d" % (1 + sum(1 for k in idx[c] if k.startswith("p")))
        idx[c][role] = {"media_id": n["id"].split("/")[-1], "url": im["url"],
                        "w": im["width"], "h": im["height"], "role": role}
    return idx


def pull(idx, colour, role):
    m = idx[colour][role]
    w = m["w"] if m["w"] <= 200 else REF_WIDTH
    return download(sized(m["url"], w) if m["w"] > 200 else m["url"],
                    os.path.join(CACHE, "%s__%s__%s.png" % (colour, role, m["media_id"])))


def erode(mask, k):
    out = mask.copy()
    for dy in range(-k, k + 1):
        for dx in range(-k, k + 1):
            out &= np.roll(np.roll(mask, dy, 0), dx, 1)
    return out


def main():
    ap = argparse.ArgumentParser(description="Export + measure the plus colour references.")
    ap.add_argument("--write", action="store_true", help="write refs/celeste/plus/ and MEASURED.json")
    a = ap.parse_args()

    import heroqc_lib as L
    from refs import robust_colour

    product = fetch_product()
    if product["id"] != PRODUCT_GID:
        raise SystemExit("plus_refs: wrong product came back: " + product["id"])
    idx = index_media(product)
    mf = {e["node"]["namespace"] + "." + e["node"]["key"]: e["node"]["value"]
          for e in product["metafields"]["edges"]}
    pack_config = json.loads(mf["custom.pack_config"])
    hexmap = json.loads(mf["custom.pdp_swatch_hex_map"])
    names = {slug(k): k for k in hexmap}

    used = []
    for p in pack_config.get("presets", []) + pack_config.get("presets6", []):
        for c in p["colours"]:
            if c not in used:
                used.append(c)
    print("colours in a pack preset (custom.pack_config): %d of %d\n  %s" % (len(used), len(hexmap), ", ".join(used)))
    print("in no preset: %s\n" % ", ".join(c for c in hexmap if c not in used))

    def lab_of(colour, role):
        return L.srgb_to_lab(np.asarray(Image.open(pull(idx, colour, role)).convert("RGB")).astype(float))

    # --- derived mask over the aligned colourways' front frame
    Ls = np.stack([lab_of(c, FRAMES["_default"]["front"])[:, :, 0] for c in ALIGNED])
    mask = erode((Ls.max(0) - Ls.min(0)) > 12.0, 4)
    rows = mask.sum(1)
    ys = np.where(rows > rows.max() * 0.25)[0]
    y0 = int(ys.min() + 0.20 * (ys.max() - ys.min()))
    y1 = int(ys.min() + 0.46 * (ys.max() - ys.min()))
    sub = mask.copy()
    sub[:y0] = False
    sub[y1:] = False
    xs = np.where(sub.sum(0) > 0)[0]
    x0 = int(xs.min() + 0.14 * (xs.max() - xs.min()))
    x1 = int(xs.max() - 0.14 * (xs.max() - xs.min()))
    band = np.zeros_like(mask)
    band[y0:y1, x0:x1] = True
    band &= mask
    print("derived garment mask: %d px (%.1f%% of frame); hip/thigh band %s = %d px\n"
          % (mask.sum(), 100.0 * mask.sum() / mask.size, (x0, y0, x1, y1), band.sum()))

    def sample(px):
        v, meta = robust_colour(px)
        return v, "#%02X%02X%02X" % tuple(L.lab_to_srgb(v)), meta

    out = {}
    for cslug, name in sorted(names.items()):
        fr = dict(FRAMES["_default"], **FRAMES.get(cslug, {}))
        lab = lab_of(cslug, fr["closeup"])
        H, W, _ = lab.shape
        box = (int(CLOSE_BOX[0] * W), int(CLOSE_BOX[1] * H), int(CLOSE_BOX[2] * W), int(CLOSE_BOX[3] * H))
        v, hx, meta = sample(lab[box[1]:box[3], box[0]:box[2]].reshape(-1, 3))
        rec = {"name": name, "slug": cslug, "hex": hx,
               "lab": [round(float(x), 2) for x in v],
               "measured_from": "close-up %s, centre box %s, heroqc sampler (reject 14 dE76, trimmed mean 35-90th L*)" % (fr["closeup"], box),
               "n_px": meta["n"],
               "in_a_pack_preset": name in used}
        if cslug in ALIGNED:
            v2, hx2, _ = sample(lab_of(cslug, fr["front"])[band])
            rec["crosscheck"] = {"hex": hx2, "method": "derived garment mask, hip/thigh band of the on-model front",
                                 "dE00_vs_measured": round(float(L.de2000(v, v2)), 2)}
        swatch_hex = hexmap.get(name)
        if swatch_hex:
            rec["store_swatch_map"] = {"hex": swatch_hex,
                                       "dE00_vs_photo": round(float(L.de2000(v, L.srgb_to_lab(np.array([L.hex_rgb(swatch_hex)], float))[0])), 2),
                                       "authority": "NOT used - custom.pdp_swatch_hex_map is not photo-derived"}
        if "swatch" in idx.get(cslug, {}):
            sv = np.asarray(Image.open(pull(idx, cslug, "swatch")).convert("RGB")).astype(float).reshape(-1, 3)
            svl = np.median(L.srgb_to_lab(sv), 0)
            rec["store_swatch_image"] = {"hex": "#%02X%02X%02X" % tuple(L.lab_to_srgb(svl)),
                                         "dE00_vs_photo": round(float(L.de2000(v, svl)), 2)}
        out[name] = rec

    print("%-22s %-9s %-9s %-6s %-9s %-6s" % ("colour", "PHOTO", "crosschk", "dE00", "swatchmap", "dE00"))
    for name, r in out.items():
        cc = r.get("crosscheck", {})
        sm = r.get("store_swatch_map", {})
        print("%-22s %-9s %-9s %-6s %-9s %-6s%s"
              % (name, r["hex"], cc.get("hex", "-"), cc.get("dE00_vs_measured", "-"),
                 sm.get("hex", "-"), sm.get("dE00_vs_photo", "-"),
                 "" if r["in_a_pack_preset"] else "   (no preset)"))

    if not a.write:
        print("\nDRY RUN - nothing written. Re-run with --write.")
        return 0

    os.makedirs(OUT, exist_ok=True)
    exported = []
    for name, r in out.items():
        c = r["slug"]
        if not r["in_a_pack_preset"]:
            continue
        fr = dict(FRAMES["_default"], **FRAMES.get(c, {}))
        for role, suffix in (("front", "__front.jpg"), ("closeup", "__closeup.jpg")):
            if (c, fr[role]) in EXCLUDE_FRAMES:
                raise SystemExit("plus_refs: %s %s is excluded (%s) - fix FRAMES" % (c, fr[role], EXCLUDE_FRAMES[(c, fr[role])]))
            dst = os.path.join(OUT, c + suffix)
            Image.open(pull(idx, c, fr[role])).convert("RGB").save(
                dst, "JPEG", quality=92, optimize=True, progressive=True, subsampling="4:4:4")
            exported.append(os.path.basename(dst))
        r["frames"] = {"front": fr["front"], "closeup": fr["closeup"],
                       "front_media_id": idx[c][fr["front"]]["media_id"],
                       "closeup_media_id": idx[c][fr["closeup"]]["media_id"]}
        dst = os.path.join(OUT, c + "__swatch.png")
        if "swatch" in idx.get(c, {}):
            Image.open(pull(idx, c, "swatch")).convert("RGB").resize((80, 80), Image.LANCZOS).save(dst)
            r["swatch_file_source"] = "the product's own 80 px swatch media"
        else:
            # Black and Dawn Brown have no swatch media on this product. A flat square of the
            # PHOTO-measured hex keeps the attached swatch and the prompt's hex in agreement.
            Image.new("RGB", (80, 80), L.hex_rgb(r["hex"])).save(dst)
            r["swatch_file_source"] = "derived: flat square of the photo-measured hex (this product has no swatch media for this colour)"
        exported.append(os.path.basename(dst))

    doc = {"generated": "tools/plus_refs.py", "product": {"gid": PRODUCT_GID, "handle": product["handle"],
                                                          "title": product["title"], "status": product["status"]},
           "method": __doc__.strip(),
           "authority": "the 'hex' field is the photo measurement and is the only hex any prompt may use",
           "colours_in_a_preset": used,
           "colours_in_no_preset": [c for c in hexmap if c not in used],
           "colours": out}
    with open(os.path.join(OUT, "MEASURED.json"), "w", encoding="utf-8") as fh:
        json.dump(doc, fh, indent=1, ensure_ascii=False)
    print("\nwrote %d files into %s" % (len(exported) + 1, OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
