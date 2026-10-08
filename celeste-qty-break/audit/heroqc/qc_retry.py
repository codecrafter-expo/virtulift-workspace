"""Retry QC (2026-10-06) for the 5 regenerated pack heroes, Downloads/<name>-v2.png (retry.json jobs).

Same method as phase 1 (qc.json): qc_measure.measure() unchanged - background patches, waistband-staircase count, the
refs.py sampler on every legging vs Celeste's photo / swatch, the kit's fit_to_site crop and the clx-pack tile mapping
at 390 / 1440 (cover into the 0.79 button, lifted 13px, Customize bar 25/27px) - and the SAME verdict rule
(qc_verdict.__doc__). Added: an order check (best one-to-one assignment of the measured colours to the job's colour
list), a stray-mark scan of the background (text, specks), and each image's group size against the phase-1 tiles it
sits beside in the widget grid. Writes qc_retry.json, overlays/<name>-v2.png and retry_tiles_sheet.png - nothing
outside audit/heroqc/ (reads Downloads and the kit)."""
import hashlib, itertools, json, os, re
import numpy as np, cv2
from PIL import Image, ImageDraw
import heroqc_lib as L, qc_measure as Q, refs as R, stairs as S, tilesim as T, qc_verdict as QV, sheets as SH

HERE = L.HERE
M = json.load(open(os.path.join(HERE, "measure.json")))
QC = json.load(open(os.path.join(HERE, "qc.json")))
P1 = {r["file"]: r for r in M["renders"]}
P1V = {i["file"]: i for i in QC["images"]}
RETRY_JOBS = json.load(open(os.path.join(L.KIT, "retry.json"), encoding="utf-8"))["jobs"]
TILES = os.path.join(L.KIT, "outputs", "tiles")
RULE = QV.__doc__.split("Colour rule used for the verdicts")[1].strip()
PROD = {"ultrasculpt": "us", "scrunch": "sc"}
BLACK_LIGHT_SHIPPED = "celeste-ultrasculpt-6pack-black-light (1).png"      # the raw BUILD shipped (md5 2d6f51cc68)
FRAME_TOL = 5.0          # % of the tile: ~5 CSS px at 390 - smaller than that is not visible side by side

# ---- visual review of the full-res renders + the simulated tiles (retry_tiles_sheet.png), one entry per file ----
REVIEW = {
    "celeste-ultrasculpt-3pack-earth-v2.png": (
        "Clean: 3 UltraSculpt leggings (V waistband, side pockets, smooth front), flat bg, no text. Dawn Brown is now the "
        "greyish taupe of the photo (hue-only 0.2, was 6.1 warm cocoa) but lighter (+9.5 L*); Hot Fudge a dark chocolate "
        "(4.1 from the swatch, +11 L* vs the darker on-model photo); Almond Milk cream. Framing on the US 3-pack norm."),
    "celeste-ultrasculpt-6pack-classic-v2.png": (
        "Clean: 6 leggings, Black x2 / Carbon x2 / Almond Milk x2, pockets + V waistband. Carbon now reads navy-slate "
        "(C* 6.5 = 75% of the photo's, 8.6-9.9 from the Blacks; was C* 3.0 charcoal); Almond Milk cream (L* 85-90, was "
        "beige). Group smaller than the row-1 Staple / Black + Almond tiles (56% vs 67-68% tall at 390): visible only "
        "side by side, same as the shipped All Black (58%)."),
    "celeste-ultrasculpt-6pack-earth-v2.png": (
        "Clean: 6 leggings dark to light, pockets + V waistband. Every phase-1 failure fixed: Hot Fudge brown not rust "
        "(hue-only 3.5, was 8.0), Thick Earthy Brown caramel not too dark (+6 L*, was -13), Dawn Brown taupe (hue-only "
        "2.3, was 8.5), Almond Milk cream (L* 84.5, was 75), Hot Fudge vs Thick Earthy Brown 14.3 apart (was 6.6). The "
        "browns all render a shade lighter (+4..+12 L*). Legs 1-2 are two close dark browns, as the real colours are (refs "
        "6.0 apart): leg 2 is clearly Hot Fudge (hue-only 3.5 vs 6.4-6.7 to Chocolate Torte); leg 1 is the darker, greyer, "
        "mauve one, which is how the attached Chocolate Torte swatch differs from Hot Fudge's - order reads right. Same "
        "smaller group as Classic."),
    "celeste-scrunch-3pack-top-seller-v2.png": (
        "Clean: 3 leggings, V waistband + pockets, flat bg, no text. Mood Indigo is now indigo, not light denim (dE 4.3, "
        "was 9.6; +5 L*); Hot Fudge brown, not chestnut (hue-only 1.5, was 7.0). Group 2-3 px narrower/shorter than its "
        "SC 3-pack neighbours at 390 - not visible."),
    "celeste-scrunch-6pack-staple-v2.png": (
        "Clean: 6 different colours in order, V waistband + pockets. Carbon navy (C* 8.2 vs photo 8.0, was 3.7 "
        "charcoal) and 10 dE from Mood Indigo; Mood Indigo a shade lighter than the photo (+8 L*, hue-only 1.4 - like "
        "the shipped US 3-pack Top Seller's); Volcanic Ash charcoal (L* 35, darker than every phase-1 VA). Group as "
        "wide as its neighbours, flatter diagonal (57% vs 61-62% tall), each legging slightly larger - in line."),
}


