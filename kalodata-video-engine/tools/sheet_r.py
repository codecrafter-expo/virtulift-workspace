import json, sys, cv2, numpy as np
TILE, COLS, PAD, FLOOR = 96, 10, 18, 50.0
def build(vid, out):
    z = np.load('crops_r/' + vid + '.npz'); cr, got = z['crops'], z['got']
    mf = json.load(open('mf_r.json'))[vid]
    fe = json.load(open('feats_r/' + vid + '.json'))
    def drift(j): return fe.get(str(j), {}).get('drift', 0)
    idx = [j for j in range(len(got)) if got[j]]
    idx.sort(key=lambda j: (drift(j) < 6.0, -mf.get(str(j), 0)))
    rows = (len(idx) + COLS - 1) // COLS
    sh = np.full((rows*(TILE+PAD)+PAD, COLS*(TILE+4)+8, 3), 32, np.uint8)
    for k, j in enumerate(idx):
        r, c = divmod(k, COLS)
        y, x = PAD + r*(TILE+PAD), 4 + c*(TILE+4)
        sh[y:y+TILE, x:x+TILE] = cv2.resize(cr[j], (TILE, TILE), interpolation=cv2.INTER_NEAREST)
        m = mf.get(str(j), 0)
        col = (120,170,255) if drift(j) < 6.0 else ((255,255,120) if m >= FLOOR else (140,140,140))
        cv2.putText(sh, '%d mf%d d%d' % (j, int(m), int(drift(j))), (x+1, y-5),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.35, col, 1, cv2.LINE_AA)
    cv2.imwrite(out, sh); return len(idx)
print(build(sys.argv[1], sys.argv[2]))
