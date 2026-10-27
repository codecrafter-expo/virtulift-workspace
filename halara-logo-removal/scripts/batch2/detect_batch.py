"""Run all three mark detectors over a batch and link each into tracks.

Three, because each one is blind to what the others find — that is the whole
lesson of the first batch:

  mark2 @0.42  the glyph on dark fabric
  mark2 @0.36  the same glyph on mid-tone fabric, where contrast is lower
  disc         a pale compact disc on a darker surface, with NO opinion about
               what is printed inside it

The third exists because the brand's plain white disc badge does not score
against a glyph template and so was never emitted by the first two at any
threshold — in the first batch an entire population of marks was invisible, and
the residual scan that passed the renders used those same detectors.

Output is one track file per video per detector. Tracks, not spots: a video
yields hundreds of spots and a couple of dozen tracks, and a track is something
a person can rule in or out in one look.

Usage: detect_batch.py BATCH.json [jobs]
"""
import os, sys, json, time, subprocess
import multiprocessing as mp

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mark2, disc

HERE = os.path.dirname(os.path.abspath(__file__))
VID = os.path.join(HERE, "videos")
W = os.path.join(HERE, "work")
DET = os.path.join(W, "det_b2"); os.makedirs(DET, exist_ok=True)
TRK = os.path.join(W, "trk_b2"); os.makedirs(TRK, exist_ok=True)

PASSES = [
    ("g42", mark2, 0.42),
    ("g36", mark2, 0.36),
    ("disc", disc, None),
]


def run(mod, path, thr, jobs):
    w, h, n = mod.probe(path)
    step = (n + jobs - 1) // jobs
    chunks = [(path, k, min(n, k + step)) if thr is None
              else (path, k, min(n, k + step), thr) for k in range(0, n, step)]
    with mp.Pool(jobs) as pool:
        parts = pool.map(mod.worker, chunks)
    d = {}
    for p in parts:
        d.update(p)
    return d, n


def main():
    batch = json.load(open(sys.argv[1], encoding="utf-8"))
    jobs = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    for r in batch:
        vid = str(r["vid"])
        path = os.path.join(VID, vid + ".mp4")
        if not os.path.exists(path):
            continue
        for tag, mod, thr in PASSES:
            dst = os.path.join(DET, "%s_%s.json" % (vid, tag))
            if os.path.exists(dst):
                continue
            t0 = time.time()
            d, n = run(mod, path, thr, jobs)
            json.dump(d, open(dst, "w"))
            tfile = os.path.join(TRK, "%s_%s.json" % (vid, tag))
            subprocess.run([sys.executable, "-I", os.path.join(HERE, "link.py"),
                            dst, tfile, "34", "8"], capture_output=True)
            ntrk = len(json.load(open(tfile))) if os.path.exists(tfile) else 0
            print("  #%-3s %s %-4s frames=%d spots=%d tracks=%d (%.0fs)"
                  % (r["rank"], vid, tag, n, sum(len(v) for v in d.values()),
                     ntrk, time.time() - t0), flush=True)
    print("done")


if __name__ == "__main__":
    mp.freeze_support()
    main()