def short(f):
    return SH.short(f.replace("-v2.png", ".png")) + (" v2" if f.endswith("-v2.png") else "")


def tile_name(product, final_or_output):
    rest = os.path.splitext(os.path.basename(final_or_output))[0].split("-", 2)[2]
    return "clx-pack-%s-%s.jpg" % (PROD[product], rest)


def prompt_hexes(job):
    """The corrected kit hexes exactly as the retry prompt sent them: '1. Colour (#RRGGBB) - ...'."""
    return {m.group(1): m.group(2) for m in re.finditer(r"^\d+\. (.+?) \((#[0-9A-Fa-f]{6})\)", job["prompt"], re.M)}


def best_ref(e):
    vals = [("photo", e["vs_photo"])] + ([("swatch", e["vs_swatch"])] if e.get("vs_swatch") else []) + \
           ([("ghost", e["vs_ghost"])] if e.get("vs_ghost") else [])
    k, v = min(vals, key=lambda kv: kv[1]["dE00"])
    return k, v


def rule_checks(r, refs, product):
    """The qc.json rule, clause by clause. Returns (regenerate reasons, note reasons, per-legging table)."""
    regen, notes, table = [], [], []
    for e in r["leggings"]:
        c = e["expected"]
        hp = e["vs_photo"]["dE00_hue_only"]
        hs = e["vs_swatch"]["dE00_hue_only"] if e.get("vs_swatch") else None
        hue_rule = min(hp, hs) if hs is not None else hp               # >= 6 against the photo AND the swatch
        bk, bv = best_ref(e)
        Lg, Cg, hg = L.lch(e["lab"])
        row = {"index": e["index"], "colour": c, "hue_only_rule_value": round(float(hue_rule), 2),
               "best_ref": bk, "best_ref_dE00": bv["dE00"], "dL_vs_photo": e["vs_photo"]["dL"],
               "dL_vs_swatch": e["vs_swatch"]["dL"] if e.get("vs_swatch") else None}
        if hue_rule >= 6:
            regen.append("legging %d %s: hue/chroma error %.1f vs photo%s (>= 6)" % (e["index"], c, hp, " and %.1f vs swatch" % hs if hs is not None else ""))
        if c == "Carbon":
            prim, _ = Q.ref_for(refs, product, c)
            Cp = float(L.lch(prim["lab"])[1])
            row["chroma_vs_photo"] = [round(float(Cg), 2), round(Cp, 2), round(float(Cg) / Cp, 2)]
            if Cg < 0.5 * Cp:
                regen.append("legging %d Carbon: chroma %.1f under half the photo's %.1f (charcoal, not navy)" % (e["index"], Cg, Cp))
        if c == "Almond Milk":
            row["L"] = round(float(Lg), 1)
            if Lg < 78:
                regen.append("legging %d Almond Milk: L* %.1f < 78 (greige, not cream)" % (e["index"], Lg))
        if bv["dE00"] >= 5:
            notes.append("legging %d %s: best-ref dE00 %.1f (%s), dL %+.1f vs photo%s, hue-only %.1f - a shade %s, same colour" % (
                e["index"], c, bv["dE00"], bk, e["vs_photo"]["dL"],
                (", %+.1f vs swatch" % e["vs_swatch"]["dL"]) if e.get("vs_swatch") else "", hue_rule,
                "lighter" if e["vs_photo"]["dL"] > 0 else "darker"))
        table.append(row)
    for p in r["pairs"]:                                                # phase 1: 'browns' clause, applied to every pair
        if not p["same_colour"] and p["dE00_render"] < 7 and (p["dE00_refs"] or 0) > 12:
            a, b = r["leggings"][p["i"] - 1]["expected"], r["leggings"][p["j"] - 1]["expected"]
            regen.append("%s vs %s only %.1f apart (refs %.1f)" % (a, b, p["dE00_render"], p["dE00_refs"]))
    return regen, notes, table


