"""Gate one regenerated frame: QC it, and only if it passes install it as the new backup.

  python regen_frame.py "<Colour>" <idx> <downloaded.png>

PASS requires all three:
  - structure matches its OWN source frame (same angle/pose)      d_own  < 0.85
  - not a near-copy of any sibling frame in the set               d_sib  > 0.30
  - garment colour within tolerance of the source                 drift  < 45
On PASS the frame replaces pre_normalize_backup/<set>/<base>_<idx>.png, any stale
pre_composite_backup entry is removed, and STAGE1_RESULTS.json is updated so
process_colour.py sees the right shot type. Prints NEEDS_BBOX if it is a back view.
Exit 0 = accepted, 1 = rejected (reason printed) - nothing is written on reject.
"""
import json, shutil, sys
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent


def sig(p):
    im = Image.open(p).convert("L").resize((32, 32), Image.LANCZOS)
    a = np.asarray(im).astype(float); a = (a - a.mean()) / (a.std() + 1e-6)
    return a.flatten()


def dist(a, b):
    return float(np.linalg.norm(a - b) / len(a) ** 0.5)


def garment_rgb(p):
    im = Image.open(p).convert("RGB"); im.thumbnail((420, 420))
    a = np.asarray(im).astype(float); H, W, _ = a.shape
    b = a[int(.50 * H):int(.74 * H), int(.32 * W):int(.68 * W)].reshape(-1, 3)
    Y = .299 * b[:, 0] + .587 * b[:, 1] + .114 * b[:, 2]
    mx = b.max(1); mn = b.min(1); sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0)
    keep = ~((Y > 205) & (sat < 0.12))
    return np.median(b[keep] if keep.sum() > 50 else b, axis=0)


def main(colour, idx, cand):
    idx = int(idx); cand = Path(cand)
    plan = {(p["colour"], p["idx"]): p for p in json.loads((ROOT / "REGEN_PLAN.json").read_text(encoding="utf-8"))}
    p = plan.get((colour, idx))
    if not p:
        raise SystemExit(f"no regen plan entry for {colour} frame {idx}")
    q = {x["celeste"]: x for x in json.loads((ROOT / "GEN_QUEUE.json").read_text(encoding="utf-8"))}[colour]
    set_name = Path(q["out"]).name
    base = Path(q["files"][0]).stem.rsplit("_", 1)[0]
    bdir = ROOT / "pre_normalize_backup" / set_name
    target = bdir / f"{base}_{idx}.png"
    siblings = [f for f in bdir.glob("*.png") if f.name != target.name]

    cs = sig(cand); d_own = dist(cs, sig(p["source"]))
    d_sib = [(s.name, dist(cs, sig(s))) for s in siblings]
    closest = min(d_sib, key=lambda t: t[1]) if d_sib else ("-", 9.0)
    drift = float(np.linalg.norm(garment_rgb(cand) - garment_rgb(p["source"])))
    print(f"{colour} frame {idx} ({p['expect']}): own d={d_own:.2f}  closest sibling {closest[0]} d={closest[1]:.2f}  colour drift={drift:.0f}")

    reasons = []
    if d_own > 0.85: reasons.append(f"does not match own source angle (d={d_own:.2f})")
    if closest[1] < 0.30: reasons.append(f"near-copy of sibling {closest[0]} (d={closest[1]:.2f})")
    if drift > 45: reasons.append(f"colour drift {drift:.0f}")
    if reasons:
        print("REJECT:", "; ".join(reasons)); sys.exit(1)

    # accept: install as the canonical un-processed backup for this frame
    bdir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(cand, target)
    stale = ROOT / "pre_composite_backup" / set_name / target.name
    if stale.exists():
        stale.unlink()
    res = json.loads((ROOT / "STAGE1_RESULTS.json").read_text(encoding="utf-8"))
    for r in res:
        if r["colour"] == colour:
            for im in r["images"]:
                if im["file"] == target.name:
                    im.update({"shot_type": p["expect"], "duplicate_of": "", "matches_own_source": True,
                               "logo_visible": p["expect"].startswith("back"),
                               "logo_location": "centre-back-waistband" if p["expect"].startswith("back") else "none"})
            r["verdict"] = "HAS_DUPLICATES" if any(im.get("duplicate_of") for im in r["images"]) else "CLEAN"
    (ROOT / "STAGE1_RESULTS.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(f"PASS -> installed {target.relative_to(ROOT)}" + ("  NEEDS_BBOX" if p["expect"].startswith("back") else ""))


if __name__ == "__main__":
    main(*sys.argv[1:4])
