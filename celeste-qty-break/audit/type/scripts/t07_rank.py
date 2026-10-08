"""Rank candidates against Sk-Modernist. Writes data/type/font_ranking.json and prints the table."""
import json, os, re, sys, collections
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
D = r"C:/Users/keita/OneDrive/Desktop/celeste-qty-break/audit/data/type"
STRIPS = os.path.join(HERE, "strips")
GLYPHS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789$%/-:+,."

tc = json.load(open(os.path.join(D, "tc_font_metrics.json"), encoding="utf-8"))
specs = json.load(open(os.path.join(D, "tc_specs.json"), encoding="utf-8"))
cands = json.load(open(os.path.join(D, "cand_metrics.json"), encoding="utf-8"))

# TC strips -> scratchpad PNGs (keep the data dir lean)
for w, data in list(tc.get("strips", {}).items()):
    import base64
    open(os.path.join(STRIPS, "TC_%s.png" % w), "wb").write(base64.b64decode(data.split(",", 1)[1]))
if tc.get("strips"):
    tc["strips"] = {}
    json.dump(tc, open(os.path.join(D, "tc_font_metrics.json"), "w", encoding="utf-8"), ensure_ascii=False)


def cells(path):
    im = np.asarray(Image.open(path).convert("L"))
    return [im[:, i * 150:(i + 1) * 150] < 128 for i in range(len(GLYPHS))]


def iou_norm(a, b):
    ya, xa = np.where(a); yb, xb = np.where(b)
    if len(ya) == 0 or len(yb) == 0:
        return None
    A = a[ya.min():ya.max() + 1, xa.min():xa.max() + 1]
    B = b[yb.min():yb.max() + 1, xb.min():xb.max() + 1]
    Bi = np.asarray(Image.fromarray((B * 255).astype(np.uint8)).resize((A.shape[1], A.shape[0]), Image.BILINEAR)) >= 128
    inter = np.logical_and(A, Bi).sum(); uni = np.logical_or(A, Bi).sum()
    return inter / uni if uni else None


def iou_raw(a, b):
    inter = np.logical_and(a, b).sum(); uni = np.logical_or(a, b).sum()
    return inter / uni if uni else None


TCC = {w: cells(os.path.join(STRIPS, "TC_%s.png" % w)) for w in ("400", "700")}
TW = tc["weights"]
Wtc = tc["specs"]
use = [s for s in specs if len(re.sub(r"\s", "", s["text"])) >= 3]
print("ranking strings:", len(use), "of", len(specs))

# letter-spacing slots: infer from TC (ls>0 strings)
nslots = {}
for s in specs:
    lspx = float(s["ls"].replace("px", ""))
    LS = Wtc[s["id"]] - Wtc[s["id"] + "_0"]
    nslots[s["id"]] = round(LS / lspx, 2) if lspx else None
chk = [(s["text"], len(s["text"]), nslots[s["id"]]) for s in specs if nslots[s["id"]]][:6]
print("ls slots check (text, len, LS/ls):", chk)


def width_stats(errs):
    a = np.array(errs) * 100
    return {"meanAbs": float(np.mean(np.abs(a))), "maxAbs": float(np.max(np.abs(a))), "bias": float(np.mean(a)),
            "min": float(a.min()), "max": float(a.max()), "spread": float(a.max() - a.min()),
            "p90": float(np.percentile(np.abs(a), 90)), "within15": float(np.mean(np.abs(a) <= 1.5) * 100)}


def best_s(rows):
    """rows: (W0c, LS, Wtc). minimax over s of |(s*W0c+LS)/Wtc - 1|"""
    grid = np.arange(0.80, 1.2001, 0.0005)
    W0 = np.array([r[0] for r in rows]); LS = np.array([r[1] for r in rows]); WT = np.array([r[2] for r in rows])
    E = (grid[:, None] * W0[None, :] + LS[None, :]) / WT[None, :] - 1
    mx = np.abs(E).max(axis=1); i = int(mx.argmin())
    return float(grid[i]), float(mx[i] * 100), E[i]


def best_ls(rows):
    """rows: (s*W0c+LS, Wtc, nchar, fs). minimax over a per-element em offset."""
    grid = np.arange(-0.06, 0.0601, 0.0005)
    base = np.array([r[0] for r in rows]); WT = np.array([r[1] for r in rows]); n = np.array([r[2] for r in rows]); fs = np.array([r[3] for r in rows])
    E = (base[None, :] + grid[:, None] * (n * fs)[None, :]) / WT[None, :] - 1
    mx = np.abs(E).max(axis=1); i = int(mx.argmin())
    return float(grid[i]), float(mx[i] * 100), E[i]


