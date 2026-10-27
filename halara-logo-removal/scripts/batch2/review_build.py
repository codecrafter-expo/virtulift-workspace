"""Build a folder a person can actually review, from both finished review runs.

Two populations, and the difference between them matters more than anything else
here, so it is carried into the filenames and the index rather than explained
once at the top:

  batch2-garment   143 sightings that a second agent verified at full resolution
                   against the source video. Each has a box, and the boxes are
                   the part that measured badly - about half were off the mark -
                   so the box is DRAWN but the crop around it is deliberately
                   wide enough that a wrong box still shows the glyph.

  batch1-resweep   112 first-pass sightings on renders that have already been
                   delivered. Nothing has verified these yet. On a render that
                   was already de-branded, a small bright mark can also be the
                   repair itself, which is exactly the case a verifier is for.
                   They are included because they are about shipped work, and
                   labelled unverified everywhere they appear.

Every panel is INTER_NEAREST. Any smooth upscaler invents plausible structure,
and the question being asked of these images is whether a 20-pixel structure is
a printed glyph - precisely the thing a resampler would fabricate.

Usage: review_build.py OUTDIR
"""
import os, sys, json, re, collections
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gsweep, blobtrack

SESS = ("C:/Users/keita/.claude/projects/"
        "C--Users-keita-OneDrive-Desktop--claude-worktrees-remove-halara-videos-934527/"
        "741bef1c-4397-4618-8712-58664518e59a/subagents/workflows")
RUN_G = "wf_f6d35158-2ad"      # batch 2, garment band, verified
RUN_B = "wf_92d307a4-947"      # bands run; its garment:* chunks are batch 1
RENDERS = ("C:/Users/keita/OneDrive/Desktop/.claude/worktrees/"
           "remove-halara-videos-934527/halara-logo-removal/renders/top20")

ZOOM = 3                  # ROI magnification; a 20px glyph lands at 60px
CTX_H = 420               # height of the whole-frame context panel
JPEG = [int(cv2.IMWRITE_JPEG_QUALITY), 93]


def journal(run):
    p = os.path.join(SESS, run, "journal.jsonl")
    lab, out = {}, []
    for ln in open(p, encoding="utf-8"):
        try:
            d = json.loads(ln)
        except Exception:
            continue
        if d.get("type") == "started":
            lab[d["agentId"]] = d.get("label", "")
        elif d.get("type") == "result":
            out.append((lab.get(d["agentId"], ""), d.get("result")))
    return out


def batch2_items():
    """Confirmed garment sightings: the look agent's words, the verifier's box."""
    rows = journal(RUN_G)
    # the look results hold what/where/confidence; verify holds real/frames/box.
    # They are joined on (rank, frame_lo), which is what the verify label carries.
    said = {}
    for l, r in rows:
        if not l.startswith("look:") or not isinstance(r, dict):
            continue
        rank = int(l.split(":")[1].split("p")[0].lstrip("#"))
        for s in (r.get("sightings") or []):
            said[(rank, s.get("frame_lo"))] = s
    batch = json.load(open(os.path.join(HERE, "batch2.json"), encoding="utf-8"))
    r2v = {m["rank"]: str(m["vid"]) for m in batch}
    items = []
    for l, r in rows:
        if not l.startswith("verify:") or not isinstance(r, dict) or not r.get("real"):
            continue
        rank = int(l.split("#")[1].split("@")[0])
        lo = int(l.split("@")[1])
        s = said.get((rank, lo), {})
        fr = r.get("frames") or [lo, lo]
        box = r.get("box")
        vid = r2v.get(rank)
        if not vid:
            continue
        items.append({
            "rank": rank, "vid": vid, "status": "confirmed",
            "path": os.path.join(HERE, "videos", vid + ".mp4"),
            "frame": int(fr[0]), "f0": int(fr[0]), "f1": int(fr[-1]),
            "box": [int(v) for v in box] if box and len(box) == 4 else None,
            "conf": s.get("confidence", ""), "what": s.get("what", ""),
            "where": s.get("where", ""), "reason": r.get("reason", ""),
        })
    return items


def batch1_verdicts():
    """Verify verdicts for the delivered renders, where they exist yet.

    The verify stage runs well behind the look stage - the scheduler drains
    every look agent before the first verifier - so at any moment some of these
    sightings are judged and most are not. Three states, kept apart, because
    collapsing "rejected" into "not yet looked at" would hide the good news and
    collapsing "not yet" into "confirmed" would manufacture bad news.
    """
    out = {}
    for l, r in journal(RUN_B):
        if not l.startswith("verify:garment#") or not isinstance(r, dict):
            continue
        rank = int(l.split("#")[1].split("@")[0])
        lo = int(l.split("@")[1])
        out[(rank, lo)] = r
    return out


