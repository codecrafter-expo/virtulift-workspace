"""sheet.py - contact sheets of the finished files, for looking at.

The verifier proves the words are present and the brand is gone. It cannot tell you
that the offer block landed on the one dark patch of a bright frame, or that the
wordmark is sitting on the creator's forehead. That needs eyes, and eyes need the
whole set laid out rather than 85 players opened one at a time.

Two modes:

  per clip   six frames spread across one output, side by side with the SOURCE frame
             at the same timestamp when --compare is given, so a removal can be
             checked against what was there before.
  grid       one frame from each of many clips, tiled, for sweeping the whole set.

  python tools/sheet.py --ids data/ids.txt --compare --src <dir>
  python tools/sheet.py --grid --per-row 6
"""
import argparse
import json
import os
import subprocess

import cv2
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def grab(path, t, width):
    r = subprocess.run(
        ['ffmpeg', '-v', 'error', '-ss', '%.3f' % t, '-i', path, '-frames:v', '1',
         '-vf', 'scale=%d:-2' % width, '-f', 'image2pipe', '-vcodec', 'png', '-'],
        capture_output=True, timeout=120)
    if r.returncode != 0 or not r.stdout:
        return None
    arr = np.frombuffer(r.stdout, np.uint8)
    return cv2.imdecode(arr, cv2.IMREAD_COLOR)


def duration(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                        '-of', 'csv=p=0', path], capture_output=True, text=True)
    try:
        return float((r.stdout or '0').strip())
    except ValueError:
        return 0.0


LABEL_H = 22


def label(img, text):
    """Caption the cell BELOW the frame, never on top of it.

    The first version drew the label bar over the top 22px of each cell. On a 300px
    wide cell that is the top 4% of the frame - exactly where the wordmark sits when
    it is placed at the top. Three reviewers independently reported "CELESTE L'AMOUR
    missing entirely" on clips where it was present and perfectly legible in the MP4.
    A review tool that hides the thing under review is worse than no review tool.
    """
    out = np.zeros((img.shape[0] + LABEL_H, img.shape[1], 3), np.uint8)
    out[:img.shape[0]] = img
    cv2.putText(out, text, (5, img.shape[0] + 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45,
                (255, 255, 255), 1, cv2.LINE_AA)
    return out


def tile(cells, cols):
    cells = [c for c in cells if c is not None]
    if not cells:
        return None
    h = max(c.shape[0] for c in cells)
    w = max(c.shape[1] for c in cells)
    rows = (len(cells) + cols - 1) // cols
    out = np.zeros((rows * h, cols * w, 3), np.uint8)
    for i, c in enumerate(cells):
        r, q = divmod(i, cols)
        out[r * h:r * h + c.shape[0], q * w:q * w + c.shape[1]] = c
    return out


def per_clip(vid, out_dir, src_dir, dest, n, width, compare):
    path = os.path.join(out_dir, vid + '.mp4')
    if not os.path.exists(path):
        return False
    dur = duration(path)
    # Skip the first 0.4s: the plate fades in over 0.3-0.75s and a frame caught
    # mid-fade looks like a bug rather than a design.
    times = [max(0.5, dur * f) for f in (0.08, 0.25, 0.42, 0.58, 0.75, 0.92)][:n]
    cells = []
    for t in times:
        a = grab(path, t, width)
        if a is None:
            continue
        cells.append(label(a, '%s  %.1fs' % (vid[-6:], t)))
        if compare:
            b = grab(os.path.join(src_dir, vid + '.mp4'), t, width)
            if b is not None:
                if b.shape[0] != a.shape[0]:
                    b = cv2.resize(b, (a.shape[1], a.shape[0]))
                cells.append(label(b, 'SOURCE %.1fs' % t))
    sheet = tile(cells, 4 if compare else 3)
    if sheet is None:
        return False
    cv2.imwrite(os.path.join(dest, vid + '.jpg'), sheet,
                [cv2.IMWRITE_JPEG_QUALITY, 86])
    return True


def grid(ids, out_dir, dest, per_row, width, at):
    cells = []
    for vid in ids:
        path = os.path.join(out_dir, vid + '.mp4')
        if not os.path.exists(path):
            continue
        d = duration(path)
        img = grab(path, max(0.6, d * at), width)
        if img is not None:
            cells.append(label(img, vid[-7:]))
    sheet = tile(cells, per_row)
    if sheet is None:
        return 0
    cv2.imwrite(os.path.join(dest, 'grid.jpg'), sheet, [cv2.IMWRITE_JPEG_QUALITY, 84])
    return len(cells)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ids', default=os.path.join(HERE, 'data', 'ids.txt'))
    ap.add_argument('--out', default=os.path.join(HERE, 'out'))
    ap.add_argument('--src', default=None)
    ap.add_argument('--dest', default=os.path.join(HERE, 'qc', 'sheets'))
    ap.add_argument('--frames', type=int, default=6)
    ap.add_argument('--width', type=int, default=300)
    ap.add_argument('--compare', action='store_true')
    ap.add_argument('--grid', action='store_true')
    ap.add_argument('--per-row', type=int, default=6)
    ap.add_argument('--at', type=float, default=0.35)
    ap.add_argument('--only', default=None)
    a = ap.parse_args()

    ids = [x.strip() for x in open(a.ids, encoding='utf-8') if x.strip()]
    if a.only:
        ids = [x for x in ids if x in set(a.only.split(','))]
    os.makedirs(a.dest, exist_ok=True)

    if a.grid:
        n = grid(ids, a.out, a.dest, a.per_row, a.width, a.at)
        print('grid of %d clips -> %s' % (n, os.path.join(a.dest, 'grid.jpg')))
        return
    made = 0
    for vid in ids:
        if per_clip(vid, a.out, a.src, a.dest, a.frames, a.width,
                    a.compare and a.src):
            made += 1
            print('sheet %s' % vid, flush=True)
    print('%d sheets -> %s' % (made, a.dest))


if __name__ == '__main__':
    main()
