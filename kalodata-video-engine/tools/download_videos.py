"""
download_videos.py - mass-download Kalodata-sourced TikTok videos.

Primary route : https://live.kalocdn.com/video/<id>.mp4  (plain GET, no cookies/UA/Referer).
                Requires the id to have been "primed" once from the logged-in browser via
                GET /video/detail/getVideoUrl?videoId=<id>.  Un-primed ids 403.
                Objects expire on a ~30-day rule; a later 403 means re-prime, not gone.
Fallback route: parse __UNIVERSAL_DATA_FOR_REHYDRATION__ out of the TikTok video page and
                read itemStruct.video.playAddr.  (yt-dlp is broken for TikTok as of 2026-09.)

Every file is ffprobe-verified to contain a real video stream: a .mp4 can be audio-only,
which silently breaks frame extraction downstream.  Those are quarantined in audio_only/.

Idempotent: skips anything already downloaded and verified.

  python tools/download_videos.py --shortlist data/shortlist.json --limit 250
"""
import argparse, csv, json, os, random, re, subprocess, sys, time
import requests

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36")
BLOB_RE = re.compile(r'<script id="__UNIVERSAL_DATA_FOR_REHYDRATION__"[^>]*>(.*?)</script>', re.S)


def log(f, msg):
    line = "[%s] %s" % (time.strftime('%H:%M:%S'), msg)
    print(line, flush=True)
    f.write(line + "\n"); f.flush()


def has_video_stream(path):
    """A file named .mp4 can contain only an audio track. ffprobe is the only honest check."""
    try:
        r = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v:0",
             "-show_entries", "stream=codec_type", "-of", "csv=p=0", path],
            capture_output=True, text=True, timeout=60)
        return "video" in (r.stdout or "")
    except Exception:
        return False


def from_kalocdn(vid, dest):
    url = "https://live.kalocdn.com/video/%s.mp4" % vid
    r = requests.get(url, stream=True, timeout=120)
    if r.status_code != 200:
        raise RuntimeError("kalocdn http %s" % r.status_code)
    return _stream(r, dest)


def from_tiktok(session, handle, vid, dest):
    if not handle:
        raise RuntimeError("no creator handle")
    page = session.get("https://www.tiktok.com/@%s/video/%s" % (handle, vid), timeout=45)
    m = BLOB_RE.search(page.text)
    if not m:
        raise RuntimeError("no rehydration blob (http %s)" % page.status_code)
    scope = json.loads(m.group(1)).get("__DEFAULT_SCOPE__", {})
    detail = scope.get("webapp.video-detail", {})
    if detail.get("statusCode"):
        raise RuntimeError("tiktok statusCode=%s" % detail.get("statusCode"))
    item = (detail.get("itemInfo") or {}).get("itemStruct")
    if not item:
        raise RuntimeError("no itemStruct (removed/private/geo-blocked?)")
    src = (item.get("video") or {}).get("playAddr") or (item.get("video") or {}).get("downloadAddr")
    if not src:
        raise RuntimeError("no playAddr")
    r = session.get(src, headers={"User-Agent": UA, "Referer": "https://www.tiktok.com/",
                                 "Accept": "*/*", "Range": "bytes=0-"}, stream=True, timeout=120)
    if r.status_code not in (200, 206):
        raise RuntimeError("media http %s" % r.status_code)
    return _stream(r, dest)


def _stream(r, dest):
    tmp = dest + ".part"
    n = 0
    with open(tmp, "wb") as fh:
        for chunk in r.iter_content(65536):
            fh.write(chunk); n += len(chunk)
    if n < 10240:
        os.remove(tmp); raise RuntimeError("suspiciously small (%d bytes)" % n)
    os.replace(tmp, dest)
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shortlist", default=os.path.join(HERE, "data", "shortlist.json"))
    ap.add_argument("--outdir", default=os.path.join(HERE, "videos"))
    ap.add_argument("--limit", type=int, default=250)
    a = ap.parse_args()

    rows = json.load(open(a.shortlist, encoding="utf-8"))[:a.limit]
    os.makedirs(a.outdir, exist_ok=True)
    quarantine = os.path.join(HERE, "audio_only"); os.makedirs(quarantine, exist_ok=True)
    logf = open(os.path.join(HERE, "data", "download.log"), "a", encoding="utf-8")
    log(logf, "=== run start: %d rows ===" % len(rows))

    session = requests.Session()
    session.headers.update({"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9"})
    try:
        session.get("https://www.tiktok.com/", timeout=30)
    except requests.RequestException:
        pass

    out, ok, skip, fail = [], 0, 0, 0
    for i, row in enumerate(rows, 1):
        vid = str(row["video_id"])
        dest = os.path.join(a.outdir, "%s.mp4" % vid)
        rank = row.get("rank", i)

        if os.path.exists(dest) and os.path.getsize(dest) > 10240 and has_video_stream(dest):
            row.update(file_bytes=os.path.getsize(dest), status="already",
                       local_file="videos/%s.mp4" % vid, route="cache")
            out.append(row); skip += 1
            log(logf, "[%d/%d] #%s %s already" % (i, len(rows), rank, vid))
            continue

        size, status, route = 0, None, None
        for name, fn in (("kalocdn", lambda: from_kalocdn(vid, dest)),
                         ("tiktok", lambda: from_tiktok(session, row.get("creator_handle"), vid, dest))):
            try:
                size = fn(); route = name; status = "ok"; break
            except Exception as e:
                status = "error: %s" % e

        if status == "ok" and not has_video_stream(dest):
            os.replace(dest, os.path.join(quarantine, "%s.mp4" % vid))
            size, status = 0, "audio_only"

        row.update(file_bytes=size, status=status, route=route or "",
                   local_file=("videos/%s.mp4" % vid) if status == "ok" else "")
        out.append(row)
        if status == "ok":
            ok += 1; log(logf, "[%d/%d] #%s %s @%s OK via %s (%.1f MB)"
                         % (i, len(rows), rank, vid, row.get("creator_handle"), route, size / 1e6))
        else:
            fail += 1; log(logf, "[%d/%d] #%s %s FAILED: %s" % (i, len(rows), rank, vid, status))
        time.sleep(random.uniform(0.5, 1.2))

    cols = sorted({k for r in out for k in r})
    with open(os.path.join(HERE, "data", "videos.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); w.writerows(out)
    json.dump(out, open(os.path.join(HERE, "data", "videos.json"), "w", encoding="utf-8"), indent=1)
    log(logf, "=== done: %d ok, %d cached, %d failed ===" % (ok, skip, fail))
    return 0


if __name__ == "__main__":
    sys.exit(main())