ORDER_TOL = 2.0         # total dE00: an order that beats the expected one by less is a near-tie, not a swap (one
                        # colour's own photo and swatch disagree by up to 7.0 dE00 - Chocolate Torte)


def order_check(r, refs, product):
    """Minimum-cost one-to-one assignment of the measured colours to the job's list (cost = dE00 to the nearest Celeste
    ref of that colour). A swap fails only if the expected order costs >= ORDER_TOL more; for a near-tie the swapped
    pair is also tested relatively: does (render i - render j) point the same way as (ref i - ref j)?"""
    legs = r["leggings"]
    exp = [e["expected"] for e in legs]
    cands = sorted(set(exp))
    cost = {}
    for k, e in enumerate(legs):
        for c in cands:
            _, d = Q.ref_for(refs, product, c)
            cost[(k, c)] = min(float(L.de2000(e["lab"], v["lab"])) for v in d.values())
    scored = sorted((sum(cost[(k, c)] for k, c in enumerate(p)), p) for p in set(itertools.permutations(exp)))
    best = list(scored[0][1])
    c_exp = sum(cost[(k, c)] for k, c in enumerate(exp))
    excess = c_exp - scored[0][0]
    out = {"expected": exp, "best_assignment": best, "cost_expected": round(c_exp, 2), "cost_best": round(scored[0][0], 2),
           "excess_of_expected": round(excess, 2), "tolerance": ORDER_TOL,
           "nearest_ref_per_legging": [min(cands, key=lambda c: cost[(k, c)]) for k in range(len(legs))],
           "status": "ok" if best == exp else ("near-tie" if excess < ORDER_TOL else "swapped")}
    out["matches_expected"] = out["status"] != "swapped"
    if best != exp:
        ties = []
        swapped = [k for k in range(len(legs)) if best[k] != exp[k]]
        for a, b in itertools.combinations(swapped, 2):
            _, ra = Q.ref_for(refs, product, exp[a]); _, rb = Q.ref_for(refs, product, exp[b])
            dv = np.asarray(legs[a]["lab"]) - np.asarray(legs[b]["lab"])
            rel = {}
            for kind in sorted(set(ra) & set(rb)):
                rv = np.asarray(ra[kind]["lab"]) - np.asarray(rb[kind]["lab"])
                rel[kind] = {"cos": round(float(dv @ rv / np.linalg.norm(dv) / np.linalg.norm(rv)), 2),
                             "refs_dE00": round(float(L.de2000(ra[kind]["lab"], rb[kind]["lab"])), 2)}
            ties.append({"legging_a": a + 1, "colour_a": exp[a], "legging_b": b + 1, "colour_b": exp[b],
                         "render_dE00": round(float(L.de2000(legs[a]["lab"], legs[b]["lab"])), 2),
                         "relative_vs_refs": rel,
                         "cost": {("leg%d->%s" % (k + 1, c)): round(cost[(k, c)], 2) for k in (a, b) for c in (exp[a], exp[b])}})
        out["swapped_pairs"] = ties
    return out


def stray_marks(path):
    """Text / specks: background pixels > 6 dE76 off the edge colour, >= 31px away from the garments, blobs >= 12 px."""
    lab = L.srgb_to_lab(L.load_rgb(path))
    m, d = S.garment_mask(lab, S.bg_ref_lab(lab))
    far = cv2.dilate(m, np.ones((31, 31), np.uint8)) == 0
    n, _, st, _ = cv2.connectedComponentsWithStats(((d > 6) & far).astype(np.uint8), 8)
    areas = sorted((int(st[i, cv2.CC_STAT_AREA]) for i in range(1, n)), reverse=True)
    return {"blobs_ge_12px": sum(a >= 12 for a in areas), "largest_px": areas[0] if areas else 0}


