"""Deterministic self-check for a regenerated frame BEFORE it is accepted.

  python regen_qc.py <candidate.png> <source.jpg> <sibling1.png> [sibling2.png ...]

PASS only if:
  - candidate's structure matches its own source frame (same angle/pose)
  - candidate is NOT a near-duplicate of any sibling in the set
  - candidate's garment colour is within tolerance of the source
Exit 0 = accept, 1 = reject (reason printed).
"""
import sys
import numpy as np
from PIL import Image

def sig(p):
    im = Image.open(p).convert("L").resize((32, 32), Image.LANCZOS)
    a = np.asarray(im).astype(float); a = (a - a.mean()) / (a.std() + 1e-6)
    return a.flatten()
def dist(a, b): return float(np.linalg.norm(a - b) / len(a) ** 0.5)
def garment_rgb(p):
    im = Image.open(p).convert("RGB"); im.thumbnail((420, 420))
    a = np.asarray(im).astype(float); H, W, _ = a.shape
    b = a[int(.50*H):int(.74*H), int(.32*W):int(.68*W)].reshape(-1, 3)
    Y = .299*b[:,0]+.587*b[:,1]+.114*b[:,2]
    mx = b.max(1); mn = b.min(1); sat = np.where(mx > 0, (mx-mn)/np.maximum(mx,1), 0)
    keep = ~((Y > 205) & (sat < 0.12))
    return np.median(b[keep] if keep.sum() > 50 else b, axis=0)

cand, src, *sibs = sys.argv[1:]
cs = sig(cand); ss = sig(src)
d_own = dist(cs, ss)
d_sib = [(s, dist(cs, sig(s))) for s in sibs]
closest_sib = min(d_sib, key=lambda t: t[1]) if d_sib else (None, 9)
colour_drift = float(np.linalg.norm(garment_rgb(cand) - garment_rgb(src)))

reasons = []
if d_own > 0.85: reasons.append(f"does not match own source angle (d={d_own:.2f})")
if closest_sib[1] < 0.45: reasons.append(f"near-duplicate of sibling {closest_sib[0]} (d={closest_sib[1]:.2f})")
if colour_drift > 45: reasons.append(f"colour drifted {colour_drift:.0f} RGB units from source")
print(f"own-source d={d_own:.2f}  closest-sibling d={closest_sib[1]:.2f}  colour-drift={colour_drift:.0f}")
if reasons:
    print("REJECT:", "; ".join(reasons)); sys.exit(1)
print("PASS"); sys.exit(0)
