"""Stack the saved crops into one labelled sheet, so the hits can be judged by eye at once.

A count of 'marks' is not evidence. The first ranking pass called every video heavy on a
detector that was firing on jewellery, teeth and skin highlights; only drawing the hits
showed that. Looking at 20 crops one file at a time invites the same mistake by fatigue,
so put them on one sheet with the video id beside each row.
"""
import glob, os, sys
import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
src = os.path.join(HERE, sys.argv[1] if len(sys.argv) > 1 else 'tier0_crops')
files = sorted(glob.glob(os.path.join(src, '*.png')))
if not files:
    sys.exit('no crops yet')

LABEL_W = 230
rows = []
for f in files:
    img = cv2.imread(f)
    if img is None:
        continue
    h, w = img.shape[:2]
    pad = np.full((h, LABEL_W, 3), 24, np.uint8)
    vid = os.path.basename(f)[:-4]
    cv2.putText(pad, vid[:10], (6, int(h * 0.42)), cv2.FONT_HERSHEY_SIMPLEX,
                0.55, (255, 255, 255), 1, cv2.LINE_AA)
    cv2.putText(pad, vid[10:], (6, int(h * 0.42) + 22), cv2.FONT_HERSHEY_SIMPLEX,
                0.55, (255, 255, 255), 1, cv2.LINE_AA)
    rows.append(np.hstack([pad, img]))

wmax = max(r.shape[1] for r in rows)
padded = []
for r in rows:
    if r.shape[1] < wmax:
        r = np.hstack([r, np.full((r.shape[0], wmax - r.shape[1], 3), 24, np.uint8)])
    padded.append(r)
    padded.append(np.full((3, wmax, 3), 90, np.uint8))

sheet = np.vstack(padded)
out = os.path.join(HERE, 'tier0_crops_sheet.png')
cv2.imwrite(out, sheet)
print('%d crops -> %s  (%dx%d)' % (len(rows), out, sheet.shape[1], sheet.shape[0]))