def batch1_items():
    """Sightings on the delivered renders, carrying a verdict where one exists."""
    verd = batch1_verdicts()
    ren = {}
    for f in sorted(os.listdir(RENDERS)):
        m = re.match(r"(\d+)_(\d+)_clean\.mp4$", f)
        if m:
            ren[int(m.group(1))] = (m.group(2), os.path.join(RENDERS, f))
    items = []
    for l, r in journal(RUN_B):
        if not l.startswith("garment:") or not isinstance(r, dict):
            continue
        rank = int(l.split(":")[1].split("p")[0].lstrip("#"))
        if rank not in ren:
            continue
        vid, path = ren[rank]
        for s in (r.get("sightings") or []):
            lo = s.get("frame_lo")
            if lo is None:
                continue
            v = verd.get((rank, int(lo)))
            if v is None:
                status, box, frame, reason = "UNVERIFIED", None, int(lo), ""
            elif v.get("real"):
                fr = v.get("frames") or [lo, lo]
                b = v.get("box")
                status = "SHIPPED"          # confirmed on a render already delivered
                box = [int(x) for x in b] if b and len(b) == 4 else None
                frame = int(fr[0])
                reason = v.get("reason", "")
            else:
                status, box, frame = "rejected", None, int(lo)
                reason = v.get("reason", "")
            items.append({
                "rank": rank, "vid": vid, "status": status,
                "path": path, "frame": frame,
                "f0": int(lo), "f1": int(s.get("frame_hi") or lo),
                "box": box, "conf": s.get("confidence", ""),
                "what": s.get("what", ""), "where": s.get("where", ""),
                "reason": reason,
            })
    return items


def grab(path, want):
    """Every wanted frame of one video in one decode pass.

    blobtrack.read decodes from frame 0 each call, so asking it for one frame at
    a time cost a full pass per sighting - rank 1 alone wanted frame 3000 nine
    times over. Selecting the frames explicitly turns 255 passes into 64. The
    terms are chunked because the ffmpeg expression parser gives up at about a
    hundred of them.
    """
    import subprocess
    want = sorted(set(int(f) for f in want))
    got = {}
    for i in range(0, len(want), 20):
        grp = want[i:i + 20]
        sel = "+".join("eq(n\\,%d)" % f for f in grp)
        p = subprocess.Popen(
            ["ffmpeg", "-v", "error", "-i", path, "-vf", "select='%s'" % sel,
             "-vsync", "0", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        raw = p.communicate()[0]
        W, H = probe(path)
        n = W * H * 3
        for j, f in enumerate(grp):
            if (j + 1) * n <= len(raw):
                got[f] = np.frombuffer(raw[j * n:(j + 1) * n], np.uint8).reshape(H, W, 3)
    return got


_dims = {}


def probe(path):
    if path in _dims:
        return _dims[path]
    import subprocess
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                        "-show_entries", "stream=width,height", "-of", "csv=p=0:s=x",
                        path], capture_output=True, text=True).stdout.strip()
    w, h = o.split("x")[:2]
    _dims[path] = (int(w), int(h))
    return _dims[path]


