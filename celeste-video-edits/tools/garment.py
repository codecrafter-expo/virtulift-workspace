"""garment.py - mark out where the leggings actually are, frame by frame.

Every earlier version of the logo detector was an attempt to answer one question
with proxies: is this small bright thing on the garment, or on the room? Brightness,
smoothness, area, circularity, saturation, stillness, a sky zone - each was a stand-in
for a fact none of them had access to. Reviewing the renders showed what that costs:
a creator's eye blurred out, a jacket zipper wiped off a chest, a smoke alarm erased
from a ceiling, a stroller wheel softened away - while real waistband marks on
thirteen clips survived untouched.

This pass answers the question directly, so the detector can stop guessing.

  POSE       MediaPipe PoseLandmarker gives shoulders, hips, knees and ankles. The
             leggings run from a little ABOVE the hip line - the waistband, which is
             exactly where these marks sit - down to the ankles.
  PERSON     MediaPipe's selfie segmenter gives the body silhouette, which trims the
             leg polygon back off the floor and the gap between the legs.

  garment = person AND below the waistband line

Both run in the video-edit venv, which carries mediapipe and a CUDA torch; the main
interpreter has neither. Landmarks are sampled at SAMPLE_FPS and held between
samples, because a hip does not move far in a tenth of a second, and the mask is
written at full frame rate so logodet.py can index it by frame number like the
logo mask.

A frame with no pose detected gets an EMPTY garment mask, which means no removal
happens there. That is deliberate: when this pass cannot say where the leggings are,
the safe answer is to touch nothing.

  <venv>/python.exe tools/garment.py --ids data/ids.txt --src <dir>
"""
import argparse
import json
import os
import subprocess
from concurrent.futures import ProcessPoolExecutor, as_completed

import cv2
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS = 'C:/Users/keita/.venvs/video-edit/models'
POSE_MODEL = os.path.join(MODELS, 'pose_landmarker_full.task')
SEG_MODEL = os.path.join(MODELS, 'selfie_segmenter.tflite')

SAMPLE_FPS = 10.0
# How far above the hip line the waistband reaches, as a fraction of the shoulder-to
# -hip distance. High-rise leggings sit well above the hip joint and the brand mark
# is usually ON that band, so this cannot be zero.
WAIST_LIFT = 0.34
# Shoulder-to-hip is a good scale only while the pose fit is good, and on a tight
# rear view it is not: MediaPipe still returns shoulders at full confidence but
# compresses the skeleton, reporting a 132px torso on a clip whose waistband is
# 156px above the hip line. The mask then began at mid-buttock, and a white circular
# brand tag measured at y=325 on that waistband was never seen in a single frame.
#
# Hip WIDTH comes from two landmarks that are both plainly visible in exactly those
# shots, and scales with the zoom the way the torso estimate fails to. The lift is
# the larger of the two readings, so a confident full-body pose is unaffected - on a
# full-body test clip it moved the waistband by 10px - while a close-up gets the
# lift it actually needs.
HIP_WIDTH_LIFT = 0.95
SIDE_PAD = 0.035         # fraction of frame width added either side of the legs
PERSON_THRESH = 0.55     # selfie-segmenter confidence for "this pixel is a person"
MASK_DILATE = 9          # px, so a mark right on the garment edge is still inside
# Pose drops out on exactly the shots that matter most - a tight rear view of the
# waistband, where no head and no arms are in frame. Segmentation keeps working
# there, so the waist line is held for a short window and intersected with the live
# person mask. Beyond the window the mask goes empty and nothing is removed.
HOLD_SECONDS = 2.0

