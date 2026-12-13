"""One tile per chain: the frame it scored highest on. Ordering is by score; nothing is
hidden for being short, still, or low-ranked -- the eye decides, as it always has."""
import json, cv2, numpy as np, sys
sw, src, out, per = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
d = json.load(open(sw))
want = {}
for ti, t in enumerate(d['tracks']):
    q = max(t['pts'], key=lambda z: z['ncc'])
    want.setdefault(q['f'], []).append((ti, q))
cap = cv2.VideoCapture(src); fi = 0; got = {}
while want:
    ok, img = cap.read()
    if not ok: break
    for ti, q in want.pop(fi, []):
        R = 24; c = img[max(0, q['y']-R):q['y']+R, max(0, q['x']-R):q['x']+R]
        if c.size:
            c = cv2.resize(c, (104, 104), interpolation=cv2.INTER_NEAREST)
            cv2.putText(c, str(ti), (2, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.32, (0, 255, 255), 1)
            cv2.putText(c, 'n%d' % d['tracks'][ti]['n'], (2, 100),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.30, (120, 255, 120), 1)
            got[ti] = c
    fi += 1
cap.release()
tiles = [got.get(i, np.full((104, 104, 3), 24, np.uint8)) for i in range(len(d['tracks']))]
rows = []
for i in range(0, len(tiles), per):
    r = tiles[i:i+per]
    while len(r) < per: r.append(np.full((104, 104, 3), 24, np.uint8))
    rows.append(np.hstack(r))
o = []
for r in rows: o.append(r); o.append(np.full((3, rows[0].shape[1], 3), 90, np.uint8))
cv2.imwrite(out, np.vstack(o))
print(out, len(tiles), 'chains')