def panel(fr, box):
    """Whole frame with the garment region marked, beside that region at 3x."""
    if fr is None:
        return None
    r = gsweep.roi(fr)
    if r is None:
        # No pose on this frame. Fall back to the claimed box's neighbourhood,
        # or the middle of the frame - a panel with the mark off-screen is worse
        # than a panel the reviewer can see is a fallback.
        if box:
            side = max(box[2] - box[0], box[3] - box[1], 40) * 5
            cx, cy = (box[0] + box[2]) // 2, (box[1] + box[3]) // 2
            r = (max(0, cx - side // 2), max(0, cy - side // 2),
                 min(fr.shape[1], cx + side // 2), min(fr.shape[0], cy + side // 2))
        else:
            h2, w2 = fr.shape[:2]
            r = (w2 // 4, h2 // 4, w2 * 3 // 4, h2 * 3 // 4)
    x0, y0, x1, y1 = [int(v) for v in r]
    ctx = fr.copy()
    cv2.rectangle(ctx, (x0, y0), (x1, y1), (0, 230, 255), 2)
    if box:
        cv2.rectangle(ctx, (box[0], box[1]), (box[2], box[3]), (80, 80, 255), 2)
    k = CTX_H / float(ctx.shape[0])
    ctx = cv2.resize(ctx, (max(1, int(ctx.shape[1] * k)), CTX_H),
                     interpolation=cv2.INTER_AREA)

    sub = fr[y0:y1, x0:x1]
    if sub.size == 0:
        return None
    big = cv2.resize(sub, (sub.shape[1] * ZOOM, sub.shape[0] * ZOOM),
                     interpolation=cv2.INTER_NEAREST)
    if box:
        # the claimed box, in the magnified region's own coordinates
        bx = [(box[0] - x0) * ZOOM, (box[1] - y0) * ZOOM,
              (box[2] - x0) * ZOOM, (box[3] - y0) * ZOOM]
        cv2.rectangle(big, (bx[0], bx[1]), (bx[2], bx[3]), (80, 80, 255), 2)
    h = max(ctx.shape[0], big.shape[0])
    out = np.full((h, ctx.shape[1] + 10 + big.shape[1], 3), 16, np.uint8)
    out[:ctx.shape[0], :ctx.shape[1]] = ctx
    out[:big.shape[0], ctx.shape[1] + 10:] = big
    return out


def caption(img, lines):
    bar = np.full((20 * len(lines) + 8, img.shape[1], 3), 16, np.uint8)
    for i, t in enumerate(lines):
        col = (90, 255, 255) if i == 0 else (205, 205, 205)
        cv2.putText(bar, t[:int(img.shape[1] / 7.4)], (6, 18 + 20 * i),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.44, col, 1)
    return np.vstack([bar, img])


def build(items, outdir, tag):
    os.makedirs(outdir, exist_ok=True)
    made, failed = [], []
    byrank = collections.defaultdict(list)
    for it in items:
        byrank[it["rank"]].append(it)
    for rank in sorted(byrank):
        grp = sorted(byrank[rank], key=lambda q: q["frame"])
        try:
            frames = grab(grp[0]["path"], [g["frame"] for g in grp])
        except Exception as e:
            for it in grp:
                failed.append((it, "decode: " + str(e)[:60]))
            continue
        for n, it in enumerate(grp):
            # the ordinal is not decoration: two chunks can report the same
            # appearance and land on the same rank and frame, and without it the
            # second silently overwrote the first - 20 rows of the index then
            # pointed at a caption belonging to a different row.
            name = "rank%02d_f%05d_%02d_%s.jpg" % (rank, it["frame"], n,
                                                   it["status"].lower())
            dst = os.path.join(outdir, name)
            try:
                img = panel(frames.get(it["frame"]), it["box"])
            except Exception as e:
                failed.append((it, str(e)[:80])); continue
            if img is None:
                failed.append((it, "frame not decoded")); continue
            bs = ("box %dx%d" % (it["box"][2] - it["box"][0], it["box"][3] - it["box"][1])
                  if it["box"] else "no box reported")
            img = caption(img, [
                "#%d  %s  frame %d  (reported f%d-%d)"
                % (rank, it["vid"], it["frame"], it["f0"], it["f1"]),
                "%s   reviewer: %s   %s" % (it["status"], it["conf"] or "-", bs),
                "where: " + (it["where"] or "-"),
            ])
            cv2.imwrite(dst, img, JPEG)
            it["img"] = name
            made.append(it)
    print("%s: %d image(s) written, %d failed" % (tag, len(made), len(failed)))
    for it, why in failed[:10]:
        print("   FAILED #%d f%d: %s" % (it["rank"], it["frame"], why))
    return made, failed


if __name__ == "__main__":
    out = sys.argv[1]
    b2 = batch2_items()
    b1 = batch1_items()
    print("harvested: batch2 confirmed %d, batch1 first-pass %d" % (len(b2), len(b1)))
    m2, f2 = build(b2, os.path.join(out, "batch2-garment"), "batch2-garment")
    m1, f1 = build(b1, os.path.join(out, "batch1-resweep"), "batch1-resweep")
    json.dump({"batch2": m2, "batch1": m1,
               "failed2": [[i["rank"], i["frame"], w] for i, w in f2],
               "failed1": [[i["rank"], i["frame"], w] for i, w in f1]},
              open(os.path.join(out, "_items.json"), "w"), indent=1)
    print("wrote", os.path.join(out, "_items.json"))
