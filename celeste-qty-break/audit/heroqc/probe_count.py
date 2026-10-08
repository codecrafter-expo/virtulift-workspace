import os, glob, numpy as np
import heroqc_lib as L, stairs as S
for job in L.load_jobs():
    name = os.path.basename(job["output"])
    for nm in [name] + ([name.replace(".png", " (1).png")] if "6pack-black-light" in name and "ultrasculpt" in name else []):
        rgb = L.load_rgb(os.path.join(L.DL, nm)); lab = L.srgb_to_lab(rgb)
        ref = S.bg_ref_lab(lab); m, d = S.garment_mask(lab, ref)
        top, bot = S.profiles(m)
        P = S.plateaus(top)
        ys, xs = np.nonzero(m)
        print("%-44s exp %d plateaus %d: %s" % (nm[8:52], job["expect_leggings"], len(P), " ".join("[%d-%d@%d]" % (a, b, y) for a, b, y in P)))
