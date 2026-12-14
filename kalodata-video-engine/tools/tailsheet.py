"""The tail of a video's ranking, dense, so the whole of it still gets looked at.

Past the first page the groups are flat fabric, skin and wall -- seven videos in a row,
every tile. But "it has always been flat" is how a cap gets written, and a cap is what
shipped the logo four times. So the tail is not cut; it is drawn smaller. A mark is a
bright compact speck against flat cloth and survives 48 px easily, and anything that
stands out here can be pulled back up at full size.
"""
import json, os, sys
import cv2, numpy as np

T, COLS, PAD, HEAD = 48, 20, 11, 60

def build(vid, groups_file, out, crops='crops2'):
    gs = json.load(open(groups_file))[vid]
    if len(gs) <= HEAD:
        return None
    z = np.load(os.path.join(crops, vid + '.npz'))
    cr, got = z['crops'], z['got']
    idx = list(range(HEAD, len(gs)))
    rows = (len(idx) + COLS - 1) // COLS
    sh = np.full((rows * (T + PAD) + PAD, COLS * (T + 3) + 6, 3), 32, np.uint8)
    for k, gi in enumerate(idx):
        head = next((j for j in gs[gi] if got[j]), None)
        if head is None:
            continue
        r, c = divmod(k, COLS)
        y, x = PAD + r * (T + PAD), 3 + c * (T + 3)
        sh[y:y + T, x:x + T] = cv2.resize(cr[head], (T, T), interpolation=cv2.INTER_NEAREST)
        cv2.putText(sh, str(gi), (x + 1, y - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.3,
                    (150, 150, 150), 1, cv2.LINE_AA)
    cv2.imwrite(out, sh)
    return out

if __name__ == '__main__':
    print(build(sys.argv[1], sys.argv[2], sys.argv[3]))