def tiers():
    out = {}
    for j in L.load_jobs():
        if j["chat"] != "CUSTOM":
            out.setdefault(j["chat"], []).append(j)
    return out


def shipped_file(j):
    nm = os.path.basename(j["output"])
    return BLACK_LIGHT_SHIPPED if nm == "celeste-ultrasculpt-6pack-black-light.png" else nm


def size_metrics(r):
    fh = r["fit_to_site"]["final_size"][1]
    t3, t14 = r["tile"]["390"], r["tile"]["1440"]
    return {"tile390_w_pct": t3["width_pct"], "tile390_h_pct": t3["height_pct"], "tile390_gap_px": t3["gap_to_bar_css"],
            "tile1440_gap_px": t14["gap_to_bar_css"], "legging_h_pct_of_tile": round(100 * r["cascade"]["legging_h"] / fh, 1),
            "render_group_h_pct": round(r["group_box_pct"][3] - r["group_box_pct"][1], 1)}


def grid_slot(i):
    """clx-pack renderTiles: preset 1, the Custom Pack tile, presets 2-3, then '+'; presets 4+ only after '+'."""
    return {"row": 1, "col": 1} if i == 0 else ({"row": 1, "col": i + 2} if i < 3 else {"row": 2, "col": i - 2})


def size_vs_neighbours(r, job_p1, tier_jobs, retry_finals):
    mine = size_metrics(r)
    neigh = []
    for i, j in enumerate(tier_jobs):
        if j["final"] in retry_finals:
            continue
        f = shipped_file(j)
        neigh.append({"file": f, "slot": grid_slot(i), "verdict": P1V[f]["verdict"], **size_metrics(P1[f])})
    def stat(k):
        v = [n[k] for n in neigh]
        return {"min": min(v), "median": round(float(np.median(v)), 1), "max": max(v)}
    hs, ws, lg = stat("tile390_h_pct"), stat("tile390_w_pct"), stat("legging_h_pct_of_tile")
    dh_med = round(mine["tile390_h_pct"] - hs["median"], 1)
    dw_med = round(mine["tile390_w_pct"] - ws["median"], 1)
    off = dh_med <= -FRAME_TOL or dw_med <= -FRAME_TOL
    idx = [k for k, j in enumerate(tier_jobs) if j["final"] == job_p1["final"]][0]
    return {"slot": grid_slot(idx), "this": mine, "shipped_neighbours": neigh,
            "neighbours_tile390_h_pct": hs, "neighbours_tile390_w_pct": ws, "neighbours_legging_h_pct": lg,
            "d_h_vs_median_pct": dh_med, "d_w_vs_median_pct": dw_med,
            "d_h_vs_median_css390": round(dh_med * T.TILE["390"]["h"] / 100, 1),
            "d_h_vs_median_css1440": round(dh_med * T.TILE["1440"]["h"] / 100, 1),
            "smaller_than_all_shipped": mine["tile390_h_pct"] < hs["min"] and mine["tile390_w_pct"] < ws["min"],
            "off_norm": off}


def retry_message(r, refs, product, hexes, regen_leggings):
    parts = []
    for e in regen_leggings:
        v = e["vs_photo"]
        word = ("light" if v["dL"] > 0 else "dark") if abs(v["dL"]) > 2 * v["dE00_hue_only"] else \
               ("grey" if v["dC"] < 0 else ("red" if v["dh_deg"] < 0 else "warm"))
        parts.append("Legging %d must be %s (%s) like its attached Celeste photo; yours is too %s." % (e["index"], e["expected"], hexes[e["expected"]], word))
    return " ".join(parts) + " Keep everything else exactly the same and fix " + ("that colour." if len(parts) == 1 else "those colours.")


