"""Scan every DELIVERED render for a surviving brand mark.

The roundel detector that drove the first pass returned its single best match
per frame. On #17 that hid a second logo on the other leg in 215 frames, and
nothing in its output said so - "427 detections in 427 frames" reads as
complete. The same detector drove the other nineteen, so every delivered file
is re-checked here with a detector that enumerates rather than ranks.
"""
import os, sys, json, time
import multiprocessing as mp

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mark2

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    out_dir = sys.argv[1]
    thr = float(sys.argv[2]) if len(sys.argv) > 2 else 0.45
    rdir = os.path.join(HERE, "work", "rmarks")
    os.makedirs(rdir, exist_ok=True)
    for f in sorted(x for x in os.listdir(out_dir) if x.endswith("_clean.mp4")):
        p = os.path.join(out_dir, f)
        vid = f.split("_")[1]
        dst = os.path.join(rdir, vid + ".json")
        if os.path.exists(dst):
            print(f"{f}  already scanned", flush=True)
            continue
        t0 = time.time()
        w, h, n = mark2.probe(p)
        jobs = 8
        step = (n + jobs - 1) // jobs
        with mp.Pool(jobs) as pool:
            parts = pool.map(mark2.worker,
                             [(p, k, min(n, k + step), thr) for k in range(0, n, step)])
        d = {}
        for q in parts:
            d.update(q)
        per = [len(v) for v in d.values()]
        json.dump({"frames": n, "det": d}, open(dst, "w"))
        print(f"{f}  frames={n} hit_frames={len(d)} spots={sum(per)} ({time.time()-t0:.0f}s)",
              flush=True)
    print("\ndone")


if __name__ == "__main__":
    mp.freeze_support()
    main()
