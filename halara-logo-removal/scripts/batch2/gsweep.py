"""Sweep the garment itself, densely, and show it big enough to judge.

Every automated screen tried on the one confirmed garment glyph failed. Against
rank 14 of the first batch (white mark on navy legging, frames 205-235):

  glyph template @0.42 / @0.36    0 of 31 frames
  shape-only disc detector        0 of 31 frames   (needs 58% fill; a letter has ~45%)
  stroke morphology               25 of 31 frames  - but 17 spots/frame of seams and glints
  template rescoring of those     useless: the mark peaks at 0.385 while 938
                                  noise spots in the same clip score higher
  ranking by persistence, peak
  score, mean score, size band    mark sorts 43rd-97th of 225; never page one

A 20px letterform at this resolution simply does not separate from fabric seams
by any statistic tried. So stop screening and look at the garment: pose
landmarks give the hip-to-knee region, which is where the mark is printed, and
cropping to it shows a 20px mark at about 60px - large enough to recognise -
while cutting the area searched by roughly five times.

This is a complete sweep of that region at a fixed stride, not a sample of
candidates, so it has no gate to be blind behind. What it costs is looking.

Usage: gsweep.py VID [stride] [video_path] [outtag]
"""
import os, sys, json, subprocess
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(HERE, "work")
VID = os.path.join(HERE, "videos")
OUT = os.path.join(W, "gsweep"); os.makedirs(OUT, exist_ok=True)

TILE = 132
COLS = 8
ROWS = 6
PER = COLS * ROWS
STRIDE = 5

import mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions

MODEL = os.path.join(os.path.dirname(HERE), "models", "pose_landmarker_lite.task")
_pose = vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=MODEL),
    running_mode=vision.RunningMode.IMAGE,
    num_poses=1, min_pose_detection_confidence=0.35,
    min_pose_presence_confidence=0.35))
L_SHO, R_SHO = 11, 12
L_HIP, R_HIP = 23, 24
L_KNE, R_KNE = 25, 26


def roi(frame):
    """Hip-to-knee box from pose; None when no person is found."""
    h, w = frame.shape[:2]
    img = mp.Image(image_format=mp.ImageFormat.SRGB,
                   data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
    res = _pose.detect(img)
    if not res.pose_landmarks:
        return None
    lm = res.pose_landmarks[0]

    def pt(i):
        p = lm[i]
        return (p.x * w, p.y * h, getattr(p, "visibility", 1.0))

    hips = [pt(L_HIP), pt(R_HIP)]
    knees = [pt(L_KNE), pt(R_KNE)]
    shos = [pt(L_SHO), pt(R_SHO)]
    if max(p[2] for p in hips) < 0.3:
        return None
    hy = np.mean([p[1] for p in hips if p[2] > 0.2] or [h * 0.5])
    sy = np.mean([p[1] for p in shos if p[2] > 0.2] or [hy - h * 0.2])
    ky = np.mean([p[1] for p in knees if p[2] > 0.2] or [hy + (hy - sy) * 0.9])
    # waistband sits above the hip joint; reach up a third of the torso
    y0 = hy - 0.38 * abs(hy - sy)
    y1 = ky + 0.10 * abs(ky - hy)
    xs = [p[0] for p in hips + knees if p[2] > 0.2]
    if not xs:
        return None
    cx = float(np.mean(xs))
    half = max(60.0, (max(xs) - min(xs)) * 0.95, abs(y1 - y0) * 0.42)
    x0, x1 = cx - half, cx + half
    x0, x1 = max(0, int(x0)), min(w, int(x1))
    y0, y1 = max(0, int(y0)), min(h, int(y1))
    if x1 - x0 < 24 or y1 - y0 < 24:
        return None
    return x0, y0, x1, y1


def main(vid, stride=STRIDE, path=None, tag=""):
    path = path or os.path.join(VID, vid + ".mp4")
    pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                         "stream=width,height,nb_frames", "-of", "csv=p=0", path],
                        capture_output=True, text=True).stdout.strip().split(",")
    w, h = int(pr[0]), int(pr[1])
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo",
                            "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE,
                           stderr=subprocess.DEVNULL, bufsize=w * h * 3 * 4)
    n = w * h * 3
    tiles, i, nopose = [], 0, 0
    last = None
    while True:
        b = dec.stdout.read(n)
        if len(b) < n:
            break
        if i % stride == 0:
            f = np.frombuffer(b, np.uint8).reshape(h, w, 3)
            r = roi(f)
            if r is None:
                nopose += 1
                r = last if last else (0, h // 3, w, h)   # fall back to the lower frame
            else:
                last = r
            x0, y0, x1, y1 = r
            sub = f[y0:y1, x0:x1]
            if sub.size:
                tiles.append((i, cv2.resize(sub, (TILE - 2, TILE - 2),
                                            interpolation=cv2.INTER_CUBIC)))
        i += 1
    dec.stdout.close(); dec.kill()

    made = []
    for page in range(0, len(tiles), PER):
        chunk = tiles[page:page + PER]
        rows = -(-len(chunk) // COLS)
        img = np.full((rows * TILE, COLS * TILE, 3), 18, np.uint8)
        for k, (fi, t) in enumerate(chunk):
            r, c = divmod(k, COLS)
            img[r * TILE + 1:r * TILE + TILE - 1, c * TILE + 1:c * TILE + TILE - 1] = t
            cv2.putText(img, str(fi), (c * TILE + 4, r * TILE + 14),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.40, (0, 0, 0), 3)
            cv2.putText(img, str(fi), (c * TILE + 4, r * TILE + 14),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.40, (60, 255, 255), 1)
        for r in range(rows + 1):
            cv2.line(img, (0, r * TILE), (COLS * TILE, r * TILE), (60, 60, 60), 1)
        for c in range(COLS + 1):
            cv2.line(img, (c * TILE, 0), (c * TILE, rows * TILE), (60, 60, 60), 1)
        dst = os.path.join(OUT, "%s%s_s%d.png" % (vid, tag, page // PER))
        cv2.imwrite(dst, img)
        made.append(dst)
    print("%s: %d frames, stride %d -> %d tiles, %d page(s), %d without pose"
          % (vid, i, stride, len(tiles), len(made), nopose))
    return made


if __name__ == "__main__":
    main(sys.argv[1],
         int(sys.argv[2]) if len(sys.argv) > 2 else STRIDE,
         sys.argv[3] if len(sys.argv) > 3 else None,
         sys.argv[4] if len(sys.argv) > 4 else "")
