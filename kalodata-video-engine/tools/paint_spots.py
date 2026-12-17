"""Paint a video from a spots file, nothing else.

glyph_paint.py builds its own spots from accept + groups + sweep and paints in the same
run. Once the tracker is the thing that decides which frames carry the mark, that
coupling is in the way: the painter would rebuild a shorter list and overwrite the
tracker's. This does the second half only.

    python paint_spots.py <in.mp4> <spots.json> <out.mp4>
"""
import json, os, subprocess, sys
import cv2
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glyph_remove as GR
import mark_gate as MG

src, spf, dst = sys.argv[1], sys.argv[2], sys.argv[3]
spots = {int(k): [tuple(p) for p in v] for k, v in json.load(open(spf)).items()}
cap = cv2.VideoCapture(src)
fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
tmp = dst + '.tmp.mp4'
vw = cv2.VideoWriter(tmp, cv2.VideoWriter_fourcc(*'mp4v'), fps, (W, H))
rng = np.random.default_rng(7)
fi = touched = refused = 0
# What the eraser actually did, per spot. Without this the verifier has to infer it by
# comparing the source with a re-encoded render, and it cannot: a real patch is 80 to
# 120 px inside a 32x32 window, which moves that window's mean by less than the encode
# noise. Inferring it the other way, from how much of the mark's brightness survives,
# puts untouched jewellery whose peak merely wobbled from 34 to 28 in the same bucket as
# a half-erased logo. Record it instead of guessing.
acted = {}
while True:
    ok, img = cap.read()
    if not ok:
        break
    done = []
    before = None
    gray = None
    for (x, y) in spots.get(fi, []):
        if any((x - u) ** 2 + (y - v) ** 2 < 100 for u, v in done):
            continue
        # Is there anything here to erase? A spot with no compact structure under it is
        # the tracker having lost hold, and painting it does not remove a mark -- it
        # adds one, which is how a pale smudge ended up pushing out of a silhouette on
        # fourteen frames of 7596863653081550093 that carry no mark at all. Refusing is
        # safe in the only direction that matters: there is nothing visible there to
        # leave behind.
        if gray is None:
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        v = MG.at_spot(gray, x, y)
        if v < MG.FLOOR:
            acted.setdefault(str(fi), []).append([int(x), int(y), -1, round(v, 1)])
            refused += 1
            done.append((x, y))
            continue
        if before is None:
            before = img
        pre = img
        img = GR.erase(img, int(x), int(y), rng)
        n = 0 if img is pre else int(
            (np.abs(img.astype(np.int16) - pre.astype(np.int16)).sum(2) > 6).sum())
        acted.setdefault(str(fi), []).append([int(x), int(y), n, round(v, 1)])
        done.append((x, y))
    if before is not None and before is not img:
        touched += 1
    vw.write(img)
    fi += 1
cap.release(); vw.release()
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', tmp, '-i', src,
                '-map', '0:v:0', '-map', '1:a:0?', '-c:v', 'libx264', '-crf', '16',
                '-pix_fmt', 'yuv420p', '-c:a', 'copy', dst], check=True)
os.remove(tmp)
json.dump(acted, open(os.path.splitext(dst)[0] + '.acted.json', 'w'))
print(json.dumps({'video': os.path.basename(src)[:-4], 'frames': fi,
                  'spot_frames': len(spots), 'changed_frames': touched,
                  'refused_spots': refused}))
