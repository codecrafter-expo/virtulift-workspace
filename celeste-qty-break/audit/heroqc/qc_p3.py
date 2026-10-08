"""Phase-3 QC (pack-hero kit, 2026-10-06): an independent colour + background check on the 8 core images in
celeste-pack-hero-kit/outputs/p3/raw/, against the photo-derived colours in phase3_jobs.json -> colour_hex.
Writes audit/heroqc/qc_p3.json. Read-only on the kit.

Rule (phase3_jobs.json -> qc.colour_rule): the hue/chroma error is the CIEDE2000 distance with the lightness set equal
(L*-matched), so a render that is only lighter or darker is reported, not failed. REGENERATE at >= 6, NOTE at >= 5.
Background: dE00 of the median border colour against #DEDDDB, <= 2.5 (not the on-model photo, which keeps its grey).
Bags: the fold colours are found by k-means on the garment pixels and matched one-to-one to the expected colours.
"""
import itertools, json, os
import numpy as np
import heroqc_lib as L
from refs import robust_colour

KIT = L.KIT
RAW = os.path.join(KIT, "outputs", "p3", "raw")
J = json.load(open(os.path.join(KIT, "phase3_jobs.json"), encoding="utf-8"))
HEX = {k: v["hex"] for k, v in J["colour_hex"].items()}
BG = L.srgb_to_lab(np.array([[L.hex_rgb(J["background"])]], dtype=np.uint8))[0, 0]


def lab_of(hexs):
    return L.srgb_to_lab(np.array([[L.hex_rgb(hexs)]], dtype=np.uint8))[0, 0]


def hexs(lab):
    rgb = L.lab_to_srgb(np.array(lab, dtype=float))
    return "#%02X%02X%02X" % tuple(int(round(v)) for v in np.clip(rgb, 0, 255))


def hc_err(gen, ref):
    """hue/chroma error: dE00 with the generated lightness replaced by the reference's"""
    g = np.array(gen, dtype=float).copy(); g[0] = ref[0]
    return float(L.de2000(g, np.array(ref, dtype=float)))


def border_bg(lab):
    h, w, _ = lab.shape; b = max(8, int(min(h, w) * 0.03))
    px = np.concatenate([lab[:b].reshape(-1, 3), lab[-b:].reshape(-1, 3), lab[:, :b].reshape(-1, 3), lab[:, -b:].reshape(-1, 3)])
    med = np.median(px, 0)
    return med, float(L.de2000(med, BG)), float(np.percentile(np.sqrt(((px - med) ** 2).sum(-1)), 95))


def garment_mask(lab, bg, thr=12.0):
    return np.sqrt(((lab - bg) ** 2).sum(-1)) > thr


def kmeans(px, k, it=25, seed=3):
    rng = np.random.default_rng(seed)
    c = px[rng.choice(len(px), k, replace=False)]
    for _ in range(it):
        d = ((px[:, None, :] - c[None]) ** 2).sum(-1)
        a = d.argmin(1)
        c = np.array([px[a == i].mean(0) if (a == i).any() else c[i] for i in range(k)])
    return c, np.bincount(a, minlength=k)


def check_single(name, colour, region=None, dark=None):
    lab = L.srgb_to_lab(L.load_rgb(os.path.join(RAW, name)))
    bgmed, bg_de, bg_p95 = border_bg(lab)
    m = garment_mask(lab, bgmed)
    if dark is not None:
        m &= lab[..., 0] < dark                      # fabric shots: drop the hands (skin is far lighter)
    if region is not None:
        x0, y0, x1, y1 = region; r = np.zeros_like(m); r[y0:y1, x0:x1] = True; m &= r
    gen, info = robust_colour(lab[m].reshape(-1, 3))
    ref = lab_of(HEX[colour])
    ys, xs = np.where(garment_mask(lab, bgmed))
    box = [round(xs.min() / lab.shape[1], 3), round(ys.min() / lab.shape[0], 3), round(xs.max() / lab.shape[1], 3), round(ys.max() / lab.shape[0], 3)]
    e = hc_err(gen, ref)
    return {"file": name, "size": [lab.shape[1], lab.shape[0]], "colour": colour, "gen_hex": hexs(gen), "ref_hex": HEX[colour],
            "hue_chroma_dE00": round(e, 2), "dL": round(float(gen[0] - ref[0]), 1), "bg_dE00": round(bg_de, 2), "bg_p95_dE76": round(bg_p95, 1),
            "garment_bbox_frac": box, "n": info["n"]}