L_SHOULDER, R_SHOULDER = 11, 12
L_HIP, R_HIP = 23, 24
L_ANKLE, R_ANKLE = 27, 28
# Hands and feet sit INSIDE the leg polygon whenever the arms hang down or the
# shoes are on the ground, and they are not leggings. Review found the creator's
# fingernails erased off her hand at three points of one clip, and the pale heel
# labels taken off both boots in another. Both are cut out of the mask by landmark.
HANDS = (15, 16, 17, 18, 19, 20, 21, 22)     # wrists, pinkies, index, thumbs
FEET = (29, 30, 31, 32)                      # heels and foot index
HAND_R = 0.62        # cut radius, as a multiple of hip width
FOOT_R = 0.55

# THE MASK MUST BE THE LEGGINGS, NOT THE OUTFIT.
#
# Pose and segmentation together give a waist-to-ankle region of the person, and
# review showed that is still too much: the top of it reaches a sweatshirt hem, a
# leather jacket, a t-shirt print and bare skin, and the detector duly erased a
# letter out of "COLORADO", a patch off a jacket, and a creator's bare foot.
# Raising or lowering the waistband only trades one of those against missing the
# waistband tag it exists to catch.
#
# So the region is TRIMMED by colour instead. The middle of the mask - mid-thigh,
# centre - is leggings in every clip in this set, whatever the shot. Its median
# colour in Lab is the reference, and pixels too far from it in hue or too far from
# it in lightness are dropped. Skin, a grey sweatshirt over black leggings, brown
# boots and a printed graphic all fail one or the other. Shading does not: a fold
# changes L a great deal and a and b hardly at all, which is why the lightness band
# is wide and the chroma radius is tight.
TRIM_CHROMA = 22     # max distance in the a/b plane from the leggings' own colour
TRIM_LIGHT = 44       # max |L - L_median|; a fold is darker, a lighter top is not
TRIM_MIN_PX = 400    # below this the sample is too small to characterise anything


def build_landmarker():
    from mediapipe.tasks import python as mp_python
    from mediapipe.tasks.python import vision
    opts = vision.PoseLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=POSE_MODEL),
        running_mode=vision.RunningMode.VIDEO,
        num_poses=1,
        min_pose_detection_confidence=0.4,
        min_pose_presence_confidence=0.4,
        min_tracking_confidence=0.4)
    return vision.PoseLandmarker.create_from_options(opts)


def build_segmenter():
    from mediapipe.tasks import python as mp_python
    from mediapipe.tasks.python import vision
    opts = vision.ImageSegmenterOptions(
        base_options=mp_python.BaseOptions(model_asset_path=SEG_MODEL),
        running_mode=vision.RunningMode.VIDEO,
        output_category_mask=True)
    return vision.ImageSegmenter.create_from_options(opts)


def waist_polygon(lm, W, H):
    """The quadrilateral the leggings occupy, from the waistband down to the ankles.

    Returns None when the landmarks needed are not visible enough to trust - a clip
    shot from the chest up has no leggings in frame, and guessing a polygon for it
    would re-create the problem this file exists to solve.
    """
    def pt(i):
        p = lm[i]
        return np.array([p.x * W, p.y * H]), getattr(p, 'visibility', 1.0)

    (lh, lhv), (rh, rhv) = pt(L_HIP), pt(R_HIP)
    (ls, lsv), (rs, rsv) = pt(L_SHOULDER), pt(R_SHOULDER)
    if min(lhv, rhv) < 0.35:
        return None

    hip_y = (lh[1] + rh[1]) / 2.0
    hip_w = abs(lh[0] - rh[0])
    lift = HIP_WIDTH_LIFT * hip_w
    if min(lsv, rsv) > 0.3:
        sh_y = (ls[1] + rs[1]) / 2.0
        lift = max(lift, WAIST_LIFT * max(1.0, hip_y - sh_y))
    waist_y = max(0.0, hip_y - lift)

    # Ankles are often out of frame; fall back to the bottom edge rather than
    # cutting the legs off halfway.
    (la, lav), (ra, rav) = pt(L_ANKLE), pt(R_ANKLE)
    # Stop AT the ankle, not past it. The old 2% overshoot reached into shoes and
    # boots, which is how a pair of heel labels got erased.
    bottom = max(la[1], ra[1]) if min(lav, rav) > 0.3 else float(H)
    bottom = min(float(H), bottom)

    pad = SIDE_PAD * W
    x0 = min(lh[0], rh[0], la[0], ra[0]) - pad
    x1 = max(lh[0], rh[0], la[0], ra[0]) + pad
    poly = np.array([[x0, waist_y], [x1, waist_y], [x1, bottom], [x0, bottom]],
                    np.int32)

    cuts = []
    for group, factor in ((HANDS, HAND_R), (FEET, FOOT_R)):
        for i in group:
            p, v = pt(i)
            if v > 0.3:
                cuts.append((int(p[0]), int(p[1]), max(6, int(factor * hip_w))))
    return poly, cuts


