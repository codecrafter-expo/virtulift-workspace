"""Draw the fitted card quad and its canonical grid on sample frames."""
import sys, os, json
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from card import card_quad

F, out = sys.argv[1], sys.argv[2]
frames = json.loads(sys.argv[3])
tiles = []
for n in frames:
    im = cv2.imread(os.path.join(F, "f%04d.png" % n))
    if im is None: continue
    q, how = card_quad(im)
    vis = im.copy()
    if q is not None:
        cv2.polylines(vis, [q.astype(int)], True, (0, 255, 255), 2)
        for i, p in enumerate(q):
            cv2.circle(vis, tuple(p.astype(int)), 6, (0, 0, 255), -1)
            cv2.putText(vis, str(i), tuple((p + [8, -8]).astype(int)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
        # canonical grid: u across the card, v down it
        M = cv2.getPerspectiveTransform(np.float32([[0,0],[1,0],[1,1],[0,1]]), q)
        for u in (0.25, 0.5, 0.75):
            a = cv2.perspectiveTransform(np.float32([[[u,0]],[[u,1]]]), M).reshape(-1,2)
            cv2.line(vis, tuple(a[0].astype(int)), tuple(a[1].astype(int)), (255,180,0), 1)
        for v in (0.25, 0.45, 0.62, 0.75):
            a = cv2.perspectiveTransform(np.float32([[[0,v]],[[1,v]]]), M).reshape(-1,2)
            cv2.line(vis, tuple(a[0].astype(int)), tuple(a[1].astype(int)), (255,180,0), 1)
        x0,y0 = q.min(axis=0).astype(int); x1,y1 = q.max(axis=0).astype(int)
    else:
        x0,y0,x1,y1 = 0,0,im.shape[1],im.shape[0]
        how = "none"
    pad=40
    x0,y0 = max(0,x0-pad), max(0,y0-pad)
    x1,y1 = min(im.shape[1],x1+pad), min(im.shape[0],y1+pad)
    c = vis[y0:y1, x0:x1]
    sc = 560.0/max(1,c.shape[0])
    c = cv2.resize(c,(max(1,int(c.shape[1]*sc)),560),interpolation=cv2.INTER_CUBIC)
    cv2.putText(c,"f%d [%s]"%(n,how),(6,24),cv2.FONT_HERSHEY_SIMPLEX,0.7,(0,255,255),2)
    tiles.append(c)
W=max(t.shape[1] for t in tiles)
tiles=[cv2.copyMakeBorder(t,0,0,0,W-t.shape[1],cv2.BORDER_CONSTANT,value=(0,0,0)) for t in tiles]
cv2.imwrite(out, np.hstack(tiles)); print("wrote",out)
