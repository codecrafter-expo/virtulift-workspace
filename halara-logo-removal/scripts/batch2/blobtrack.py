"""Locate the garment mark from the picture, not from a reported coordinate.

The review answers WHEN well: a reviewer looking at a page of crops says which
frames carry a mark, and a second pass at full resolution confirms it. It
answers WHERE badly. Measuring the returned boxes against the frames showed
about half unusable - the mark pinned to an edge, boxes 286 and 320 pixels wide
for a 20-pixel glyph, one box with no bright mark in it at all - and the obvious
repair, snapping to the brightest blob nearby, moved three of them 200-460
pixels onto a shoe, a chrome rail and a highlight. All three looked plausible as
a number and were wrong the moment they were drawn.

So the coordinate never comes from a reported box. It comes from the frames:

  find    inside the pose region only, every small bright compact blob. On its
          own this is a bad detector - fabric highlights, zips, jewellery and
          lint all qualify - which is why nothing is decided here.

  link    join blobs across consecutive sampled frames when they are close
          enough to be the same thing moving. A printed mark travels with the
          garment, smoothly and slowly; a specular highlight appears, jumps and
          dies.

  choose  put the surviving chains on one sheet, one row each, and pick the row
          by looking at it.

That last step is not a formality. Ranking the chains by persistence times
contrast put a chrome rail in first place on rank 23 and the real glyph outside
the top three - the glyph was never rejected by any filter, only out-ranked. So
the ranking orders the rows and decides nothing.

Appearance still has to be checked on the sheet - the rank-65 template track
held 161 frames of a flat red sleeve and reported success. Nothing here is
evidence on its own.

Usage: blobtrack.py RANGES.json OUT.json [sheetdir]
  RANGES.json: [{"vid":..., "rank":..., "f0":..., "f1":...}, ...]
"""
import os, sys, json, subprocess
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gsweep

A_MIN, A_MAX = 10, 300       # bright-pixel area of a printed mark, measured
ASPECT = 4.0
STEP = 2                     # sample every Nth frame inside a range
JUMP = 26                    # px a mark may move between sampled frames
MINLEN = 4                   # chain this short is a flicker, not print
PAD = 0.14                   # grow the pose box; marks sit near its edge
BOXPAD = 7
CELL = 112
COLS = 10
CHAINS = 8                   # rows on the sheet; the ranking only orders them


def blobs(gray, ox, oy):
    """Small bright structures, found by top-hat rather than by a threshold.

    A threshold at mean + k*sigma is a statement about the whole window, so what
    it finds depends on what else is in the window. On rank 23 the glyph sits a
    few pixels from a lit garment edge: in a 28px cell it is the brightest thing
    there and in a 220px search window it is below the threshold the edge sets,
    so the same mark was found or missed depending on how much context the
    caller happened to pass in. That is not a property of the mark.

    A top-hat subtracts a locally-opened image, which removes anything wider
    than the kernel - edges, limbs, walls, gradients - and leaves small bright
    structures standing wherever they are. The mark is then measured against its
    own neighbourhood instead of against the brightest thing in the frame.
    """
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))
    th = cv2.morphologyEx(gray, cv2.MORPH_TOPHAT, k)
    found = []
    for cut in (max(14.0, th.mean() + 3.0 * th.std()),
                max(10.0, th.mean() + 2.0 * th.std()),
                max(8.0, th.mean() + 1.3 * th.std())):
        n, lbl, st, cen = cv2.connectedComponentsWithStats((th > cut).astype(np.uint8), 8)
        for i in range(1, n):
            a = int(st[i, cv2.CC_STAT_AREA])
            w, h = int(st[i, cv2.CC_STAT_WIDTH]), int(st[i, cv2.CC_STAT_HEIGHT])
            if not (A_MIN <= a <= A_MAX) or w < 4 or h < 4:
                continue
            if max(w, h) / max(1.0, min(w, h)) > ASPECT:
                continue
            m = (lbl == i)
            found.append({"x": float(cen[i][0]) + ox, "y": float(cen[i][1]) + oy,
                          "w": w, "h": h, "area": a,
                          "contrast": round(float(th[m].mean()), 1)})
    # the three cuts re-find the same blob; keep the strongest of each cluster
    found.sort(key=lambda b: -b["contrast"])
    keep = []
    for b in found:
        if all((b["x"] - q["x"]) ** 2 + (b["y"] - q["y"]) ** 2 > 81 for q in keep):
            keep.append(b)
    return keep