def trim_to_fabric(mask, bgr):
    """Drop anything in the mask that is not the colour of the leggings.

    The reference is taken from the middle of the mask itself - mid-thigh, centre -
    which is leggings in every clip here regardless of framing, so nothing has to be
    assumed about what colour the leggings are.
    """
    ys, xs = np.nonzero(mask)
    if ys.size < TRIM_MIN_PX:
        return mask
    y0, y1 = np.percentile(ys, [30, 70])
    x0, x1 = np.percentile(xs, [25, 75])
    core = ((ys >= y0) & (ys <= y1) & (xs >= x0) & (xs <= x1))
    if core.sum() < TRIM_MIN_PX:
        core = np.ones_like(ys, bool)

    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB)
    samp = lab[ys[core], xs[core]].astype(np.float32)
    L0, a0, b0 = np.median(samp, axis=0)

    sub = lab.astype(np.float32)
    da = sub[:, :, 1] - a0
    db = sub[:, :, 2] - b0
    keep = ((da * da + db * db) <= TRIM_CHROMA * TRIM_CHROMA) &            (np.abs(sub[:, :, 0] - L0) <= TRIM_LIGHT)
    out = cv2.bitwise_and(mask, (keep.astype(np.uint8)) * 255)
    # Close pinholes the threshold punches in otherwise-continuous fabric.
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    return cv2.morphologyEx(out, cv2.MORPH_CLOSE, k)


