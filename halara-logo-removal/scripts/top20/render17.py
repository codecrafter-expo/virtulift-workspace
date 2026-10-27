"""Render #17: blank the hang tag, paint the garment marks, drop the cut frames.

One decode and one encode, like render3.py, so the output stays a single
generation from the source. The tag repair and the garment paint are different
operations on purpose - a disc of inpainted fabric over the card would undo the
tag repair, and the card's colour-field rebuild would smear if applied to a logo
sitting on textured fabric.

Usage: render17.py SRC TAGBOXES.json PAINT.json PLAN.json OUT.mp4
"""
import os, sys, json, subprocess
import numpy as np, cv2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tagclean
import render3


def main():
    src, tj, pj, planj, outp = sys.argv[1:6]
    vid = os.path.splitext(os.path.basename(src))[0]
    w, h, fps_s, fps = render3.probe(src)
    tags = {int(k): v for k, v in json.load(open(tj)).items()}
    paint = {int(k): v for k, v in json.load(open(pj)).items()}
    plan = json.load(open(planj)).get(vid, {})
    cuts = [tuple(c) for c in plan.get("cuts", [])]
    rng = np.random.default_rng(4242)

    def dropped(i):
        return any(a <= i <= b for a, b in cuts)

    dec = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
        stdout=subprocess.PIPE, bufsize=w * h * 3 * 8)

    enc = ["ffmpeg", "-y", "-v", "error",
           "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "%dx%d" % (w, h), "-r", fps_s, "-i", "-",
           "-i", src]
    if cuts:
        parts, prev = [], 0.0
        for a, b in cuts:
            parts.append((prev, a / fps))
            prev = (b + 1) / fps
        parts.append((prev, None))
        fc, labels = [], []
        for i, (s, e) in enumerate(parts):
            rng_s = "atrim=%.5f" % s + (":%.5f" % e if e else "")
            fc.append("[1:a]%s,asetpts=PTS-STARTPTS[a%d]" % (rng_s, i))
            labels.append("[a%d]" % i)
        fc.append("".join(labels) + "concat=n=%d:v=0:a=1[aout]" % len(parts))
        enc += ["-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[aout]",
                "-c:a", "aac", "-b:a", "192k"]
    else:
        enc += ["-map", "0:v", "-map", "1:a", "-c:a", "copy"]
    enc += ["-c:v", "libx264", "-crf", "15", "-preset", "slow",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart", outp]
    proc = subprocess.Popen(enc, stdin=subprocess.PIPE)

    n = w * h * 3
    idx = kept = tagpx = spots = tagframes = 0
    while True:
        b = dec.stdout.read(n)
        if len(b) < n:
            break
        if dropped(idx):
            idx += 1
            continue
        f = np.frombuffer(b, np.uint8).reshape(h, w, 3).copy()
        t = tags.get(idx)
        if t:
            px = tagclean.clean(f, t["card"], t.get("text"), rng)
            tagpx += px
            if px:
                tagframes += 1
        for d in paint.get(idx, []):
            render3.paint_badge(f, int(d["x"]), int(d["y"]), render3.radius_of(d), rng)
            spots += 1
        proc.stdin.write(f.tobytes())
        idx += 1
        kept += 1
    dec.stdout.close(); dec.wait()
    proc.stdin.close(); proc.wait()
    print("%s: src=%d kept=%d dropped=%d tag_frames=%d tag_px=%d badge_spots=%d"
          % (vid, idx, kept, idx - kept, tagframes, tagpx, spots))


main()
