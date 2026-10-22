import sys, os, numpy as np, cv2

src, outdir = sys.argv[1], sys.argv[2]
os.makedirs(outdir, exist_ok=True)

cap = cv2.VideoCapture(src); frames = []
while True:
    ok, f = cap.read()
    if not ok: break
    frames.append(f)
cap.release()

# burned-in caption box, measured from per-pixel temporal variance across all 320 frames
BOX = (232, 598, 488, 704)

def repair(f, dy):
    """Poisson-clone clean blanket texture from dy pixels away over the caption box."""
    x0, y0, x1, y1 = BOX
    patch = f[y0+dy:y1+dy, x0:x1].copy()
    m = np.zeros((y1-y0, x1-x0), np.uint8); m[3:-3, 3:-3] = 255
    return cv2.seamlessClone(patch, f, m, ((x0+x1)//2, (y0+y1)//2), cv2.NORMAL_CLONE)

FPS = 30.0
SHOTS = [
    ("01-full-spread-on-bed", 2.00, 130, (14, 520, 720, 1238)),
    ("02-edge-and-loft",      5.50, 150, (104, 596, 716, 1100)),
    ("03-lifted-volume",      0.00, 128, (158, 236, 720, 1052)),
]
LONG_EDGE = 1600

for name, t, dy, (cx0, cy0, cx1, cy1) in SHOTS:
    idx = int(round(t * FPS))
    img = repair(frames[idx], dy)[cy0:cy1, cx0:cx1]
    h, w = img.shape[:2]
    s = LONG_EDGE / max(h, w)
    if s > 1:
        img = cv2.resize(img, (round(w*s), round(h*s)), interpolation=cv2.INTER_LANCZOS4)
    cv2.imwrite(os.path.join(outdir, name + ".png"), img, [cv2.IMWRITE_PNG_COMPRESSION, 6])
    print(f"{name}.png  <- t={t:.2f}s (frame {idx})  crop {w}x{h}  out {img.shape[1]}x{img.shape[0]}")
