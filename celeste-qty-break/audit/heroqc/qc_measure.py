"""Measure every pack-hero render (read-only): background, count (waistband staircase), per-legging colour vs
Celeste's own photos, the kit's fit_to_site crop, and the widget tile framing at 390 / 1440.
Writes audit/heroqc/measure.json and overlays/<name>.png (ROIs drawn) - nothing outside audit/heroqc/."""
import os, json, importlib.util, hashlib
import numpy as np, cv2
from PIL import Image, ImageDraw
import heroqc_lib as L, stairs as S, refs as R

spec = importlib.util.spec_from_file_location("fit_to_site", os.path.join(L.KIT, "tools", "fit_to_site.py"))
FTS = importlib.util.module_from_spec(spec); spec.loader.exec_module(FTS)

TILE = {"390": {"w": 79.7, "h": 100.6, "bar": 25.0}, "1440": {"w": 130.9, "h": 165.4, "bar": 27.0}}
LIFT = 13.0
OVL = os.path.join(L.HERE, "overlays"); os.makedirs(OVL, exist_ok=True)
TGT_BG = L.srgb_to_lab(L.hex_rgb(L.BG_TARGET_HEX))
PROMPT_HEX = {"Almond Milk": "#D6D0BD", "Black": "#000000", "Blue Flower Gray": "#8A95A5", "Buckskin": "#B68D4C", "Carbon": "#263640",
              "Chocolate Torte": "#392D2F", "Dawn Brown": "#5C4033", "Deep Woodland Green": "#334531", "Hot Fudge": "#3E2723",
              "Mood Indigo": "#42516B", "Thick Earthy Brown": "#4E382A", "Volcanic Ash": "#5C5C5A"}


def slug(c):
    return c.lower().replace(" ", "-")


def hexs(lab):
    return "#%02X%02X%02X" % tuple(L.lab_to_srgb(np.asarray(lab, float)))


def r2(v, n=2):
    return [round(float(x), n) for x in v] if hasattr(v, "__len__") else round(float(v), n)


def compare(gen, ref):
    gen, ref = np.asarray(gen, float), np.asarray(ref, float)
    de = float(L.de2000(gen, ref))
    hue_only = float(L.de2000(np.array([ref[0], gen[1], gen[2]]), ref))   # L* matched: chroma + hue error only
    Lg, Cg, hg = L.lch(gen); Lr, Cr, hr = L.lch(ref)
    dh = (float(hg) - float(hr) + 540) % 360 - 180
    return {"dE00": round(de, 2), "dE00_hue_only": round(hue_only, 2), "dL": round(float(Lg - Lr), 2),
            "dC": round(float(Cg - Cr), 2), "dh_deg": round(dh, 1)}


