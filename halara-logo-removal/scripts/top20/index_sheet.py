"""One row per delivered video: five frames across its length, with its rank,
id, running time and what was removed from it."""
import os, sys, json, subprocess
import numpy as np, cv2

OUT = sys.argv[1]
DST = sys.argv[2]
SKIP = set(sys.argv[3].split(",")) if len(sys.argv) > 3 and sys.argv[3] else set()

NOTE = {
    "7579050132944014605": "spoken cut 8.3s + packaging + garment badge",
    "7561198947209973022": "garment roundel painted (f0-22, f205-240)",
    "7572072268587715895": "garment badge painted",
    "7575311573435092255": "spoken cut - whole line",
    "7572614249713831199": "spoken cut",
    "7588232373490158879": "spoken cut",
    "7574625623411264798": "spoken cut x2 + waistband badge",
    "7550412285655764279": "spoken cut (two mentions, one window)",
    "7549302586478791966": "spoken cut + caption blur + thigh roundel",
    "7442724689773858078": "spoken cut x2 + garment badge",
    "7577221092314451231": "nothing to remove - music, no voiceover",
    "7663103314921327903": "caption fill + hang-tag lettering",
    "7571680182533229837": "nothing to remove",
    "7571281505339706654": "spoken cut + hip glyph painted",
    "7572726480719875341": "garment badge painted",
    "7601616411261275447": "spoken cut",
    "7602366880669617438": "IN PROGRESS",
    "7533800861458320695": "spoken cut x2 + sticker text",
    "7625049757303524622": "nothing to remove",
    "7573443558061919502": "waistband badge painted",
}

TW = 150
NF = 5
rows = []
for f in sorted(x for x in os.listdir(OUT) if x.endswith("_clean.mp4")):
    vid = f.split("_")[1]
    if vid in SKIP:
        continue
    rank = f.split("_")[0]
    p = os.path.join(OUT, f)
    s = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height,nb_frames", "-of", "json", p],
        capture_output=True, text=True).stdout)["streams"][0]
    w, h = int(s["width"]), int(s["height"])
    n = int(s.get("nb_frames") or 0)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries",
        "format=duration", "-of", "csv=p=0", p],
        capture_output=True, text=True).stdout.strip() or 0)
    want = sorted({int(n * (i + 0.5) / NF) for i in range(NF)})
    th = int(TW * h / w)
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-i", p, "-f", "rawvideo",
                           "-pix_fmt", "bgr24", "-"],
                          stdout=subprocess.PIPE, bufsize=w * h * 3 * 8)
    nb = w * h * 3
    i = 0
    tiles = []
    W = set(want)
    mx = max(want)
    while i <= mx:
        b = pr.stdout.read(nb)
        if len(b) < nb:
            break
        if i in W:
            fr = np.frombuffer(b, np.uint8).reshape(h, w, 3)
            tiles.append(cv2.resize(fr, (TW, th), interpolation=cv2.INTER_AREA))
        i += 1
    pr.stdout.close()
    pr.wait()
    while len(tiles) < NF:
        tiles.append(np.zeros((th, TW, 3), np.uint8))
    hdr = np.zeros((th, 290, 3), np.uint8)
    lines = ["#%s" % rank, vid, "%.1fs" % dur]
    note = NOTE.get(vid, "")
    while note:
        lines.append(note[:34])
        note = note[34:]
    for j, t in enumerate(lines):
        col = (0, 255, 255) if j < 3 else (170, 255, 170)
        cv2.putText(hdr, t, (8, 26 + j * 24), cv2.FONT_HERSHEY_SIMPLEX, 0.5, col, 1,
                    cv2.LINE_AA)
    rows.append(np.hstack([hdr] + tiles[:NF]))

Wm = max(r.shape[1] for r in rows)
rows = [np.pad(r, ((0, 0), (0, Wm - r.shape[1]), (0, 0))) for r in rows]
cv2.imwrite(DST, np.vstack(rows))
print("rows", len(rows), "->", DST)
