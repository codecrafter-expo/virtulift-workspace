"""Follow the garment mark by what it is, not by what it looked like last frame.

The template tracker keeps failing in the same way. Seeded on a verified box it
reported 101 of 101 frames held on rank 23; the strip shows it sitting on a pink
garment edge from about frame 218 onward with the real glyph a speck in the
corner. Rank 65 before it claimed 161 frames of a flat red sleeve. The anchor
and flatness tests caught the flat case and not this one, because a bright edge
has plenty of structure and enough resemblance to a bright mark to score.

A template asks "does this look like the last patch". That question has a good
answer in lots of wrong places. The question with one answer is what the mark
actually is: a small, bright, compact blob. A garment edge is long and thin and
fails the aspect test however bright it is, which is precisely the case the
template tracker could not refuse.

So each frame is searched near the last known position for a blob of mark size,
and the run stops when there is none - which is correct behaviour, because the
mark really does leave the shot when the body turns. A short run is a finding,
not a failure.

Usage: blobfollow.py VID SEED_FRAME x0,y0,x1,y1 LO HI OUT.json [strip.png]
"""
import os, sys, json
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import blobtrack

RADIUS = 22          # px the mark may move between consecutive frames
PATIENCE = 4         # consecutive frames with nothing before the run ends
CONTRAST_FLOOR = 0.45  # fraction of the seed's top-hat contrast a match must keep
WIN = 110            # half-width of the per-frame search window
BOXPAD = 7
KEYEVERY = 3
SIZE_TOL = 2.6       # a blob this many times off the seed's area is not it


def near(frame, cx, cy, seed_area, seed_contrast=None):
    h, w = frame.shape[:2]
    x0, y0 = int(max(0, cx - WIN)), int(max(0, cy - WIN))
    x1, y1 = int(min(w, cx + WIN)), int(min(h, cy + WIN))
    sub = frame[y0:y1, x0:x1]
    if sub.size == 0:
        return None
    g = cv2.cvtColor(sub, cv2.COLOR_BGR2GRAY).astype(np.float32)
    best, bs = None, -1e9
    for b in blobtrack.blobs(g, x0, y0):
        d = ((b["x"] - cx) ** 2 + (b["y"] - cy) ** 2) ** 0.5
        if d > RADIUS:
            continue
        if seed_area is not None:
            ratio = max(b["area"], seed_area) / max(1.0, min(b["area"], seed_area))
            if ratio > SIZE_TOL:
                continue
        # A run that is allowed to coast across gaps will cross onto whatever is
        # nearby when the mark leaves - the backward walk did exactly that and
        # ended up on a plaid band eight frames earlier. Holding it to the seed's
        # own strength stops the run instead, which is the honest answer: the
        # mark is not in those frames.
        if seed_contrast and b["contrast"] < CONTRAST_FLOOR * seed_contrast:
            continue
        # distance first: the mark moves a little between frames, while a bright
        # edge nearby is static and would win on contrast every time
        s = -d * 4.0 + 0.25 * b["contrast"]
        if s > bs:
            bs, best = s, b
    return best


def walk(frames, order, start, seed_area, seed_contrast):
    cx, cy = start
    out, miss = {}, 0
    for f in order:
        fr = frames.get(f)
        if fr is None:
            continue
        b = near(fr, cx, cy, seed_area, seed_contrast)
        if b is None:
            miss += 1
            if miss >= PATIENCE:
                break
            continue
        miss = 0
        cx, cy = b["x"], b["y"]
        r = max(b["w"], b["h"]) / 2.0 + BOXPAD
        out[f] = [int(cx - r), int(cy - r), int(cx + r), int(cy + r)]
    return out


def main(vid, fseed, box, lo, hi, outp, strip=None):
    path = os.path.join(HERE, "videos", str(vid) + ".mp4")
    frames, W, H = blobtrack.read(path, lo, hi, 1)
    if int(fseed) not in frames:
        print("seed frame not decoded")
        return None
    x0, y0, x1, y1 = [int(v) for v in box]
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    # Seed on the blob the verified box is actually on, by taking the nearest
    # one and letting its own area set the size gate. Seeding with a guessed
    # area left the gate wide open and the run started on a garment edge.
    seed = near(frames[int(fseed)], cx, cy, None, None)
    if seed is None:
        print("no blob of mark size at the seed - nothing to follow")
        return None
    seed_area, seed_contrast = seed["area"], seed["contrast"]
    fwd = walk(frames, [f for f in sorted(frames) if f >= int(fseed)],
               (seed["x"], seed["y"]), seed_area, seed_contrast)
    back = walk(frames, [f for f in sorted(frames, reverse=True) if f <= int(fseed)],
                (seed["x"], seed["y"]), seed_area, seed_contrast)
    allf = dict(back)
    allf.update(fwd)
    if not allf:
        print("followed nothing")
        return None
    fs = sorted(allf)
    keys = [f for f in fs if (f - fs[0]) % KEYEVERY == 0]
    if fs[-1] not in keys:
        keys.append(fs[-1])
    rec = {"mode": "inpaint", "hold": 2, "f0": fs[0], "f1": fs[-1],
           "seed_frame": int(fseed), "seed_box": [x0, y0, x1, y1],
           "seed_area": seed_area, "seed_contrast": seed_contrast, "held": len(fs),
           "keyframes": [{"f": f, "box": allf[f]} for f in keys],
           "why": "garment mark followed by blob identity, not template match; a "
                  "template slides onto a bright garment edge and reports success"}
    os.makedirs(os.path.dirname(outp), exist_ok=True)
    json.dump(rec, open(outp, "w"), indent=1)
    span = fs[-1] - fs[0] + 1
    print("%s f%s: held %d of %d frames in f%d-%d, %d keyframes -> %s"
          % (vid, fseed, len(fs), span, fs[0], fs[-1], len(rec["keyframes"]), outp))
    if strip:
        import subprocess
        subprocess.run([sys.executable, "-I", os.path.join(HERE, "trackstrip.py"),
                        outp, path, strip])
    return rec


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), [int(v) for v in sys.argv[3].split(",")],
         int(sys.argv[4]), int(sys.argv[5]), sys.argv[6],
         sys.argv[7] if len(sys.argv) > 7 else None)