# ------------------------------------------------------------------ sheet
def sheet(items, finals_v2, finals_orig):
    F = SH.F
    blocks = []
    tier_names = {"US-3PACK": "UltraSculpt 3-Pack", "US-6PACK": "UltraSculpt 6-Pack", "SC-3PACK": "Sculpt Scrunch 3-Pack", "SC-6PACK": "Sculpt Scrunch 6-Pack"}
    by_final = {it["phase1_final"]: it for it in items}
    TJ = tiers()
    for chat in ("US-3PACK", "US-6PACK", "SC-3PACK", "SC-6PACK"):
        jobs = TJ[chat]
        if not any(j["final"] in by_final for j in jobs):
            continue
        prod = jobs[0]["product"]
        for vp in ("390", "1440"):
            tw, th = int(round(T.TILE[vp]["w"] * T.DPR)), int(round(T.TILE[vp]["h"] * T.DPR))
            gx, cap, lab, plus = 8, 64, 200, 30
            cells = []                                   # (row, col, image, lines, frame colour)
            for i, j in enumerate(jobs):
                s = grid_slot(i)
                it = by_final.get(j["final"])
                if it:
                    im = T.render(finals_v2[it["file"]], vp)
                    g = it["tile"][vp]
                    cells.append((s["row"], s["col"], im, [("NEW " + short(it["file"]), (0, 0, 0), True),
                                  ("w%.0f%% h%.0f%% gap %.0fpx" % (g["width_pct"], g["height_pct"], g["gap_to_bar_css"]), (0, 0, 0), False),
                                  (it["verdict"], SH.VCOL[it["verdict"]], True)], SH.VCOL[it["verdict"]]))
                else:
                    f = shipped_file(j)
                    im = T.render(Image.open(os.path.join(TILES, tile_name(prod, j["final"]))).convert("RGB"), vp)
                    g = P1[f]["tile"][vp]
                    cells.append((s["row"], s["col"], im, [(short(f), (70, 70, 70), True),
                                  ("w%.0f%% h%.0f%% gap %.0fpx" % (g["width_pct"], g["height_pct"], g["gap_to_bar_css"]), (70, 70, 70), False),
                                  ("phase 1, shipped", (70, 70, 70), False)], None))
            cimg = Image.open(os.path.join(TILES, "clx-pack-%s-custom.jpg" % PROD[prod])).convert("RGB")
            cells.append((1, 2, T.render(cimg, vp, custom=True, live_text=True), [("Custom Pack", (70, 70, 70), True)], None))
            rej = [it for it in items if it["tier"] == chat]
            W = lab + 4 * (tw + gx) + plus + 40 + max(len(rej) * (tw + gx), 300) + 10
            H = 30 + 2 * (th + cap) + 6
            blk = Image.new("RGB", (W, H), "white")
            d = ImageDraw.Draw(blk)
            d.text((6, 34), tier_names[chat], fill="black", font=F(15, True))
            d.text((6, 54), "@%s viewport, 2x" % vp, fill=(90, 90, 90), font=F(13))
            d.text((6, 72), "row 1 = default view", fill=(90, 90, 90), font=F(12))
            d.text((6, 34 + th + cap), "row 2 = after '+'", fill=(90, 90, 90), font=F(12))
            for row, col, im, lines, frame in cells:
                x, y = lab + (col - 1) * (tw + gx), 30 + (row - 1) * (th + cap)
                blk.paste(im, (x, y))
                if frame:
                    d.rectangle([x - 4, y - 4, x + tw + 3, y + th + 3], outline=frame, width=3)
                for k, (txt, colr, bold) in enumerate(lines):
                    d.text((x, y + th + 5 + 15 * k), txt, fill=colr, font=F(12, bold))
            px = lab + 4 * (tw + gx)
            d.rectangle([px + 4, 30 + th // 2 - 11, px + 26, 30 + th // 2 + 11], fill=(17, 17, 17))
            d.text((px + 15, 30 + th // 2), "+", fill="white", font=F(18, True), anchor="mm")
            xr = px + plus + 30
            d.line([(xr - 16, 24), (xr - 16, H - 6)], fill=(150, 150, 150), width=2)
            d.text((xr, 6), "rejected phase-1 original (same slot)", fill=(190, 30, 30), font=F(13, True))
            for k, it in enumerate(rej):
                x = xr + k * (tw + gx)
                blk.paste(T.render(finals_orig[it["file"]], vp), (x, 30))
                g = P1[it["replaces"]]["tile"][vp]
                d.text((x, 30 + th + 5), short(it["replaces"]), fill=(190, 30, 30), font=F(12, True))
                d.text((x, 30 + th + 20), "w%.0f%% h%.0f%% gap %.0fpx" % (g["width_pct"], g["height_pct"], g["gap_to_bar_css"]), fill=(190, 30, 30), font=F(12))
                d.text((x, 30 + th + 35), "REGENERATE (colour)", fill=(190, 30, 30), font=F(12, True))
            blocks.append(blk)
    W = max(b.width for b in blocks)
    head = 92
    out = Image.new("RGB", (W, head + sum(b.height + 16 for b in blocks)), "white")
    d = ImageDraw.Draw(out)
    d.text((6, 6), "Celeste pack heroes - retry QC: the 5 regenerated (-v2) tiles in their widget slots beside the shipped phase-1 tiles, and the rejected originals",
           fill="black", font=F(19, True))
    d.text((6, 36), "Simulated clx-pack tiles (kit fit_to_site crop -> cover into the 0.79 button, translateY(-13px), Customize bar 25/27px; Custom Pack: no lift/bar), 2x. "
           "Neighbours = the JPEGs in celeste-pack-hero-kit/outputs/tiles/ (shipped on dev theme 146164154419).", fill=(60, 60, 60), font=F(13))
    d.text((6, 56), "Frame colour = retry verdict (green SHIP, amber SHIP-WITH-NOTE, red REGENERATE). w/h = group share of the tile, gap = group bottom to the Customize bar (CSS px).",
           fill=(60, 60, 60), font=F(13))
    y = head
    for b in blocks:
        out.paste(b, (0, y)); y += b.height + 16
    p = os.path.join(HERE, "retry_tiles_sheet.png")
    out.save(p, optimize=True)
    return p, out.size


# ------------------------------------------------------------------ main
def main():
    refs = R.all_refs()
    refs_same = json.dumps(refs, sort_keys=True) == json.dumps(M["refs"], sort_keys=True)
    TJ = tiers()
    retry_finals = {j["final"] for j in RETRY_JOBS}
    items, finals_v2, finals_orig = [], {}, {}
    for j in RETRY_JOBS:
        nm = os.path.basename(j["output"])
        orig = os.path.basename(j["replaces"])
        p1job = next(x for x in L.load_jobs() if x["final"] == j["final"])
        assert p1job["colours_back_to_front"] == j["colours_back_to_front"], "colour list changed vs phase 1"
        r = Q.measure(nm, j, refs)                                        # unchanged phase-1 measurement (+ overlay)
        finals_v2[nm] = Q.fit_crop(os.path.join(L.DL, nm))[0]
        finals_orig[nm] = Q.fit_crop(os.path.join(L.DL, orig))[0]
        o_md5 = hashlib.md5(open(os.path.join(L.DL, orig), "rb").read()).hexdigest()
        assert o_md5 == P1V[orig]["md5"], "rejected original in Downloads is not the file phase 1 judged"
        hexes = prompt_hexes(j)
        regen, notes, table = rule_checks(r, refs, j["product"])
        order = order_check(r, refs, j["product"])
        stray = stray_marks(os.path.join(L.DL, nm))
        size = size_vs_neighbours(r, p1job, TJ[j["chat"][:-2]], retry_finals)
        b = r["background"]
        if r["count_detected"] != j["expect_leggings"]:
            regen.append("count %d, expected %d" % (r["count_detected"], j["expect_leggings"]))
        if not order["matches_expected"]:
            regen.append("colour order: best assignment %s" % order["best_assignment"])
        elif order["status"] == "near-tie":
            for t in order["swapped_pairs"]:
                rel = ", ".join("%s cos %+.2f (refs %.1f apart)" % (k, v["cos"], v["refs_dE00"]) for k, v in t["relative_vs_refs"].items())
                notes.append("order near-tie: legging %d %s / %d %s render %.1f apart; nearest-ref says swap by only %.2f dE00 total "
                             "(< %.0f); relative to the refs: %s" % (t["legging_a"], t["colour_a"], t["legging_b"], t["colour_b"],
                             t["render_dE00"], order["excess_of_expected"], ORDER_TOL, rel))
        if stray["blobs_ge_12px"]:
            regen.append("%d stray mark(s) in the background (text?)" % stray["blobs_ge_12px"])
        if r["fit_to_site"]["flags"] or any(r["tile"][vp][k] for vp in r["tile"] for k in ("cut_top", "cut_left", "cut_right", "under_bar")):
            regen.append("framing: %s" % (r["fit_to_site"]["flags"] or "cut/under the bar in the tile"))
        if b["bg_dE00_vs_DEDDDB"] > 2 or max(b["vertical_gradient_L"], b["horizontal_gradient_L"]) > 1.5:
            regen.append("background not flat #DEDDDB")
        if size["off_norm"]:
            notes.append("framing off the batch norm: group %.1f%% x %.1f%% of the tile vs shipped neighbours' median %.1f%% x %.1f%% "
                         "(%.1f / %.1f CSS px shorter at 390 / 1440)" % (size["this"]["tile390_w_pct"], size["this"]["tile390_h_pct"],
                         size["neighbours_tile390_w_pct"]["median"], size["neighbours_tile390_h_pct"]["median"],
                         -size["d_h_vs_median_css390"], -size["d_h_vs_median_css1440"]))
        verdict = "REGENERATE" if regen else ("SHIP-WITH-NOTE" if notes else "SHIP")
        legs = r["leggings"]
        wh = max(table, key=lambda t: t["hue_only_rule_value"])
        wl = max(table, key=lambda t: t["best_ref_dE00"])
        item = {"file": nm, "md5": r["md5"], "job": j["job"], "phase1_job": p1job["job"], "tier": j["chat"][:-2],
                "product": j["product"], "pack": j["pack"], "replaces": orig, "phase1_final": j["final"],
                "tile_asset": "assets/" + tile_name(j["product"], j["final"]),
                "verdict": verdict, "review": REVIEW[nm], "regenerate_reasons": regen, "note_reasons": notes,
                "worst_colour": {"hue": {"index": wh["index"], "colour": wh["colour"], "hue_only_dE00": wh["hue_only_rule_value"], "threshold": 6},
                                 "lightness": {"index": wl["index"], "colour": wl["colour"], "best_ref_dE00": wl["best_ref_dE00"],
                                               "best_ref": wl["best_ref"], "dL_vs_photo": wl["dL_vs_photo"], "dL_vs_swatch": wl["dL_vs_swatch"], "note_threshold": 5}},
                "count": {"expected": j["expect_leggings"], "detected": r["count_detected"], "method": "staircase + visual"},
                "order": order, "stray_marks": stray,
                "colours": [{"index": e["index"], "expected": e["expected"], "render_hex": e["hex"], "render_lab": e["lab"],
                             "photo_hex": e["photo_hex"], "swatch_hex": e.get("swatch_hex"), "vs_photo": e["vs_photo"],
                             "vs_swatch": e.get("vs_swatch"), "vs_ghost": e.get("vs_ghost"),
                             "retry_prompt_hex": hexes.get(e["expected"]),
                             "vs_retry_prompt_hex": Q.compare(e["lab"], L.srgb_to_lab(L.hex_rgb(hexes[e["expected"]]))),
                             "rule": t, "roi": e["roi"]} for e, t in zip(legs, table)],
                "pairs_render_vs_refs": r["pairs"],
                "background": {k: b[k] for k in ("bg_mean_hex", "bg_dE00_vs_DEDDDB", "patch_L_range", "patch_max_dE00_between",
                                                 "interior_block_L_range", "vertical_gradient_L", "horizontal_gradient_L",
                                                 "mid_edges_minus_corners_L", "bg_pixel_L_sd")},
                "group_box_pct_of_render": r["group_box_pct"], "cascade": r["cascade"],
                "fit_to_site": r["fit_to_site"], "tile": r["tile"], "size_vs_neighbours": size,
                "phase1_original": {"file": orig, "md5": o_md5, "verdict": P1V[orig]["verdict"], "notes": P1V[orig]["notes"],
                                    "worst_colour": P1V[orig]["worst_colour"], "tile": P1[orig]["tile"]},
                "overlay": os.path.join(HERE, "overlays", os.path.splitext(nm)[0] + ".png")}
        if verdict == "REGENERATE":
            bad = [e for e, t in zip(legs, table) if t["hue_only_rule_value"] >= 6 or ("chroma_vs_photo" in t and t["chroma_vs_photo"][2] < 0.5)
                   or ("L" in t and t["L"] < 78)]
            item["retry"] = {"chat": j["chat"], "wording": "RUNBOOK-FOR-CLAUDE.md section 4, 'Colour drift'",
                             "message": retry_message(r, refs, j["product"], hexes, bad) if bad else None}
        items.append(item)
        print("%-44s %-15s n=%d/%d order %s stray %d | worst hue %.2f (%s) | worst best-ref %.2f (%s, dL %+.1f) | tile390 w%.1f h%.1f gap %.1f | dh vs median %+.1f%%" % (
            nm, verdict, r["count_detected"], j["expect_leggings"], order["status"], stray["blobs_ge_12px"],
            wh["hue_only_rule_value"], wh["colour"], wl["best_ref_dE00"], wl["colour"], wl["dL_vs_photo"],
            size["this"]["tile390_w_pct"], size["this"]["tile390_h_pct"], size["this"]["tile390_gap_px"], size["d_h_vs_median_pct"]))
        for n in notes + regen:
            print("    -", n)
    calib = {os.path.basename(j["replaces"]): stray_marks(os.path.join(L.DL, os.path.basename(j["replaces"]))) for j in RETRY_JOBS}
    six = {chat: {shipped_file(j): {"verdict": P1V[shipped_file(j)]["verdict"], **size_metrics(P1[shipped_file(j)])} for j in TJ[chat]}
           for chat in ("US-6PACK", "SC-6PACK")}
    out = {"generated": "2026-10-06", "agent": "retry QC + tiles",
           "inputs": {"renders": {it["file"]: it["md5"] for it in items}, "retry_jobs": os.path.join(L.KIT, "retry.json"),
                      "phase1_qc": os.path.join(HERE, "qc.json")},
           "method": {"same_as_phase1": "qc_measure.measure() unchanged (refs.py sampler, stairs.py count, background patches, "
                                         "fit_to_site crop asserted pixel-identical, tile_geom at 390/1440); verdict rule below is qc.json's",
                      "celeste_refs_unchanged_since_phase1": refs_same,
                      "verdict_rule": RULE,
                      "rule_as_applied": "REGENERATE only for a hue/chroma error (L*-matched dE00) >= 6 vs the photo AND the swatch (photo "
                                         "alone where no swatch exists), Carbon under half its photo's chroma, Almond Milk L* < 78, two "
                                         "different colours < 7 apart while their refs are > 12 apart, or a count / order / garment / text / "
                                         "background / framing failure. Lighter or darker alone (best-ref dE00 >= 5) = SHIP-WITH-NOTE.",
                      "added_checks": {"order": "minimum-cost one-to-one assignment of the 3/6 measured colours to the job's colour list "
                                                "(cost = dE00 to the nearest Celeste ref of that colour); a different order fails only if it "
                                                "beats the expected one by >= %.0f dE00 in total, else it is a near-tie and the swapped pair "
                                                "is tested relatively against each ref kind (cos of render difference vs ref difference)" % ORDER_TOL,
                                       "stray_marks": "background pixels > 6 dE76 from the edge colour, >= 31 px from the garments, blobs >= 12 px "
                                                      "(0 in all 5 rejected originals = calibration)",
                                       "size_vs_neighbours": "group share of the 390 tile vs the shipped phase-1 tiles of the same tier (widget "
                                                             "grid: preset 1 | Custom | presets 2-3 | '+', presets 4-6 below); off-norm = "
                                                             ">= %.0f%% of the tile shorter or narrower than their median" % FRAME_TOL},
                      "kit_hex": "vs_retry_prompt_hex = the corrected hex sent in the retry prompt (RETRY-5-IMAGES.md)"},
           "stray_mark_calibration_rejected_originals": calib,
           "phase1_six_packs": six,
           "images": items}
    counts = {}
    for it in items:
        counts[it["verdict"]] = counts.get(it["verdict"], 0) + 1
    out["summary"] = {"judged": len(items), "verdicts": counts,
                      "pass": [it["file"] for it in items if it["verdict"] != "REGENERATE"],
                      "regenerate": [it["file"] for it in items if it["verdict"] == "REGENERATE"]}
    p, sz = sheet(items, finals_v2, finals_orig)
    out["sheet"] = {"path": p, "size": list(sz)}
    prev = os.path.join(HERE, "qc_retry.json")
    if os.path.exists(prev):                                  # keep the record of what was applied after the QC run
        applied = json.load(open(prev)).get("applied")
        if applied:
            out["applied"] = applied
    json.dump(out, open(prev, "w"), indent=1)
    print(json.dumps(out["summary"], indent=1))
    print("calibration (rejected originals):", calib)
    print("sheet", p, sz)


if __name__ == "__main__":
    main()
