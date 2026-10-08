import os, glob, numpy as np
import heroqc_lib as L
files = sorted(glob.glob(os.path.join(L.DL, "celeste-ultrasculpt-*pack*.png")) + glob.glob(os.path.join(L.DL, "celeste-scrunch-*pack*.png")))
tgt = L.srgb_to_lab(L.hex_rgb(L.BG_TARGET_HEX))
for f in files:
    a = L.load_rgb(f).astype(float); h, w, _ = a.shape
    P = 32
    pts = {"TL": (0, 0), "TR": (0, w - P), "BL": (h - P, 0), "BR": (h - P, w - P),
           "T": (0, w // 2 - P // 2), "B": (h - P, w // 2 - P // 2), "Lm": (h // 2 - P // 2, 0), "Rm": (h // 2 - P // 2, w - P)}
    out = []
    labs = {}
    for k, (y, x) in pts.items():
        p = a[y:y + P, x:x + P].reshape(-1, 3)
        m = p.mean(0); labs[k] = L.srgb_to_lab(m)
        out.append("%s#%02x%02x%02x" % (k, *[int(round(v)) for v in m]))
    Ls = np.array([labs[k][0] for k in labs])
    de = [float(L.de2000(labs[k], tgt)) for k in labs]
    print("%-48s %s | L range %.1f | dE vs DEDDDB %.1f-%.1f" % (os.path.basename(f)[:48], " ".join(out), Ls.max() - Ls.min(), min(de), max(de)))
