"""Check a cleaned video frame by frame, on the render, and show what it finds.

Two independent checks, because a single detector agreeing with itself is not evidence:

  SWEEP   run the mark detector over every frame of the OUTPUT. Anything it finds is
          a mark the cleaner missed, or a false positive -- either way it gets dumped
          as an image so it can be judged by eye rather than by score.

  SITES   at the positions where the ORIGINAL had a mark, measure how bright the same
          spot is in the output relative to the cloth around it. A mark that the
          classifier no longer recognises but that still sits there as a bright disc
          is caught here, where a template score would have passed it.
"""
import argparse, json, os, sys
import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import logo_scan as S
import logo_clean as C

RESID_MAX = 14.0   # how much brighter than surrounding cloth a repaired site may be


def sweep(path, templates, zones, limit=None):
    cap = cv2.VideoCapture(path)
    hits, i = {}, 0
    while True:
        ok, frame = cap.read()
        if not ok or (limit and i >= limit):
            break
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        fh = []
        for (bx, by, bw, bh) in S.candidate_blobs(gray, zones, hsv):
            sc, tpl = C.classify(gray, bx, by, bw, bh, templates)
            if sc >= C.DETECT_MIN:
                fh.append({"x": int(bx), "y": int(by), "w": int(bw), "h": int(bh),
                           "score": round(float(sc), 3), "tpl": tpl})
        if fh:
            hits[i] = fh
        i += 1
    cap.release()
    return hits, i


def residual(path_out, sites, pad=3):
    """At each original mark site, how far above the local cloth is the output still?"""
    cap = cv2.VideoCapture(path_out)
    worst, i = [], 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        for (x, y, w, h) in sites.get(i, []):
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY).astype(np.float32)
            r = max(3, int(max(w, h) / 2))
            H, W = gray.shape
            x0, y0 = max(0, x - r - 8), max(0, y - r - 8)
            x1, y1 = min(W, x + r + 9), min(H, y + r + 9)
            sub = gray[y0:y1, x0:x1]
            if sub.size < 25:
                continue
            yy, xx = np.mgrid[0:sub.shape[0], 0:sub.shape[1]]
            d2 = (xx - (x - x0)) ** 2 + (yy - (y - y0)) ** 2
            inner = d2 <= r * r
            ring = (d2 > (r + 3) ** 2)
            if inner.sum() < 4 or ring.sum() < 20:
                continue
            resid = float(np.percentile(sub[inner], 92) - np.median(sub[ring]))
            worst.append((resid, i, x, y, r))
        i += 1
    cap.release()
    worst.sort(reverse=True)
    return worst


def contact_sheet(path, items, out_png, zoom=6, cols=6, box=30):
    cap = cv2.VideoCapture(path)
    want = {}
    for (fr, x, y) in items:
        want.setdefault(fr, []).append((x, y))
    tiles, i = [], 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        for (x, y) in want.get(i, []):
            H, W = frame.shape[:2]
            x0, y0 = max(0, x - box), max(0, y - box)
            t = frame[y0:min(H, y0 + 2 * box), x0:min(W, x0 + 2 * box)]
            if t.size == 0:
                continue
            t = cv2.resize(t, (2 * box * zoom // 2, 2 * box * zoom // 2),
                           interpolation=cv2.INTER_NEAREST)
            cv2.putText(t, "f%d" % i, (4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                        (0, 0, 255), 1, cv2.LINE_AA)
            tiles.append(t)
        i += 1
    cap.release()
    if not tiles:
        return 0
    th, tw = tiles[0].shape[:2]
    rows = []
    for r in range(0, len(tiles), cols):
        row = tiles[r:r + cols]
        while len(row) < cols:
            row.append(np.zeros_like(tiles[0]))
        rows.append(np.hstack(row))
    cv2.imwrite(out_png, np.vstack(rows))
    return len(tiles)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--orig", required=True)
    ap.add_argument("--clean", required=True)
    ap.add_argument("--templates", required=True)
    ap.add_argument("--det")
    ap.add_argument("--sheet", default="verify_sheet.png")
    ap.add_argument("--report")
    a = ap.parse_args()

    templates = S.load_templates(a.templates)
    zones = S.caption_zones(a.det) if a.det else None

    oh, n_o = sweep(a.orig, templates, zones)
    ch, n_c = sweep(a.clean, templates, zones)
    sites = {f: [(d["x"], d["y"], d["w"], d["h"]) for d in v] for f, v in oh.items()}
    worst = residual(a.clean, sites)

    o_marks = sum(len(v) for v in oh.values())
    c_marks = sum(len(v) for v in ch.values())
    print("frames            : %d original / %d cleaned" % (n_o, n_c))
    print("frames with a hit : %d original -> %d cleaned" % (len(oh), len(ch)))
    print("total hits        : %d original -> %d cleaned" % (o_marks, c_marks))
    over = [w for w in worst if w[0] > RESID_MAX]
    print("sites still bright: %d of %d checked (>%+.0f gray over surrounding cloth)"
          % (len(over), len(worst), RESID_MAX))
    if worst:
        print("  worst residuals : " + ", ".join("%+.0f@f%d" % (w[0], w[1]) for w in worst[:8]))

    items = [(f, d["x"], d["y"]) for f, v in ch.items() for d in v][:36]
    items += [(w[1], w[2], w[3]) for w in over[:36 - len(items)]]
    k = contact_sheet(a.clean, items, a.sheet) if items else 0
    print("contact sheet     : %d tiles -> %s" % (k, a.sheet if k else "(nothing to show)"))

    if a.report:
        json.dump({"orig_frames_with_hits": sorted(oh), "clean_frames_with_hits": sorted(ch),
                   "clean_hits": {str(f): v for f, v in ch.items()},
                   "worst_residuals": [[round(w[0], 1), w[1], w[2], w[3]] for w in worst[:50]]},
                  open(a.report, "w", encoding="utf-8"), indent=1)


if __name__ == "__main__":
    main()
