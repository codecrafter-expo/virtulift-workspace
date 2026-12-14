"""
price_review_sheets.py - contact sheets for the low-confidence ON-SCREEN price candidates.

OCR can misread "$79" as "579" or drop the "$" entirely, so a bare number next to price words is
only a candidate. This renders each candidate's frame (with the box, when there is one) into
numbered sheets so a person - or Claude reading the images - can say yes/no per cell. Decisions go
into review.json as {"<id>|screen|$<value>": "yes"|"no"}; price_classify.py reads them back.

Speech candidates need no sheet: their context string in review_candidates.json is enough.

  C:/Users/keita/.venvs/video-edit/Scripts/python.exe -I price_review_sheets.py \
      --candidates review_candidates.json --videos <dir> --out <sheets dir> [--per 12]
"""
import argparse, json, os, sys

import cv2
import numpy as np

CELL_W, CELL_H, ZOOM_H, CAP_H = 300, 533, 170, 44


def grab(path, t):
    cap = cv2.VideoCapture(path)
    cap.set(cv2.CAP_PROP_POS_MSEC, max(0.0, t) * 1000.0)
    ok, f = cap.read()
    cap.release()
    return f if ok else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--candidates", required=True)
    ap.add_argument("--videos", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--per", type=int, default=12)
    ap.add_argument("--cols", type=int, default=4)
    a = ap.parse_args()

    cands = [c for c in json.load(open(a.candidates, encoding="utf-8")) if c["src"] == "screen"]
    seen, uniq = set(), []
    for c in cands:                       # one cell per review key
        if c["key"] not in seen:
            seen.add(c["key"])
            uniq.append(c)
    os.makedirs(a.out, exist_ok=True)
    index = []
    for s0 in range(0, len(uniq), a.per):
        chunk = uniq[s0:s0 + a.per]
        rows = (len(chunk) + a.cols - 1) // a.cols
        ch = ZOOM_H + CELL_H + CAP_H
        sheet = np.full((rows * ch, a.cols * CELL_W, 3), 255, np.uint8)
        for i, c in enumerate(chunk):
            n = s0 + i + 1
            f = grab(os.path.join(a.videos, c["id"] + ".mp4"), c.get("frame_t", c["t0"]))
            r, k = divmod(i, a.cols)
            x, y = k * CELL_W, r * ch
            if f is not None:
                H, W = f.shape[:2]
                if c.get("box"):
                    x0, y0, x1, y1 = c["box"]
                    # zoom: the box plus a margin, so the reviewer sees the words around the number
                    mh = max(40, 2 * (y1 - y0))
                    zx0, zy0 = max(0, x0 - 160), max(0, y0 - mh)
                    zx1, zy1 = min(W, x1 + 160), min(H, y1 + mh)
                    z = f[zy0:zy1, zx0:zx1].copy()
                    cv2.rectangle(z, (x0 - zx0 - 3, y0 - zy0 - 3), (x1 - zx0 + 3, y1 - zy0 + 3), (0, 0, 255), 2)
                    s_ = min(CELL_W / z.shape[1], ZOOM_H / z.shape[0])
                    z = cv2.resize(z, (int(z.shape[1] * s_), int(z.shape[0] * s_)), interpolation=cv2.INTER_CUBIC)
                    sheet[y:y + z.shape[0], x:x + z.shape[1]] = z
                    cv2.rectangle(f, (x0 - 4, y0 - 4), (x1 + 4, y1 + 4), (0, 0, 255), 4)
                sheet[y + ZOOM_H:y + ZOOM_H + CELL_H, x:x + CELL_W] = cv2.resize(f, (CELL_W, CELL_H), interpolation=cv2.INTER_AREA)
            cap = "#%d  rank %d  read: %s" % (n, c["rank"], ("$%g" % c["value"]))
            cv2.putText(sheet, cap, (x + 6, y + ZOOM_H + CELL_H + 30), cv2.FONT_HERSHEY_SIMPLEX, 0.62, (0, 0, 0), 2)
            index.append({"cell": n, "sheet": s0 // a.per + 1, "key": c["key"], "id": c["id"], "rank": c["rank"],
                          "value": c["value"], "t": c.get("frame_t", c["t0"]), "context": c["context"][:160]})
        cv2.imwrite(os.path.join(a.out, "sheet_%02d.jpg" % (s0 // a.per + 1)), sheet, [cv2.IMWRITE_JPEG_QUALITY, 80])
    json.dump(index, open(os.path.join(a.out, "index.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("%d screen candidates -> %d sheets in %s" % (len(uniq), (len(uniq) + a.per - 1) // a.per, a.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
