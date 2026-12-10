"""
kalo_fetch.py - parallel downloader for Kalodata-sourced TikTok videos.

Route: https://live.kalocdn.com/video/<id>.mp4  -- plain GET, no cookies / UA / Referer.
Verified 2026-12-10: ids from /product/detail/video/queryList serve 200 UNPRIMED.
Only a 403 means the object needs priming once from a logged-in browser via
GET /video/detail/getVideoUrl?videoId=<id>; those are listed in the manifest as needs_prime.

Stdlib only, so it runs under `python -I`. Idempotent: an existing non-trivial file is skipped.

  python -I kalo_fetch.py --meta <top1000.json> --outdir <dir> [--workers 24] [--limit N]
"""
import argparse, concurrent.futures as cf, csv, json, os, re, sys, threading, time
import urllib.request, urllib.error

CDN = "https://live.kalocdn.com/video/%s.mp4"
ID_RE = re.compile(r"^[0-9]{5,25}$")       # ids come off a web response; they build URLs and filenames
MIN_BYTES = 10240
CHUNK = 262144

_lock = threading.Lock()
_done = 0
_t0 = time.time()


def emit(logf, msg):
    line = "[%7.1fs] %s" % (time.time() - _t0, msg)
    with _lock:
        print(line, flush=True)
        logf.write(line + "\n")
        logf.flush()


def fetch_one(vid, dest, attempts=3):
    """Returns (status, bytes, http_code). status in ok|exists|gone|needs_prime|error."""
    if os.path.exists(dest) and os.path.getsize(dest) > MIN_BYTES:
        return "exists", os.path.getsize(dest), 200

    last = ""
    for a in range(attempts):
        tmp = dest + ".part"
        try:
            req = urllib.request.Request(CDN % vid, method="GET")
            with urllib.request.urlopen(req, timeout=120) as r:
                n = 0
                with open(tmp, "wb") as fh:
                    while True:
                        b = r.read(CHUNK)
                        if not b:
                            break
                        fh.write(b)
                        n += len(b)
            if n < MIN_BYTES:
                os.remove(tmp)
                return "error", n, 200
            os.replace(tmp, dest)
            return "ok", n, 200
        except urllib.error.HTTPError as e:
            try:
                os.remove(tmp)
            except OSError:
                pass
            if e.code == 403:
                return "needs_prime", 0, 403
            if e.code == 404:
                return "gone", 0, 404
            last = "http %s" % e.code
            if e.code in (429, 500, 502, 503, 504):
                time.sleep(2 ** a)
                continue
            return "error", 0, e.code
        except Exception as e:
            try:
                os.remove(tmp)
            except OSError:
                pass
            last = type(e).__name__ + ": " + str(e)[:120]
            time.sleep(1.5 * (a + 1))
    return "error:" + last, 0, 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--meta", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--workers", type=int, default=24)
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()

    rows = json.load(open(a.meta, encoding="utf-8"))
    rows = [r for r in rows if ID_RE.match(str(r.get("id", "")))]
    if a.limit:
        rows = rows[:a.limit]
    os.makedirs(a.outdir, exist_ok=True)
    logf = open(os.path.join(a.outdir, "_download.log"), "a", encoding="utf-8")
    emit(logf, "=== start: %d ids, %d workers -> %s ===" % (len(rows), a.workers, a.outdir))

    results = {}
    total = len(rows)

    def work(row):
        global _done
        vid = str(row["id"])
        st, n, code = fetch_one(vid, os.path.join(a.outdir, vid + ".mp4"))
        with _lock:
            _done += 1
            d = _done
        if d % 50 == 0 or not st.startswith(("ok", "exists")):
            emit(logf, "%d/%d %s %s %s" % (d, total, vid, st, ("%.1fMB" % (n / 1e6)) if n else ""))
        return vid, st, n

    with cf.ThreadPoolExecutor(max_workers=a.workers) as ex:
        for vid, st, n in ex.map(work, rows):
            results[vid] = (st, n)

    ok = sum(1 for s, _ in results.values() if s == "ok")
    ex_ = sum(1 for s, _ in results.values() if s == "exists")
    prime = [v for v, (s, _) in results.items() if s == "needs_prime"]
    gone = [v for v, (s, _) in results.items() if s == "gone"]
    bad = [v for v, (s, _) in results.items() if s.startswith("error")]
    byt = sum(n for _, n in results.values())

    out = []
    for r in rows:
        vid = str(r["id"])
        st, n = results.get(vid, ("missing", 0))
        d = dict(r)
        d["status"] = st
        d["file_bytes"] = n
        d["local_file"] = (vid + ".mp4") if st in ("ok", "exists") else ""
        out.append(d)
    json.dump(out, open(os.path.join(a.outdir, "_manifest.json"), "w", encoding="utf-8"), indent=1)
    cols = sorted({k for r in out for k in r})
    with open(os.path.join(a.outdir, "_manifest.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(out)
    json.dump({"needs_prime": prime, "gone": gone, "error": bad},
              open(os.path.join(a.outdir, "_retry.json"), "w", encoding="utf-8"), indent=1)

    emit(logf, "=== done: %d new, %d cached, %d needs_prime, %d gone, %d error, %.2f GB in %.1fs ==="
         % (ok, ex_, len(prime), len(gone), len(bad), byt / 1e9, time.time() - _t0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
