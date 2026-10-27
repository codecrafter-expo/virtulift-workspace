"""High-recall badge detector.

Finds the badge by its PHYSICAL signature instead of by template match: a small
bright compact blob sitting on smooth dark navy fabric. That is scale-, rotation-
and blur-invariant, so it keeps working where template matching drops out.

Precision matters far less than recall here: the fabric test means every accepted
spot is smooth uniform navy, and inpainting a 12px disc of smooth navy with smooth
navy is invisible whether or not a badge was actually there. Missing a badge is
visible; painting a spare patch of legging is not.
"""
import numpy as np, cv2

def fabric_ok(hsv, cx, cy, r_out=19, r_in=12):
    """The ring around the candidate must be smooth, dark, navy fabric.

    Only the NAVY part of the ring is measured. The badge often sits right under
    the waistband, so the ring legitimately contains skin or the top; judging the
    whole ring rejected those frames and left the badge in.
    """
    h,w = hsv.shape[:2]
    y0,y1,x0,x1 = cy-r_out, cy+r_out+1, cx-r_out, cx+r_out+1
    if y0<0 or x0<0 or y1>h or x1>w: return None
    win = hsv[y0:y1, x0:x1]
    n = 2*r_out+1
    yy,xx = np.mgrid[0:n,0:n]; c=(n-1)/2.0
    d = np.sqrt((yy-c)**2+(xx-c)**2)
    ring = (d>=r_in)&(d<=r_out)
    H=win[:,:,0].astype(np.float32); S=win[:,:,1].astype(np.float32); V=win[:,:,2].astype(np.float32)
    rH,rS,rV = H[ring],S[ring],V[ring]
    if rV.size == 0: return None
    # Accept navy OR near-neutral dark. Hue is meaningless at low saturation, so a
    # pure-black legging reports arbitrary hue and a hue-only gate rejects every frame.
    navy = (((rH>=80)&(rH<=145)) | (rS<70)) & (rV<160)
    if navy.mean() < 0.42: return None     # enough of the ring is fabric at all
    nV, nS = rV[navy], rS[navy]
    if nV.size < 8: return None
    if nV.mean() > 150: return None        # that fabric is dark
    if nV.std()  > 34:  return None        # and smooth (hair/wood are not)
    if nS.mean() > 215: return None
    return float(nV.mean())

def find(bgr, ylo, yhi, min_contrast=28, amin=14, amax=600):
    """Return candidate (cx, cy, radius, contrast) badge blobs."""
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    V = hsv[:,:,2]
    # local background with the small bright blob removed
    bg = cv2.medianBlur(V, 25)
    diff = V.astype(np.int16) - bg.astype(np.int16)
    mask = (diff > min_contrast).astype(np.uint8)
    mask[:max(0,ylo), :] = 0
    mask[min(mask.shape[0],yhi):, :] = 0
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((2,2),np.uint8))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((3,3),np.uint8))
    num,lab,st,cent = cv2.connectedComponentsWithStats(mask, 8)
    out=[]
    for i in range(1,num):
        x,y,ww,hh,area = st[i]
        if not (amin <= area <= amax): continue
        if ww > 34 or hh > 34: continue
        ar = ww/max(hh,1)
        if not (0.35 <= ar <= 2.8): continue
        if area/float(max(ww*hh,1)) < 0.34: continue
        cx,cy = int(round(cent[i][0])), int(round(cent[i][1]))
        rb = fabric_ok(hsv, cx, cy)
        if rb is None: continue
        blob = (lab[y:y+hh, x:x+ww]==i)
        con = float(diff[y:y+hh, x:x+ww][blob].mean())
        rad = max(4.0, 0.5*np.sqrt(area/np.pi)*2.0)
        out.append((cx, cy, float(rad), con, int(area)))
    return out