res = []
for c in cands:
    if "metrics" not in c:
        continue
    m = c["metrics"]; W = dict(m["specs"]); cw = m["weights"]
    numeric = [s for s in use if re.search(r"\d", s["text"])]
    best_fvn, best_val = "", None
    for suf in ("", "_t", "_p"):
        if suf and not all((s["id"] + suf) in W for s in numeric):
            continue
        v = np.mean([abs(W[s["id"] + suf] / Wtc[s["id"]] - 1) for s in numeric])
        if best_val is None or v < best_val - 1e-9:
            best_fvn, best_val = suf, v
    if best_fvn:
        for s in numeric:
            W[s["id"]] = W[s["id"] + best_fvn]; W[s["id"] + "_0"] = W[s["id"] + best_fvn + "0"]
    errs = {s["id"]: W[s["id"]] / Wtc[s["id"]] - 1 for s in use}
    e4 = [errs[s["id"]] for s in use if s["fw"] == 400]; e7 = [errs[s["id"]] for s in use if s["fw"] == 700]
    allst = width_stats(list(errs.values()))
    x_e = cw["400"]["px1000"]["x"]["top"] / TW["400"]["px1000"]["x"]["top"] - 1
    cap_e = cw["400"]["px1000"]["H"]["top"] / TW["400"]["px1000"]["H"]["top"] - 1
    asc_e = cw["400"]["px1000"]["d"]["top"] / TW["400"]["px1000"]["d"]["top"] - 1
    dsc_e = cw["400"]["px1000"]["p"]["bottom"] / TW["400"]["px1000"]["p"]["bottom"] - 1
    # shape
    ious, ious_raw = [], []
    for w in ("400", "700"):
        cc = cells(os.path.join(STRIPS, "%s_%s.png" % (c["alias"], w)))
        for i in range(len(GLYPHS)):
            v = iou_norm(TCC[w][i], cc[i]); r = iou_raw(TCC[w][i], cc[i])
            if v is not None: ious.append(v)
            if r is not None: ious_raw.append(r)
    shape = float(np.mean(ious)); shape_raw = float(np.mean(ious_raw))
    # darkness: ink relative to TC at nominal weights, and the weight that would match
    ink4 = cw["400"]["ink"] / TW["400"]["ink"] - 1; ink7 = cw["700"]["ink"] / TW["700"]["ink"] - 1
    pts = sorted([(int(w), v["ink"]) for w, v in c.get("sweep", {}).items()] + [(400, cw["400"]["ink"]), (700, cw["700"]["ink"])])
    def match(target):
        for (w0, i0), (w1, i1) in zip(pts, pts[1:]):
            if (i0 - target) * (i1 - target) <= 0 and i1 != i0:
                return round(w0 + (target - i0) * (w1 - w0) / (i1 - i0))
        return None
    mw4, mw7 = match(TW["400"]["ink"]), match(TW["700"]["ink"])
    # size-adjust per face (400 / 700), then per-element letter-spacing
    comp = {}
    resid_after_s = []
    s_by_w = {}
    for fw in (400, 700):
        rows = [(W[s["id"] + "_0"], Wtc[s["id"]] - Wtc[s["id"] + "_0"], Wtc[s["id"]]) for s in use if s["fw"] == fw]
        sv, mx, E = best_s(rows)
        s_by_w[fw] = sv; comp[fw] = {"size_adjust": round(sv * 100, 2), "max_resid": round(mx, 2)}
        resid_after_s += list(E)
    lab_res = {}
    final = []
    groups = collections.defaultdict(list)
    for s in use:
        groups[(s["labels"][0], s["fw"])].append(s)
    for (lab, fw), ss in groups.items():
        rows = [(s_by_w[fw] * W[s["id"] + "_0"] + (Wtc[s["id"]] - Wtc[s["id"] + "_0"]), Wtc[s["id"]], len(s["text"]), float(s["fs"].replace("px", ""))) for s in ss]
        dl, mx, E = best_ls(rows)
        lab_res["%s|%d" % (lab, fw)] = {"d_ls_em": round(dl, 4), "max_resid": round(mx, 2), "n": len(ss)}
        final += list(E)
    rec = {"name": c["name"], "family": c["family"], "loaded_on_celeste": c.get("loaded_on_celeste"), "variable": c["variable"],
           "axes": c["axes"], "static_weights": c.get("static_weights"),
           "width": allst, "width400": width_stats(e4), "width700": width_stats(e7),
           "xh": cw["400"]["px1000"]["x"]["top"], "cap": cw["400"]["px1000"]["H"]["top"], "x_err": x_e * 100, "cap_err": cap_e * 100,
           "asc_err": asc_e * 100, "desc_err": dsc_e * 100, "shape_iou": shape, "shape_iou_raw": shape_raw,
           "ink_err400": ink4 * 100, "ink_err700": ink7 * 100, "ink_match_w400": mw4, "ink_match_w700": mw7,
           "stem400": cw["400"]["px1000"]["l"]["stem"], "stem700": cw["700"]["px1000"]["l"]["stem"],
           "digits_tabular": len(set(round(v, 2) for k, v in cw["400"]["digits"].items() if k != "1")) == 1,
           "size_adjust": comp, "resid_after_s": float(np.max(np.abs(resid_after_s)) * 100),
           "x_err_after_s": (s_by_w[400] * cw["400"]["px1000"]["x"]["top"] / TW["400"]["px1000"]["x"]["top"] - 1) * 100,
           "ls_fix": lab_res, "resid_after_s_ls": float(np.max(np.abs(final)) * 100),
           "after_s": width_stats(resid_after_s), "after_s_ls": width_stats(final), "numeric_variant": {"": "normal", "_t": "tabular-nums", "_p": "proportional-nums"}[best_fvn],
           "errs": {s["id"]: round(errs[s["id"]] * 100, 2) for s in use}}
    synth = c.get("static_weights") and 700 not in c["static_weights"]
    rec["no_bold"] = bool(synth)
    # scores (all in percent-ish units)
    S = (1 - shape) * 100
    K = (abs(ink4) + abs(ink7)) / 2 * 100
    rec["score_dropin"] = allst["p90"] + 0.5 * abs(x_e * 100) + 0.25 * abs(cap_e * 100) + 0.5 * S + 0.25 * K + (25 if synth else 0)
    Kc = 0 if c["variable"] else K
    rec["score_tuned"] = rec["after_s"]["p90"] + 0.5 * (100 - rec["after_s"]["within15"]) / 10 + abs(rec["x_err_after_s"]) + 0.25 * abs(cap_e * 100) + 0.5 * S + 0.25 * Kc + (25 if synth else 0)
    res.append(rec)

