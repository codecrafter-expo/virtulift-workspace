"""
kalo_verify.py - ffprobe every downloaded file and build the final manifest.

A .mp4 can be audio-only, truncated, or an error page with a video extension; file size
alone never proves a decodable video stream. Anything without a real video stream is moved
to _rejects/ so downstream frame extraction cannot silently read zero frames.

  python -I kalo_verify.py --meta <metadata_top1000.json> --videos <dir> [--workers 10]
"""
import argparse, concurrent.futures as cf, csv, json, os, shutil, subprocess, sys

FF = ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
      "stream=codec_name,width,height,duration,nb_frames", "-of", "json"]


def probe(path):
    try:
        r = subprocess.run(FF + [path], capture_output=True, text=True, timeout=90)
        j = json.loads(r.stdout or "{}")
        st = (j.get("streams") or [None])[0]
        if not st:
            return None
        return {"codec": st.get("codec_name"),
                "w": st.get("width"), "h": st.get("height"),
                "dur": float(st.get("duration") or 0) or None}
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--meta", required=True)
    ap.add_argument("--videos", required=True)
    ap.add_argument("--workers", type=int, default=10)
    a = ap.parse_args()

    rows = json.load(open(a.meta, encoding="utf-8"))
    rej = os.path.join(a.videos, "_rejects")
    os.makedirs(rej, exist_ok=True)

    paths = {}
    for r in rows:
        vid = str(r["id"])
        p = os.path.join(a.videos, vid + ".mp4")
        if os.path.exists(p) and os.path.getsize(p) > 0:
            paths[vid] = p

    print("probing %d files with %d workers..." % (len(paths), a.workers), flush=True)
    info = {}
    with cf.ThreadPoolExecutor(max_workers=a.workers) as ex:
        futs = {ex.submit(probe, p): v for v, p in paths.items()}
        for i, f in enumerate(cf.as_completed(futs), 1):
            info[futs[f]] = f.result()
            if i % 150 == 0:
                print("  %d/%d" % (i, len(paths)), flush=True)

    out, good, bad = [], 0, 0
    secs = 0.0
    byts = 0
    for r in rows:
        vid = str(r["id"])
        d = dict(r)
        p = paths.get(vid)
        meta = info.get(vid)
        if p and meta:
            sz = os.path.getsize(p)
            d.update(have=True, file="videos/%s.mp4" % vid, bytes=sz,
                     codec=meta["codec"], width=meta["w"], height=meta["h"],
                     seconds=round(meta["dur"], 2) if meta["dur"] else None)
            good += 1
            byts += sz
            secs += meta["dur"] or 0
        else:
            if p:
                try:
                    shutil.move(p, os.path.join(rej, vid + ".mp4"))
                except OSError:
                    pass
            d.update(have=False, file="", bytes=0, codec="", width="", height="", seconds="")
            bad += 1
        out.append(d)

    base = os.path.dirname(a.videos.rstrip("/\\"))
    json.dump(out, open(os.path.join(base, "MANIFEST.json"), "w", encoding="utf-8"), indent=1)
    cols = ["rank", "id", "have", "file", "bytes", "codec", "width", "height", "seconds",
            "revenue", "sale", "views", "duration", "original_duration", "content_type",
            "ad", "ads", "ai_video", "create_time", "description"]
    cols = [c for c in cols if any(c in r for r in out)]
    with open(os.path.join(base, "MANIFEST.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(out)

    print("\n=== verified ===")
    print("playable video : %d" % good)
    print("missing/bad    : %d" % bad)
    print("total size     : %.2f GB" % (byts / 1e9))
    print("total runtime  : %.1f hours" % (secs / 3600))
    print("manifest       : %s" % os.path.join(base, "MANIFEST.csv"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
