"""Measure where the printing sits on the card, in card coordinates.

Placing replacement artwork by frame coordinates means re-deriving the position
every frame and getting jitter. Placing it by CARD coordinates means measuring
once: the printing is physically fixed to the card, so its canonical position is
a constant, and the per-frame quad carries it wherever the card goes.

Reports the median over every frame where both the card and the wordmark were
found, plus the spread, so a bad fit shows up as disagreement rather than
quietly shifting the answer.
"""
import sys, os, json, subprocess
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from card import card_quad, card_blob

vid = sys.argv[1]
ocr = json.load(open(sys.argv[2]))["hits"]
outp = sys.argv[3]

s = json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0",
    "-show_entries","stream=width,height","-of","json",vid],
    capture_output=True,text=True).stdout)["streams"][0]
W, H = int(s["width"]), int(s["height"])
want = {int(k) for k in ocr}

pr = subprocess.Popen(["ffmpeg","-v","error","-i",vid,"-f","rawvideo","-pix_fmt","bgr24","-"],
                      stdout=subprocess.PIPE, bufsize=W*H*3*8)
n = W*H*3; i = 0
rows, glyphs = [], []
CAN = np.float32([[0,0],[1,0],[1,1],[0,1]])
mx = max(want)
while i <= mx:
    b = pr.stdout.read(n)
    if len(b) < n: break
    if i in want:
        f = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        q, how = card_quad(f)
        if q is not None and how == "quad":
            Minv = cv2.getPerspectiveTransform(q, CAN)
            # Both marks are measured the same way - as white ink on the card,
            # pooled by band - rather than from the OCR box. OCR brackets
            # mirrored type inconsistently (sometimes only part of the word),
            # and a loose box inverse-warps into a very loose canonical figure:
            # measuring it that way gave u0=0.03..u1=1.04, i.e. the full card.
            blob = card_blob(f)
            if blob is not None:
                hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
                card = cv2.dilate(blob, np.ones((9,9), np.uint8), 2).astype(bool)
                white = (hsv[:,:,2] > 150) & (hsv[:,:,1] < 70) & card
                wm = white.astype(np.uint8)
                nn, lab, st, cen = cv2.connectedComponentsWithStats(
                    cv2.morphologyEx(wm, cv2.MORPH_CLOSE, np.ones((7,7),np.uint8)), 8)
                wparts = []
                for k in range(1, nn):
                    gx, gy, gw, gh, ga = st[k]
                    if ga < 40: continue
                    pts = np.float32([[[gx,gy]],[[gx+gw,gy]],[[gx+gw,gy+gh]],[[gx,gy+gh]]])
                    cc = cv2.perspectiveTransform(pts, Minv).reshape(-1, 2)
                    u0,v0,u1,v1 = cc[:,0].min(), cc[:,1].min(), cc[:,0].max(), cc[:,1].max()
                    if not (0.02 < u0 and u1 < 0.98):
                        continue
                    if 0.52 < v0 and v1 < 0.78 and ga >= 60:
                        glyphs.append([u0, v0, u1, v1])      # the figure glyph
                    elif 0.24 < v0 and v1 < 0.56 and ga >= 150:
                        # the CLOSE merges the whole word into one blob, so this
                        # is normally a single component, not a letter
                        wparts.append([u0, v0, u1, v1])
                if len(wparts) >= 1:
                    wp = np.array(wparts)
                    rows.append([wp[:,0].min(), wp[:,1].min(), wp[:,2].max(), wp[:,3].max()])
    i += 1
pr.stdout.close(); pr.wait()

def summarise(name, arr):
    a = np.array(arr)
    if not len(a):
        print(name, "NO DATA"); return None
    med = np.median(a, axis=0)
    iqr = np.percentile(a, 75, axis=0) - np.percentile(a, 25, axis=0)
    print("%-9s n=%-4d u0=%.3f v0=%.3f u1=%.3f v1=%.3f   (IQR %.3f %.3f %.3f %.3f)"
          % (name, len(a), *med, *iqr))
    return med.tolist()

word = summarise("wordmark", rows)
glyph = summarise("glyph", glyphs)
json.dump({"wordmark": word, "glyph": glyph, "n_word": len(rows), "n_glyph": len(glyphs)},
          open(outp, "w"), indent=1)
print("->", outp)
