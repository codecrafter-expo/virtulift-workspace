"""Per-frame visual review sheets.

Crops a window around the badge's expected position for EVERY frame (using that
frame's detection, or the nearest one in time when the detector found nothing)
and tiles them, so a surviving badge shows up as a bright dot in the grid.
"""
import sys, os, json, subprocess
import numpy as np, cv2

SD = os.path.dirname(os.path.abspath(__file__))


def probe(p):
    s = json.loads(subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
         "stream=width,height", "-of", "json", p],
        capture_output=True, text=True).stdout)["streams"][0]
    return int(s["width"]), int(s["height"])


def main():
    name, src, tj, outpat = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
    CROP = int(sys.argv[5]) if len(sys.argv) > 5 else 170
    TILE = int(sys.argv[6]) if len(sys.argv) > 6 else 66
    COLS, ROWS = 20, 14
    shift = int(sys.argv[7]) if len(sys.argv) > 7 else 0      # source->render frame offset
    cut0 = int(sys.argv[8]) if len(sys.argv) > 8 else -1
    ndrop = int(sys.argv[9]) if len(sys.argv) > 9 else 0

    w, h = probe(src)
    raw = json.load(open(tj))
    det = {}
    for k, v in raw.items():
        lst = v if isinstance(v, list) else [v]
        det[int(k)] = (int(lst[0]["x"]), int(lst[0]["y"]))
    ks = sorted(det)

    def centre_for(sf):
        """Expected badge centre in SOURCE frame sf."""
        if sf in det:
            return det[sf]
        if not ks:
            return (w // 2, int(h * 0.47))
        import bisect
        j = bisect.bisect_left(ks, sf)
        cands = []
        if j < len(ks):
            cands.append(ks[j])
        if j > 0:
            cands.append(ks[j - 1])
        best = min(cands, key=lambda k: abs(k - sf))
        if abs(best - sf) <= 150:
            return det[best]
        return (w // 2, int(h * 0.47))

    p = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
        stdout=subprocess.PIPE, bufsize=w * h * 3 * 8)
    n = w * h * 3
    i = 0
    tiles = []
    sheets = 0
    per = COLS * ROWS

    def flush():
        nonlocal tiles, sheets
        if not tiles:
            return
        sh = np.zeros((ROWS * TILE, COLS * TILE, 3), np.uint8)
        for j, (fi, t) in enumerate(tiles):
            r, c = divmod(j, COLS)
            sh[r * TILE:(r + 1) * TILE, c * TILE:(c + 1) * TILE] = t
        cv2.imwrite(outpat % sheets, sh)
        print(f"  sheet {sheets}: frames {tiles[0][0]}-{tiles[-1][0]}")
        sheets += 1
        tiles = []

    while True:
        b = p.stdout.read(n)
        if len(b) < n:
            break
        f = np.frombuffer(b, np.uint8).reshape(h, w, 3)
        # i is the RENDER frame index; map back to the source index for the paint list
        sf = i + ndrop if (cut0 >= 0 and i >= cut0) else i
        cx, cy = centre_for(sf)
        half = CROP // 2
        y0, y1 = max(0, cy - half), min(h, cy + half)
        x0, x1 = max(0, cx - half), min(w, cx + half)
        c = f[y0:y1, x0:x1]
        if c.size == 0:
            c = np.zeros((CROP, CROP, 3), np.uint8)
        t = cv2.resize(c, (TILE, TILE), interpolation=cv2.INTER_AREA)
        if i % 10 == 0:
            cv2.putText(t, str(i), (1, 9), cv2.FONT_HERSHEY_SIMPLEX, 0.27, (0, 255, 0), 1)
        tiles.append((i, t))
        if len(tiles) == per:
            flush()
        i += 1
    p.stdout.close(); p.wait()
    flush()
    print(f"{name}: {i} frames reviewed across {sheets} sheets")


main()