res.sort(key=lambda r: r["score_tuned"])
json.dump({"tc": {"xh": TW["400"]["px1000"]["x"]["top"], "cap": TW["400"]["px1000"]["H"]["top"], "ink400": TW["400"]["ink"], "ink700": TW["700"]["ink"],
                  "stem400": TW["400"]["px1000"]["l"]["stem"], "stem700": TW["700"]["px1000"]["l"]["stem"]},
           "strings": [{"id": s["id"], "text": s["text"], "fs": s["fs"], "fw": s["fw"], "ls": s["ls"], "labels": s["labels"], "w_tc": Wtc[s["id"]]} for s in use],
           "ranking": res}, open(os.path.join(D, "font_ranking.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("%-22s %5s %5s %5s %5s | %6s %6s %6s | %5s | %5s %5s %4s %4s | %5s %5s | %5s %5s %5s | %5s %5s %5s | %5s %5s %s" % (
    "font", "mean", "p90", "<=1.5", "max", "x%", "cap%", "desc%", "IoU", "ink4", "ink7", "mw4", "mw7", "sa400", "sa700", "s:p90", "s:in", "s:max", "L:p90", "L:in", "L:max", "drop", "tune", "x_s / num"))
for r in res:
    print("%-22s %5.2f %5.2f %5.0f %5.1f | %6.1f %6.1f %6.1f | %.3f | %5.1f %5.1f %4s %4s | %5.1f %5.1f | %5.2f %5.0f %5.1f | %5.2f %5.0f %5.1f | %5.1f %5.1f %+.1f %s %s" % (
        r["name"][:22], r["width"]["meanAbs"], r["width"]["p90"], r["width"]["within15"], r["width"]["maxAbs"], r["x_err"], r["cap_err"], r["desc_err"],
        r["shape_iou"], r["ink_err400"], r["ink_err700"], r["ink_match_w400"], r["ink_match_w700"],
        r["size_adjust"][400]["size_adjust"], r["size_adjust"][700]["size_adjust"], r["after_s"]["p90"], r["after_s"]["within15"], r["after_s"]["maxAbs"],
        r["after_s_ls"]["p90"], r["after_s_ls"]["within15"], r["after_s_ls"]["maxAbs"], r["score_dropin"], r["score_tuned"], r["x_err_after_s"], r["numeric_variant"][:4],
        ("[on Celeste]" if r["loaded_on_celeste"] else "") + (" NO-BOLD" if r["no_bold"] else "")))