def read(path, lo, hi, step):
    """Decode a contiguous range once and keep the sampled frames.

    An eq(n,..) term per wanted frame is exact but ffmpeg's expression parser
    refuses a list this long - 101 terms came back as a parse error and an empty
    result, which read as "seed frame not decoded". between() is one term for
    any range, and the thinning happens here where there is no limit.
    """
    pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                         "-show_entries", "stream=width,height", "-of", "csv=p=0", path],
                        capture_output=True, text=True).stdout.strip().split(",")
    w, h = int(pr[0]), int(pr[1])
    lo = max(0, lo)
    if hi < lo:
        return {}, w, h
    want = set(range(lo, hi + 1, step))
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path,
                            "-vf", r"select='between(n\,%d\,%d)'" % (lo, hi),
                            "-vsync", "0", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                           stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                           bufsize=w * h * 3 * 4)
    n, got = w * h * 3, {}
    for f in range(lo, hi + 1):
        b = dec.stdout.read(n)
        if len(b) < n:
            break
        if f in want:
            got[f] = np.frombuffer(b, np.uint8).reshape(h, w, 3).copy()
    dec.stdout.close(); dec.kill()
    return got, w, h


def chains(perframe, step):
    """Link blobs between consecutive sampled frames into chains."""
    fs = sorted(perframe)
    live, done = [], []
    for i, f in enumerate(fs):
        gap = f - fs[i - 1] if i else 0
        reach = JUMP * max(1, gap / float(step))
        nxt, used = [], set()
        for ch in live:
            lf, lb = ch[-1]
            if gap and f - lf > step * 2:
                done.append(ch)
                continue
            best, bd = None, 1e9
            for j, b in enumerate(perframe[f]):
                if j in used:
                    continue
                d = ((b["x"] - lb["x"]) ** 2 + (b["y"] - lb["y"]) ** 2) ** 0.5
                if d < bd and d <= reach:
                    bd, best = d, j
            if best is None:
                done.append(ch)
            else:
                used.add(best)
                ch.append((f, perframe[f][best]))
                nxt.append(ch)
        for j, b in enumerate(perframe[f]):
            if j not in used:
                nxt.append([(f, b)])
        live = nxt
    return done + live