def check_bag(name, colours):
    lab = L.srgb_to_lab(L.load_rgb(os.path.join(RAW, name)))
    bgmed, bg_de, bg_p95 = border_bg(lab)
    m = garment_mask(lab, bgmed, 14.0)
    ys, xs = np.where(m)
    x0, x1 = np.percentile(xs, [8, 92]).astype(int); y0, y1 = np.percentile(ys, [6, 94]).astype(int)
    core = np.zeros_like(m); core[y0:y1, x0 + (x1 - x0) // 6: x1 - (x1 - x0) // 6] = True   # the middle of the folds, away from the bag edges
    sel = m & core
    C = np.sqrt(lab[..., 1] ** 2 + lab[..., 2] ** 2)
    sel &= ~((lab[..., 0] > 90) & (C < 4))                                                  # plastic glare
    px = lab[sel].reshape(-1, 3)
    px = px[np.random.default_rng(1).choice(len(px), min(len(px), 60000), replace=False)]
    uniq = list(dict.fromkeys(colours))
    cents, counts = kmeans(px, len(uniq) + 1)                                               # +1 cluster absorbs shadow/glare
    refs = [lab_of(HEX[c]) for c in uniq]
    best, bestcost = None, 1e9
    for perm in itertools.permutations(range(len(cents)), len(uniq)):
        cost = sum(L.de2000(cents[p], refs[i]) for i, p in enumerate(perm))
        if cost < bestcost:
            best, bestcost = perm, cost
    per = []
    for i, c in enumerate(uniq):
        g = cents[best[i]]
        per.append({"colour": c, "gen_hex": hexs(g), "ref_hex": HEX[c], "hue_chroma_dE00": round(hc_err(g, refs[i]), 2),
                    "dL": round(float(g[0] - refs[i][0]), 1), "share": round(float(counts[best[i]] / counts.sum()), 3)})
    return {"file": name, "size": [lab.shape[1], lab.shape[0]], "bg_dE00": round(bg_de, 2), "bg_p95_dE76": round(bg_p95, 1), "folds": per}


def verdict(errs, notes):
    worst = max(errs) if errs else 0
    v = "REGENERATE" if worst >= 6 else ("SHIP-WITH-NOTE" if worst >= 5 or notes else "SHIP")
    return v, round(worst, 2)


def main():
    out = {}
    jobs = [
        ("P3-FAB-01", check_single("celeste-ultrasculpt-fabric-black.png", "Black", dark=45)),
        ("P3-FAB-02", check_single("celeste-ultrasculpt-fabric-hot-fudge.png", "Hot Fudge", dark=45)),
        ("P3-CAL-01", check_single("celeste-ultrasculpt-callout-front-base.png", "Black")),
        ("P3-CAL-02", check_single("celeste-ultrasculpt-callout-back-base.png", "Black")),
        ("P3-LEN-01", check_single("celeste-ultrasculpt-compare-lengths-base.png", "Black")),
        # P3-ONM-01 is the Volcanic Ash photo recoloured: the same thigh boxes the reference sampler uses on that pose
        ("P3-ONM-01", check_single("celeste-ultrasculpt-onmodel-front-dawn-brown.png", "Dawn Brown", region=(440, 380, 760, 760))),
        ("P3-CUS-06", check_bag("celeste-ultrasculpt-custom-pack-6.png", ["Almond Milk", "Carbon", "Hot Fudge", "Volcanic Ash", "Mood Indigo", "Black"])),
        ("P3-CUS-03", check_bag("celeste-ultrasculpt-custom-pack-3.png", ["Hot Fudge", "Mood Indigo", "Black"])),
    ]
    for job, r in jobs:
        notes = []
        errs = [f["hue_chroma_dE00"] for f in r["folds"]] if "folds" in r else [r["hue_chroma_dE00"]]
        if job != "P3-ONM-01" and r["bg_dE00"] > 2.5:
            notes.append("background off target (dE00 %.1f)" % r["bg_dE00"])
        r["verdict"], r["worst_hue_chroma_dE00"] = verdict(errs, notes)
        r["notes"] = notes
        out[job] = r
        print("%-10s %-15s worst %.2f  bg %.2f  %s" % (job, r["verdict"], r["worst_hue_chroma_dE00"], r["bg_dE00"],
              "; ".join("%s %s vs %s (%.1f)" % (f["colour"], f["gen_hex"], f["ref_hex"], f["hue_chroma_dE00"]) for f in r.get("folds", [])) or
              "%s vs %s dL %+.1f" % (r["gen_hex"], r["ref_hex"], r["dL"])))
    json.dump(out, open(os.path.join(L.HERE, "qc_p3.json"), "w", encoding="utf-8"), indent=1)
    print("-> audit/heroqc/qc_p3.json")


if __name__ == "__main__":
    main()
