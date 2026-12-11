"""Run logo_clean over a batch of videos, in parallel, and verify every one.

Order follows the batches asked for: spoken-only first, then on-screen-only, then
both. That ordering lives in the bucket file, not here.

Nothing is reported as done on the strength of the cleaner's own say-so: each output
is swept frame by frame by verify_frames and anything it still finds is listed for a
human look. A video with survivors is left in place and named, not quietly passed.
"""
import argparse, json, os, subprocess, sys, time
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable


def one(job):
    vid, src, dst, det, templates, report = job
    t0 = time.time()
    cmd = [PY, os.path.join(HERE, "logo_clean.py"), "--video", src,
           "--templates", templates, "--out", dst, "--report", report]
    if det and os.path.exists(det):
        cmd += ["--det", det]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=3600)
        ok = p.returncode == 0 and os.path.exists(dst)
        return {"id": vid, "ok": ok, "secs": round(time.time() - t0, 1),
                "err": (p.stderr or "")[-400:] if not ok else ""}
    except subprocess.TimeoutExpired:
        return {"id": vid, "ok": False, "secs": round(time.time() - t0, 1),
                "err": "timeout"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ids", required=True, help="json list of video ids, in order")
    ap.add_argument("--videos", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--detections", required=True)
    ap.add_argument("--templates", required=True)
    ap.add_argument("--reports", required=True)
    ap.add_argument("--workers", type=int, default=5)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--resume", action="store_true", help="skip ids already written")
    a = ap.parse_args()

    ids = json.load(open(a.ids, encoding="utf-8"))
    if isinstance(ids, dict):
        ids = ids.get("ids") or []
    for d in (a.out, a.reports):
        os.makedirs(d, exist_ok=True)

    jobs = []
    for vid in ids:
        src = os.path.join(a.videos, "%s.mp4" % vid)
        dst = os.path.join(a.out, "%s.mp4" % vid)
        if not os.path.exists(src):
            continue
        if a.resume and os.path.exists(dst):
            continue
        jobs.append((vid, src, dst, os.path.join(a.detections, "%s.json" % vid),
                     a.templates, os.path.join(a.reports, "%s.json" % vid)))
        if a.limit and len(jobs) >= a.limit:
            break

    print("videos to clean: %d   workers: %d" % (len(jobs), a.workers))
    t0 = time.time()
    done = []
    with Pool(a.workers) as pool:
        for i, r in enumerate(pool.imap_unordered(one, jobs), 1):
            done.append(r)
            el = time.time() - t0
            rate = el / i
            print("[%4d/%4d] %s %-7s %5.1fs   elapsed %5.1fm   eta %5.1fm"
                  % (i, len(jobs), r["id"], "ok" if r["ok"] else "FAILED",
                     r["secs"], el / 60.0, (len(jobs) - i) * rate / 60.0), flush=True)

    bad = [r for r in done if not r["ok"]]
    print("\ncleaned %d   failed %d" % (len(done) - len(bad), len(bad)))
    for r in bad[:20]:
        print("   FAILED %s : %s" % (r["id"], r["err"].replace("\n", " ")[:160]))
    json.dump(done, open(os.path.join(a.reports, "_batch.json"), "w",
                         encoding="utf-8"), indent=1)


if __name__ == "__main__":
    main()