def bg_stats(lab, rgb, mask):
    h, w = mask.shape; P = 32
    pts = {"TL": (0, 0), "TR": (0, w - P), "BL": (h - P, 0), "BR": (h - P, w - P),
           "T": (0, w // 2 - P // 2), "B": (h - P, w // 2 - P // 2), "L": (h // 2 - P // 2, 0), "R": (h // 2 - P // 2, w - P)}
    patches = {}
    for k, (y, x) in pts.items():
        pr = rgb[y:y + P, x:x + P].reshape(-1, 3).astype(float); pl = lab[y:y + P, x:x + P].reshape(-1, 3)
        m = pl.mean(0)
        patches[k] = {"hex": "#%02X%02X%02X" % tuple(int(round(v)) for v in pr.mean(0)), "lab": r2(m),
                      "L_sd": round(float(pl[:, 0].std()), 2), "dE00_vs_DEDDDB": round(float(L.de2000(m, TGT_BG)), 2)}
    pl = np.array([v["lab"] for v in patches.values()])
    dil = cv2.dilate(mask, np.ones((41, 41), np.uint8))
    bgm = dil == 0
    B = 48; grid = np.full((h // B, w // B), np.nan)
    for by in range(h // B):
        for bx in range(w // B):
            mm = bgm[by * B:(by + 1) * B, bx * B:(bx + 1) * B]
            if mm.mean() > 0.95:
                grid[by, bx] = np.median(lab[by * B:(by + 1) * B, bx * B:(bx + 1) * B][mm][:, 0])
    g = grid[~np.isnan(grid)]
    rowmed = np.nanmedian(grid, 1); colmed = np.nanmedian(grid, 0)
    gy, gx = grid.shape
    mid = grid[gy // 2 - 4:gy // 2 + 4]
    centre_band = np.concatenate([mid[:, :3].ravel(), mid[:, -3:].ravel()])
    corners = np.concatenate([grid[:3, :3].ravel(), grid[:3, -3:].ravel(), grid[-3:, :3].ravel(), grid[-3:, -3:].ravel()])
    allbg = lab[bgm]
    mean_lab = allbg.mean(0)
    return {"patches": patches,
            "patch_L_range": round(float(pl[:, 0].max() - pl[:, 0].min()), 2),
            "patch_max_dE00_between": round(float(max(L.de2000(a, b) for a in pl for b in pl)), 2),
            "bg_mean_hex": hexs(mean_lab), "bg_mean_lab": r2(mean_lab),
            "bg_dE00_vs_DEDDDB": round(float(L.de2000(mean_lab, TGT_BG)), 2),
            "bg_pixel_L_sd": round(float(allbg[:, 0].std()), 2),
            "interior_block_L_range": round(float(g.max() - g.min()), 2),
            "vertical_gradient_L": round(float(np.nanmax(rowmed) - np.nanmin(rowmed)), 2),
            "horizontal_gradient_L": round(float(np.nanmax(colmed) - np.nanmin(colmed)), 2),
            "mid_edges_minus_corners_L": round(float(np.nanmedian(centre_band) - np.nanmedian(corners)), 2)}


def fit_crop(path):
    """Run the kit's own fit() and recover its crop offset (asserted pixel-identical)."""
    im = Image.open(path).convert("RGB")
    out, notes, bg = FTS.fit(im)
    w, h = im.size
    box = FTS.garment_box(im, FTS.background(im))
    target_h = round(w / FTS.RATIO)
    top = box[1] - round(target_h * FTS.TOP_MARGIN)
    top = max(0, min(top, h - target_h))
    if box[3] > top + target_h - round(target_h * FTS.BOTTOM_CLEAR):
        top = max(0, min(h - target_h, box[3] - target_h + round(target_h * FTS.BOTTOM_CLEAR)))
    chk = im.crop((0, top, w, top + target_h))
    assert out.size == chk.size and np.array_equal(np.asarray(out), np.asarray(chk)), "crop replication mismatch"
    return out, notes, bg, box, top


def tile_geom(img_w, img_h, box, vp, custom=False):
    """Map a box in final-image px into the tile button (CSS px): cover, centred, lifted 13px (not for Custom Pack)."""
    t = TILE[vp]
    s = max(t["w"] / img_w, t["h"] / img_h)
    ox = (t["w"] - img_w * s) / 2
    oy = (t["h"] - img_h * s) / 2 - (0.0 if custom else LIFT)
    x0, y0, x1, y1 = [ox + s * box[0], oy + s * box[1], ox + s * box[2], oy + s * box[3]]
    bar_top = t["h"] - (0.0 if custom else t["bar"])
    return {"scale": round(s, 5), "box_css": r2([x0, y0, x1, y1], 1),
            "width_pct": round(100 * (x1 - x0) / t["w"], 1), "height_pct": round(100 * (y1 - y0) / t["h"], 1),
            "centre_dx_css": round((x0 + x1) / 2 - t["w"] / 2, 1),
            "top_css": round(y0, 1), "bottom_css": round(y1, 1), "bar_top_css": round(bar_top, 1),
            "gap_to_bar_css": round(bar_top - y1, 1) if not custom else None,
            "cut_top": bool(y0 < 0), "cut_left": bool(x0 < 0), "cut_right": bool(x1 > t["w"]),
            "under_bar": bool((not custom) and y1 > bar_top), "side_margin_css": r2([x0, t["w"] - x1], 1)}


def legging_rois(m, P):
    """Every legging is the same garment translated along the cascade, so calibrate the left-leg sampling box on
    legging 1 (its left edge is the group's own silhouette) and translate it by each waistband's step."""
    top, bot = S.profiles(m)
    w = (P[0][1] - P[0][0]) + 8
    Rk = [b + 4 for a, b, y in P]
    T = [y for a, b, y in P]
    x0, x1 = int(max(0, P[0][0] - 0.3 * w)), int(P[0][0] + 0.25 * w)
    H = float(bot[x0:x1].max() - T[0])
    ya, yb = int(T[0] + 0.16 * H), int(T[0] + 0.44 * H)
    band = m[ya:yb]
    xl = np.array([np.argmax(r) if r.any() else 10 ** 6 for r in band])      # legging 1 = leftmost garment
    xl_max = int(xl.max())
    roi1 = (xl_max + 6, ya, xl_max + 6 + 0.28 * w, yb)
    rois = []
    for k in range(len(P)):
        sx, sy = Rk[k] - Rk[0], T[k] - T[0]
        boxes = [(roi1[0] + sx, roi1[1] + sy, roi1[2] + sx, roi1[3] + sy)]
        if k == len(P) - 1:                                                     # front legging: its right leg too
            band_k = m[int(roi1[1] + sy):int(roi1[3] + sy)]
            xr = np.array([len(r) - 1 - np.argmax(r[::-1]) if r.any() else -1 for r in band_k])
            xr_min = int(xr.min())
            boxes.append((xr_min - 6 - 0.28 * w, roi1[1] + sy, xr_min - 6, roi1[3] + sy))
        rois.append([tuple(int(round(v)) for v in b) for b in boxes])
    steps = {"waistband_w": int(w), "legging_h": int(H),
             "dx": r2(np.diff(Rk).tolist(), 1) if len(P) > 1 else [], "dy": r2(np.diff(T).tolist(), 1) if len(P) > 1 else []}
    return rois, steps


def sample(lab, m, boxes):
    px, cover = [], []
    for x0, y0, x1, y1 in boxes:
        mm = m[y0:y1, x0:x1].astype(bool)
        cover.append(float(mm.mean()))
        px.append(lab[y0:y1, x0:x1][mm])
    px = np.concatenate(px)
    col, meta = R.robust_colour(px)
    meta["mask_cover"] = round(min(cover), 3)
    meta["median_lab"] = r2(np.median(px, 0))
    return col, meta


def ref_for(refs, product, colour):
    d = refs[product].get(slug(colour), {})
    prim = d.get("front") or d.get("ghost")
    return prim, d


def custom_bands(lab, m, ftop, fw, fh):
    """Custom Pack tile: cover, centred, NOT lifted. Live wordmark at ~13% and bold 'Custom Pack' at ~86% of the tile
    height: report how much of the bag/stack sits in each band and the clearance from the object to the band centres."""
    mf = m[ftop:ftop + fh]
    rows = np.nonzero(mf.any(1))[0]
    top_row, bot_row = int(rows.min()), int(rows.max())
    out = {"object_top_pct": round(100 * top_row / fh, 1), "object_bottom_pct": round(100 * bot_row / fh, 1)}
    for nm, (a, b) in {"wordmark_band_9_17pct": (0.09, 0.17), "label_band_81_91pct": (0.81, 0.91)}.items():
        ya, yb = int(a * fh), int(b * fh)
        out[nm] = {"object_px_share": round(float(mf[ya:yb].mean()), 4),
                   "band_L_sd": round(float(lab[ftop + ya:ftop + yb, :, 0].std()), 2)}
    out["clear_above_object_to_13pct"] = round(100 * top_row / fh - 13, 1)
    out["clear_below_object_to_86pct"] = round(86 - 100 * bot_row / fh, 1)
    return out


def measure(name, job, refs, out_overlay=True):
    path = os.path.join(L.DL, name)
    rgb = L.load_rgb(path); lab = L.srgb_to_lab(rgb)
    h, w, _ = rgb.shape
    m, d = S.garment_mask(lab, S.bg_ref_lab(lab))
    ys, xs = np.nonzero(m)
    gbox = [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1]
    res = {"file": name, "path": path, "size": [w, h], "md5": hashlib.md5(open(path, "rb").read()).hexdigest(),
           "job": job["job"], "product": job["product"], "pack": job["pack"], "expect": job["expect_leggings"],
           "colours_back_to_front": job["colours_back_to_front"]}
    res["background"] = bg_stats(lab, rgb, m)
    res["group_box_px"] = gbox
    res["group_box_pct"] = r2([100 * gbox[0] / w, 100 * gbox[1] / h, 100 * gbox[2] / w, 100 * gbox[3] / h], 1)
    custom = job["chat"] == "CUSTOM"
    out, notes, fbg, fbox, ftop = fit_crop(path)
    res["fit_to_site"] = {"final_size": list(out.size), "crop_top": int(ftop), "bg": "#%02x%02x%02x" % fbg,
                          "garment_box": list(fbox), "flags": notes}
    fw, fh = out.size
    gb_final = [gbox[0], gbox[1] - ftop, gbox[2], gbox[3] - ftop]
    fb_final = [fbox[0], fbox[1] - ftop, fbox[2], fbox[3] - ftop]
    res["group_box_final_px"] = gb_final
    res["tile"] = {vp: tile_geom(fw, fh, gb_final, vp, custom) for vp in TILE}
    res["tile_kitbox"] = {vp: tile_geom(fw, fh, fb_final, vp, custom) for vp in TILE}
    if custom:
        res["custom_bands"] = custom_bands(lab, m, ftop, fw, fh)
        return res
    top, bot = S.profiles(m)
    P = S.plateaus(top)
    res["count_detected"] = len(P)
    res["plateaus"] = [[a, b, round(y, 1)] for a, b, y in P]
    rois, steps = legging_rois(m, P)
    res["cascade"] = steps
    legs = []
    for k, boxes in enumerate(rois):
        col, meta = sample(lab, m, boxes)
        expc = job["colours_back_to_front"][k] if k < len(job["colours_back_to_front"]) else None
        e = {"index": k + 1, "expected": expc, "roi": boxes, "lab": r2(col), "hex": hexs(col), **meta}
        if expc:
            prim, allr = ref_for(refs, job["product"], expc)
            e["photo_ref"] = prim["file"]; e["photo_hex"] = prim["hex"]
            e["vs_photo"] = compare(col, prim["lab"])
            if "swatch" in allr:
                e["swatch_hex"] = allr["swatch"]["hex"]; e["vs_swatch"] = compare(col, allr["swatch"]["lab"])
            if "ghost" in allr and "front" in allr:
                e["ghost_hex"] = allr["ghost"]["hex"]; e["vs_ghost"] = compare(col, allr["ghost"]["lab"])
            e["vs_prompt_hex"] = compare(col, L.srgb_to_lab(L.hex_rgb(PROMPT_HEX[expc])))
        legs.append(e)
    res["leggings"] = legs
    pairs = []
    for i in range(len(legs)):
        for j in range(i + 1, len(legs)):
            a, b = legs[i], legs[j]
            same = a["expected"] == b["expected"]
            refd = None
            if not same:
                pa, _ = ref_for(refs, job["product"], a["expected"]); pb, _ = ref_for(refs, job["product"], b["expected"])
                refd = round(float(L.de2000(pa["lab"], pb["lab"])), 2)
            pairs.append({"i": i + 1, "j": j + 1, "same_colour": same,
                          "dE00_render": round(float(L.de2000(a["lab"], b["lab"])), 2), "dE00_refs": refd})
    res["pairs"] = pairs
    if out_overlay:
        im = Image.fromarray(rgb.copy()); dd = ImageDraw.Draw(im)
        cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        for c in cnts:
            dd.line([tuple(int(v) for v in p[0]) for p in c] + [tuple(int(v) for v in c[0][0])], fill=(0, 200, 255), width=1)
        for k, boxes in enumerate(rois):
            for b in boxes:
                dd.rectangle(b, outline=(255, 0, 0), width=3)
            dd.text((boxes[0][0] + 3, boxes[0][1] + 3), str(k + 1), fill=(255, 0, 0))
        for a, b, y in P:
            dd.line([(a, y), (b, y)], fill=(0, 255, 0), width=3)
        im.save(os.path.join(OVL, os.path.splitext(name)[0] + ".png"))
    return res


def all_items():
    items = []
    for j in L.load_jobs():
        nm = os.path.basename(j["output"])
        items.append((nm, j))
        if nm == "celeste-ultrasculpt-6pack-black-light.png":
            items.append(("celeste-ultrasculpt-6pack-black-light (1).png", j))
    return items


def measure_tc():
    """TC's own tiles through the same mask + tile mapping (no crop: they are already 4:5)."""
    tcdir = os.path.join(L.KIT, "refs", "true-classic")
    out = {}
    for f in ["tc-3pack-top-seller.jpg", "tc-pants-3pack-cascade.jpg", "tc-6pack-the-staple.jpg", "tc-6pack-black-navy-white.jpg", "tc-custom-pack-tile.png"]:
        im = Image.open(os.path.join(tcdir, f))
        if im.mode == "RGBA":
            flat = Image.new("RGB", im.size, (255, 255, 255)); flat.paste(im, mask=im.split()[3]); im = flat
        rgb = np.asarray(im.convert("RGB")); lab = L.srgb_to_lab(rgb)
        ref = S.bg_ref_lab(lab); m, _ = S.garment_mask(lab, ref, T=4.0)
        ys, xs = np.nonzero(m)
        h, w = m.shape
        gbox = [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1]
        custom = "custom" in f
        out[f] = {"size": [w, h], "bg_hex": hexs(ref),
                  "group_box_pct": r2([100 * gbox[0] / w, 100 * gbox[1] / h, 100 * gbox[2] / w, 100 * gbox[3] / h], 1),
                  "tile": {vp: tile_geom(w, h, gbox, vp, custom) for vp in TILE}}
    return out


if __name__ == "__main__":
    refs = R.all_refs()
    results = []
    for nm, job in all_items():
        r = measure(nm, job, refs)
        results.append(r)
        t = r["tile"]["390"]
        print("%-46s n=%s/%d grp w%.0f%% h%.0f%% top%.1f gap390 %s flags:%s" % (
            nm[8:54], r.get("count_detected", "-"), job["expect_leggings"], t["width_pct"], t["height_pct"], t["top_css"],
            t["gap_to_bar_css"], r["fit_to_site"]["flags"]))
    tc = measure_tc()
    for k, v in tc.items():
        t = v["tile"]["390"]
        print("TC %-34s w%.1f%% h%.1f%% top %.1f bottom %.1f gap %s grp%% %s bg %s" % (
            k, t["width_pct"], t["height_pct"], t["top_css"], t["bottom_css"], t["gap_to_bar_css"], v["group_box_pct"], v["bg_hex"]))
    json.dump({"refs": refs, "renders": results, "tc": tc}, open(os.path.join(L.HERE, "measure.json"), "w"), indent=1)
    print("wrote measure.json")