def draw(got, chs, dst, title):
    """One row per candidate chain, so the sheet is read as a choice, not a yes/no."""
    LM = 86
    rows = []
    for ci, c in enumerate(chs):
        step = max(1, len(c) // COLS)
        cells = []
        for f, b in c[::step][:COLS]:
            fr = got.get(f)
            if fr is None:
                continue
            h, w = fr.shape[:2]
            half = CELL // 2
            cx, cy = int(b["x"]), int(b["y"])
            x0 = max(0, min(w - CELL, cx - half))
            y0 = max(0, min(h - CELL, cy - half))
            sub = fr[y0:y0 + CELL, x0:x0 + CELL].copy()
            if sub.shape[0] != CELL or sub.shape[1] != CELL:
                pad = np.full((CELL, CELL, 3), 18, np.uint8)
                pad[:sub.shape[0], :sub.shape[1]] = sub
                sub = pad
            cv2.rectangle(sub, (cx - x0 - b["w"] // 2 - 3, cy - y0 - b["h"] // 2 - 3),
                          (cx - x0 + b["w"] // 2 + 3, cy - y0 + b["h"] // 2 + 3),
                          (0, 230, 255), 1)
            lab = np.full((16, CELL, 3), 18, np.uint8)
            cv2.putText(lab, "f%d" % f, (3, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.36,
                        (60, 255, 255), 1)
            cells.append(np.vstack([lab, sub]))
        if not cells:
            continue
        while len(cells) < COLS:
            cells.append(np.full_like(cells[0], 18))
        body = np.hstack(cells)
        marg = np.full((body.shape[0], LM, 3), 18, np.uint8)
        cv2.putText(marg, "row %d" % ci, (6, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.52,
                    (255, 255, 255), 1)
        cv2.putText(marg, "%d frames" % len(c), (6, 48), cv2.FONT_HERSHEY_SIMPLEX, 0.36,
                    (170, 200, 255), 1)
        rows.append(np.hstack([marg, body]))
    if not rows:
        return
    wid = max(r.shape[1] for r in rows)
    rows = [np.hstack([r, np.full((r.shape[0], wid - r.shape[1], 3), 18, np.uint8)])
            if r.shape[1] < wid else r for r in rows]
    head = np.full((26, wid, 3), 18, np.uint8)
    cv2.putText(head, title, (6, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.46, (255, 255, 255), 1)
    cv2.imwrite(dst, np.vstack([head] + [np.vstack([r, np.full((6, wid, 3), 18, np.uint8)])
                                         for r in rows]))


def main(inp, outp, sheetdir=None):
    sheetdir = sheetdir or os.path.join(HERE, "work", "blobsheet")
    os.makedirs(sheetdir, exist_ok=True)
    ranges = json.load(open(inp))
    byvid = {}
    for r in ranges:
        byvid.setdefault(str(r["vid"]), []).append(r)

    out = []
    for vid, rs in sorted(byvid.items()):
        path = os.path.join(HERE, "videos", vid + ".mp4")
        if not os.path.exists(path):
            print("  no source for %s" % vid)
            continue
        for r in sorted(rs, key=lambda q: q["f0"]):
            lo, hi = int(r["f0"]), int(r["f1"])
            got, W, H = read(path, lo - 6, hi + 6, STEP)
            perframe, last = {}, None
            for f in sorted(got):
                roi = gsweep.roi(got[f]) or last
                if roi is None:
                    continue
                last = roi
                x0, y0, x1, y1 = roi
                dx, dy = int((x1 - x0) * PAD), int((y1 - y0) * PAD)
                x0, y0 = max(0, x0 - dx), max(0, y0 - dy)
                x1, y1 = min(W, x1 + dx), min(H, y1 + dy)
                g = cv2.cvtColor(got[f][y0:y1, x0:x1], cv2.COLOR_BGR2GRAY).astype(np.float32)
                if g.size:
                    perframe[f] = blobs(g, x0, y0)
            ch = [c for c in chains(perframe, STEP) if len(c) >= MINLEN]
            ch.sort(key=lambda c: -(len(c) * np.mean([b["contrast"] for _, b in c])))
            ch = ch[:CHAINS]
            key = "%s_r%s_%d" % (vid, r.get("rank", "x"), lo)
            sheet = os.path.join(sheetdir, key + ".png") if ch else None
            rows = [{"row": ci, "f0": c[0][0], "f1": c[-1][0], "n": len(c),
                     "contrast": round(float(np.mean([b["contrast"] for _, b in c])), 1),
                     "area": round(float(np.mean([b["area"] for _, b in c])), 1),
                     "keyframes": [{"f": f,
                                    "box": [int(b["x"] - b["w"] / 2 - BOXPAD),
                                            int(b["y"] - b["h"] / 2 - BOXPAD),
                                            int(b["x"] + b["w"] / 2 + BOXPAD),
                                            int(b["y"] + b["h"] / 2 + BOXPAD)]}
                                   for f, b in c]}
                    for ci, c in enumerate(ch)]
            if sheet:
                draw(got, ch, sheet,
                     "%s  rank %s  frames %d-%d" % (vid, r.get("rank"), lo, hi))
            out.append({"vid": vid, "rank": r.get("rank"), "key": key,
                        "range": [lo, hi], "sheet": sheet, "rows": rows})
            print("  %-22s f%-5d-%-5d %d chain(s)%s"
                  % (vid, lo, hi, len(ch), "" if ch else "   NO PERSISTENT BLOB"))
    json.dump(out, open(outp, "w"), indent=1)
    print("\n%d range(s), %d candidate chain(s); sheets in %s"
          % (len(out), sum(len(o["rows"]) for o in out), sheetdir))
    empty = [o for o in out if not o["rows"]]
    if empty:
        print("%d range(s) with no persistent blob at all:" % len(empty))
        for o in empty:
            print("   #%s %s f%d-%d" % (o["rank"], o["vid"], o["range"][0], o["range"][1]))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
