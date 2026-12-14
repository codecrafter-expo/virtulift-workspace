"""Cut the exemplar crops from the frames a PERSON actually judged.

labels_pos2 names chains in sweep2. Taking the exemplar from a chain's peak frame was
wrong as soon as the cap came off: an uncapped chain can run for hundreds of frames and
peak somewhere the mark is not, so the "confirmed" crop ends up showing fabric. That is
why the confirmed scores collapsed from a floor of 182 to a floor of 4 -- the bank had
started eating its own noise.

The accept files point at old tracks, and each old track's PEAK frame is the frame shown
on the sheet that was reviewed. That frame, at that position, is the judgement. Cut the
exemplar there and nowhere else.
"""
import json, os, sys
import cv2, numpy as np
from chain_crops import crop, BOX

def peak(ch):
    return max(ch['pts'], key=lambda p: p['ncc'])

want = {}   # vid -> [(f, x, y, scale)]
for af in sys.argv[1:]:
    for vid, val in json.load(open(af)).items():
        idx = val[1] if isinstance(val, list) and val and isinstance(val[0], str) else val
        sp = os.path.join('sweep', vid + '.json')
        if not os.path.exists(sp):
            continue
        tr = json.load(open(sp))['tracks']
        for i in idx:
            if i < len(tr):
                p = peak(tr[i])
                want.setdefault(vid, []).append((p['f'], p['x'], p['y'], p.get('scale', 1.0)))

os.makedirs('bank', exist_ok=True)
tot = 0
for vid, lst in sorted(want.items()):
    by = {}
    for f, x, y, s in lst:
        by.setdefault(f, []).append((x, y, s))
    cap = cv2.VideoCapture(os.path.join('../videos', vid + '.mp4'))
    out, fi = [], 0
    while True:
        ok, img = cap.read()
        if not ok:
            break
        for x, y, s in by.get(fi, []):
            out.append(crop(img, x, y, s))
        fi += 1
    cap.release()
    if out:
        np.savez_compressed(os.path.join('bank', vid + '.npz'),
                            crops=np.stack(out), got=np.ones(len(out), bool))
        tot += len(out)
    print(vid, len(out), flush=True)
print('BANKDONE videos', len(want), 'exemplars', tot)