def one(vid, src, out_dir, mask_dir):
    import mediapipe as mp
    path = os.path.join(src, vid + '.mp4')
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
    H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
    step = max(1, int(round(fps / SAMPLE_FPS)))

    land = build_landmarker()
    seg = build_segmenter()
    kern = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (MASK_DILATE, MASK_DILATE))

    os.makedirs(mask_dir, exist_ok=True)
    mask_path = os.path.join(mask_dir, vid + '.mkv')
    enc = subprocess.Popen(
        ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'gray',
         '-s', '%dx%d' % (W, H), '-r', '%.6f' % fps, '-i', 'pipe:0',
         '-c:v', 'ffv1', '-level', '3', '-pix_fmt', 'gray', mask_path],
        stdin=subprocess.PIPE)

    blank = np.zeros((H, W), np.uint8)
    current = blank
    fi = 0
    n_with = 0
    n_pose = 0
    n_held = 0
    coverage = []
    last_poly = None
    last_cuts = None
    last_t = -1e9
    hold = HOLD_SECONDS
    while True:
        ok, frame = cap.read()
        if not ok or frame is None:
            break
        if fi % step == 0:
            t = fi / fps
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            ts = int(t * 1000)
            try:
                pres = land.detect_for_video(image, ts)
            except Exception:
                pres = None
            poly = cuts = None
            if pres is not None and pres.pose_landmarks:
                got = waist_polygon(pres.pose_landmarks[0], W, H)
                if got is not None:
                    poly, cuts = got
            if poly is not None:
                last_poly, last_cuts, last_t = poly, cuts, t
                n_pose += 1
            elif last_poly is not None and (t - last_t) <= hold:
                poly, cuts = last_poly, last_cuts
                n_held += 1

            if poly is None:
                current = blank
            else:
                legs = np.zeros((H, W), np.uint8)
                cv2.fillPoly(legs, [poly], 255)
                # confidence_masks[0] is the person probability - verified against
                # hip and knee landmarks (1.000 on the body, 0.000 in a background
                # corner). Reading the category mask instead meant guessing its
                # polarity per frame, and the guess inverted on close-ups: one test
                # clip came back with the kitchen counter masked and the leggings
                # left out.
                try:
                    sres = seg.segment_for_video(image, ts)
                    conf = np.squeeze(np.asarray(sres.confidence_masks[0].numpy_view()))
                    if conf.shape != (H, W):
                        conf = cv2.resize(conf, (W, H))
                    person = (conf >= PERSON_THRESH).astype(np.uint8) * 255
                except Exception:
                    person = np.full((H, W), 255, np.uint8)
                current = cv2.bitwise_and(legs, person)
                for cx, cy, r in (cuts or ()):
                    cv2.circle(current, (cx, cy), r, 0, -1)
                current = trim_to_fabric(current, frame)
                current = cv2.dilate(current, kern)
            if current.any():
                n_with += 1
            coverage.append(float((current > 0).mean()))
        enc.stdin.write(current.tobytes())
        fi += 1

    cap.release()
    enc.stdin.close()
    enc.wait()
    land.close()
    seg.close()

    rec = {'id': vid, 'width': W, 'height': H, 'fps': round(fps, 3), 'frames': fi,
           'sampled': len(coverage), 'samples_with_garment': n_with,
           'samples_pose': n_pose, 'samples_held': n_held,
           'mean_coverage': round(float(np.mean(coverage)) if coverage else 0.0, 4),
           'mask': os.path.relpath(mask_path, HERE).replace('\\', '/')}
    with open(os.path.join(out_dir, vid + '.json'), 'w', encoding='utf-8') as f:
        json.dump(rec, f, indent=1)
    return rec


def _safe(vid, src, out, mask_dir):
    try:
        return True, one(vid, src, out, mask_dir)
    except Exception as e:
        return False, '%s: %s' % (type(e).__name__, e)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ids', default=os.path.join(HERE, 'data', 'ids.txt'))
    ap.add_argument('--src', required=True)
    ap.add_argument('--out', default=os.path.join(HERE, 'data', 'garment'))
    ap.add_argument('--only', default=None)
    ap.add_argument('--workers', type=int, default=3)
    ap.add_argument('--force', action='store_true')
    a = ap.parse_args()

    ids = [x.strip() for x in open(a.ids, encoding='utf-8') if x.strip()]
    if a.only:
        ids = [x for x in ids if x in set(a.only.split(','))]
    os.makedirs(a.out, exist_ok=True)
    mask_dir = os.path.join(a.out, 'mask')
    todo = [i for i in ids
            if a.force or not os.path.exists(os.path.join(a.out, i + '.json'))]
    print('garment pass for %d of %d (workers=%d)' % (len(todo), len(ids), a.workers),
          flush=True)
    n = 0
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        futs = {ex.submit(_safe, vid, a.src, a.out, mask_dir): vid for vid in todo}
        for f in as_completed(futs):
            vid = futs[f]
            n += 1
            ok, r = f.result()
            if ok:
                print('[%3d/%3d] ok  %s  garment in %d/%d samples (pose %d, held %d),'
                      ' mean coverage %.3f'
                      % (n, len(todo), vid, r['samples_with_garment'], r['sampled'],
                         r['samples_pose'], r['samples_held'], r['mean_coverage']),
                      flush=True)
            else:
                print('[%3d/%3d] ERR %s  %s' % (n, len(todo), vid, r), flush=True)


if __name__ == '__main__':
    main()
