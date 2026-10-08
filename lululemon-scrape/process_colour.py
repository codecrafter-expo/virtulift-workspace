"""Run one colour through the full deterministic lane and push it to Shopify.

  python process_colour.py "Carbon"            # process + push
  python process_colour.py "Carbon" --no-push  # local only

Stages, each with a self-check that aborts the colour on failure:
  1. rebuild every image from its cleanest backup (un-stamped ChatGPT output)
  2. back views: inpaint the old glyph, stamp the REAL logo at a FIXED size per shot type
  3. sort into merchandising order (front-full first) and rename _1.._N
  4. pad to a single 0.75 aspect so the gallery never crops
  5. self-check: N files, one ratio, no near-duplicates, logo only on back views
  6. push to the draft product (push_colour.py) and verify from Shopify's side
"""
import json, shutil, sys
from pathlib import Path
import numpy as np
from PIL import Image
import composite_logo as C

ROOT = Path(__file__).resolve().parent
PRE_COMP = ROOT / "pre_composite_backup"     # back views, before any stamp (has ChatGPT's glyph)
PRE_NORM = ROOT / "pre_normalize_backup"     # everything, before padding (front views = pristine)
ORDER = {"front-full": 1, "front-legs": 2, "front-closeup": 3, "back-full": 4, "back-closeup": 5, "side": 6, "other": 7}
LOGO_FRAC = {"back-full": 0.026, "back-closeup": 0.054}   # logo height as fraction of image height
TARGET_SIZE = (1086, 1448)


def boxes():
    out = {}
    for f in sorted(ROOT.glob("BBOX_RESULT_*.json")):
        for r in json.loads(f.read_text(encoding="utf-8")):
            if r.get("mark"):
                out[Path(r["path"]).name] = r
    return out


def cleanest(name, rel_dir):
    a = PRE_COMP / rel_dir / name
    b = PRE_NORM / rel_dir / name
    return a if a.exists() else b if b.exists() else None


def edge_is_backdrop(a, side):
    """A studio sweep has a near-constant outermost column; a body there does not."""
    col = a[:, 0] if side == "L" else a[:, -1]
    return float(col.std()) < 18.0


def extend_sides(im, tw):
    """Widen by replicating the outermost column. Only safe where that column is
    backdrop - replicating a column containing the model smears her sideways."""
    from PIL import ImageFilter
    w, h = im.size
    if w >= tw:
        return im
    a = np.asarray(im.convert("RGB"))
    total = tw - w; ln, rn = total // 2, total - total // 2
    out = np.empty((h, tw, 3), dtype=a.dtype)
    out[:, ln:ln + w] = a
    if ln: out[:, :ln] = np.repeat(a[:, :1], ln, axis=1)
    if rn: out[:, ln + w:] = np.repeat(a[:, -1:], rn, axis=1)
    img = Image.fromarray(out)
    for x in (ln, ln + w):
        if 4 < x < tw - 4:
            st = img.crop((x - 6, 0, x + 6, h)).filter(ImageFilter.GaussianBlur(2.0))
            img.paste(st, (x - 6, 0))
    return img


def cover_crop(im, target):
    """Scale to fill the box and trim the overflow, centred on the subject."""
    tw, th = target; w, h = im.size
    s = max(tw / w, th / h)
    nw, nh = int(round(w * s)), int(round(h * s))
    big = im.convert("RGB").resize((nw, nh), Image.LANCZOS)
    left = (nw - tw) // 2
    if nh > th:
        a = np.asarray(im.convert("RGB")).astype(float)
        bg = np.median(np.concatenate([a[:, :5].reshape(-1, 3), a[:, -5:].reshape(-1, 3)]), axis=0)
        rows = np.abs(a - bg).mean(axis=2).mean(axis=1)
        on = np.nonzero(rows > max(6.0, float(rows.mean()) * 0.6))[0]
        cy = ((on.min() + on.max()) / 2 / a.shape[0]) * nh if len(on) else nh / 2
        top = max(0, min(nh - th, int(round(cy - th / 2))))
    else:
        top = 0
    return big.crop((left, top, left + tw, top + th))


def pad(im, target=TARGET_SIZE):
    """Bring to ONE exact pixel size, never a flat fill and never a smear.
    wider than target            -> crop the side backdrop
    taller, both edges backdrop  -> extend the backdrop sideways (seamless)
    taller, subject at an edge   -> cover-crop instead; replicating a body column
                                    smears it into a bar (Black _5, Blackberry _4)"""
    tw, th = target
    w, h = im.size
    if (w, h) == target:
        return im.convert("RGB")
    if w / h >= tw / th:
        s = th / h
        big = im.convert("RGB").resize((int(round(w * s)), th), Image.LANCZOS)
        l = (big.width - tw) // 2
        return big.crop((l, 0, l + tw, th))
    a = np.asarray(im.convert("RGB")).astype(float)
    if edge_is_backdrop(a, "L") and edge_is_backdrop(a, "R"):
        s = th / h
        big = im.convert("RGB").resize((max(1, int(round(w * s))), th), Image.LANCZOS)
        return extend_sides(big, tw)
    return cover_crop(im, target)


