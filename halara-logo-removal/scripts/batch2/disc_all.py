"""Run the shape-only disc detector over every delivered render.

#17 carried a third population of marks - a plain white disc badge - that the
glyph-template detector never reported at any threshold. That detector drove all
twenty videos, and the residual scan that passed them used it too, so the clean
verdict on the other nineteen rests on a detector now known to be blind to this
mark. Re-check them with the one that can see it.
"""
import os, sys, json, time
import multiprocessing as mp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import disc

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    out_dir = sys.argv[1]
    dst_dir = os.path.join(HERE, "work", "discs")
    os.makedirs(dst_dir, exist_ok=True)
    for f in sorted(x for x in os.listdir(out_dir) if x.endswith("_clean.mp4")):
        vid = f.split("_")[1]
        dst = os.path.join(dst_dir, vid + ".json")
        if os.path.exists(dst):
            continue
        p = os.path.join(out_dir, f)
        t0 = time.time()
        w, h, n = disc.probe(p)
        jobs = 8
        step = (n + jobs - 1) // jobs
        with mp.Pool(jobs) as pool:
            parts = pool.map(disc.worker,
                             [(p, k, min(n, k + step)) for k in range(0, n, step)])
        d = {}
        for q in parts:
            d.update(q)
        json.dump({"frames": n, "det": d}, open(dst, "w"))
        print("%s frames=%d disc_frames=%d spots=%d (%.0fs)"
              % (f, n, len(d), sum(len(v) for v in d.values()), time.time() - t0),
              flush=True)
    print("done")


if __name__ == "__main__":
    mp.freeze_support()
    main()