def sig(p):
    im = Image.open(p).convert("L").resize((32, 32), Image.LANCZOS)
    a = np.asarray(im).astype(float); a = (a - a.mean()) / (a.std() + 1e-6)
    return a.flatten()


def process(colour, push=True):
    q = {x["celeste"]: x for x in json.loads((ROOT / "GEN_QUEUE.json").read_text(encoding="utf-8"))}
    cls = {r["colour"]: r for r in json.loads((ROOT / "STAGE1_RESULTS.json").read_text(encoding="utf-8"))}
    if colour not in q or colour not in cls:
        raise SystemExit(f"{colour}: missing queue or classification")
    x = q[colour]; out_dir = Path(x["out"]); rel = out_dir.name
    imgs = cls[colour]["images"]
    if any(im.get("duplicate_of") for im in imgs):
        raise SystemExit(f"{colour}: still has duplicates - regenerate first")
    bx = boxes()

    # 1-2. rebuild each image from its cleanest backup, stamping back views at fixed size
    work = out_dir / "_work"; shutil.rmtree(work, ignore_errors=True); work.mkdir()
    built = []
    for im in imgs:
        name = im["file"]; src = cleanest(name, rel)
        if src is None:
            raise SystemExit(f"{colour}: no backup for {name}")
        pic = Image.open(src).convert("RGB")
        st = im["shot_type"]
        if st.startswith("back") and name in bx:
            b = bx[name]; H = pic.height
            pic = C.inpaint(pic, b["x"], b["y"], b["w"], b["h"])
            th = int(H * LOGO_FRAC.get(st, 0.026)); tw = int(th * 0.9)
            cx = b["x"] + b["w"] // 2; cy = b["y"] + b["h"] // 2
            pic = C.stamp(pic, cx - tw // 2, cy - th // 2, tw, th, scale=1.0)
            stamped = True
        else:
            stamped = False
        pic = pad(pic)
        pic.save(work / name)
        built.append({"orig": name, "shot": st, "stamped": stamped})

    # 3. sort into merchandising order and rename
    def key(b):
        idx = int(b["orig"].rsplit("_", 1)[1].split(".")[0])
        return (ORDER.get(b["shot"], 9), idx)
    built.sort(key=key)
    base = built[0]["orig"].rsplit("_", 1)[0]
    for f in out_dir.glob("*.png"):
        f.unlink()
    final = []
    for i, b in enumerate(built, 1):
        new = f"{base}_{i}.png"
        shutil.move(str(work / b["orig"]), out_dir / new)
        final.append({**b, "new": new})
    shutil.rmtree(work, ignore_errors=True)

    # 5. self-check
    files = sorted(out_dir.glob("*.png"))
    sizes = {Image.open(f).size for f in files}
    # near-duplicate check: a luminance signature cannot tell a front view from a back
    # view in the same pose, so only compare images the classifier gave the SAME shot type
    sigs = [sig(f) for f in files]
    shots = [b["shot"] for b in final]
    dup = [(files[i].name, files[j].name) for i in range(len(sigs)) for j in range(i + 1, len(sigs))
           if shots[i] == shots[j]
           and float(np.linalg.norm(sigs[i] - sigs[j]) / len(sigs[i]) ** 0.5) < 0.45]
    n_back = sum(1 for b in final if b["shot"].startswith("back"))
    n_stamped = sum(1 for b in final if b["stamped"])
    order_ok = [b["shot"] for b in final] == sorted([b["shot"] for b in final], key=lambda s: ORDER.get(s, 9))
    problems = []
    if len(files) != x["n"]: problems.append(f"count {len(files)} != {x['n']}")
    if sizes != {TARGET_SIZE}: problems.append(f"sizes {sizes}")
    if dup: problems.append(f"near-dups {dup}")
    if not order_ok: problems.append("order")
    if n_stamped < n_back: problems.append(f"only {n_stamped}/{n_back} back views stamped")
    print(f"{colour}: " + " ".join(f"{b['shot'][:7]}{'*' if b['stamped'] else ''}" for b in final)
          + f"  | {len(files)} files, size {sizes}, {n_stamped} logos")
    if problems:
        print("  SELF-CHECK FAIL:", "; ".join(problems)); return False
    print("  self-check PASS")
    (ROOT / "PROCESS_LOG.json").open("a", encoding="utf-8").write(json.dumps({"colour": colour, "final": final}) + "\n")

    # 6. push
    if push:
        import subprocess
        r = subprocess.run([sys.executable, str(ROOT / "push_colour.py"), colour], capture_output=True, text=True)
        print(r.stdout.strip())
        if r.returncode != 0:
            print("  PUSH FAIL", r.stderr[-300:]); return False
    return True


if __name__ == "__main__":
    ok = process(sys.argv[1], push="--no-push" not in sys.argv)
    sys.exit(0 if ok else 1)
