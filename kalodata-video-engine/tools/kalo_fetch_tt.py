"""
kalo_fetch_tt.py - pass 2: pull the videos Kalodata never archived, straight from TikTok.

Why this exists: /product/detail/video/queryList returns rows for ~9k videos, but
live.kalocdn.com only holds the ones Kalodata actually crawled (~29% of the top 1000,
and Kalodata's getVideoUrl answers "Not found video" for the rest, so priming is dead).
Those videos are still public on TikTok.

Route, per id:
  1. GET https://www.tiktok.com/@x/video/<id>   -- the handle is NOT checked, any placeholder
     resolves by id. Keep the cookies this sets.
  2. parse <script id="__UNIVERSAL_DATA_FOR_REHYDRATION__"> -> itemStruct.video.playAddr
  3. GET playAddr WITH THE SAME COOKIE JAR + Referer + Range. Without the jar it is a hard 403.

Each thread gets its own opener/jar. imagePost items are photo carousels with no video -
they are recorded as photo_post, not failures.

Stdlib only, runs under `python -I`.

  python -I kalo_fetch_tt.py --meta <retry_meta.json> --outdir <dir> [--workers 6] [--limit N]
"""
import argparse, concurrent.futures as cf, gzip, io, json, os, re, sys, threading, time, zlib
import http.cookiejar, urllib.request, urllib.error

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36")
BLOB = re.compile(r'<script id="__UNIVERSAL_DATA_FOR_REHYDRATION__"[^>]*>(.*?)</script>', re.S)
ID_RE = re.compile(r"^[0-9]{5,25}$")
MIN_BYTES = 10240

_lock = threading.Lock()
_done = 0
_blocked = 0
_t0 = time.time()
_tl = threading.local()


def emit(logf, msg):
    line = "[%7.1fs] %s" % (time.time() - _t0, msg)
    with _lock:
        print(line, flush=True)
        logf.write(line + "\n")
        logf.flush()


def opener():
    """One opener (and cookie jar) per thread: the media URL needs the page's cookies."""
    o = getattr(_tl, "o", None)
    if o is None:
        jar = http.cookiejar.CookieJar()
        o = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
        o.addheaders = []
        _tl.o = o
    return o


def get(url, headers, timeout=90):
    req = urllib.request.Request(url)
    for k, v in headers.items():
        req.add_header(k, v)
    r = opener().open(req, timeout=timeout)
    raw = r.read()
    enc = (r.headers.get("Content-Encoding") or "").lower()
    if enc == "gzip":
        raw = gzip.decompress(raw)
    elif enc == "deflate":
        raw = zlib.decompress(raw, -zlib.MAX_WBITS)
    return r.getcode(), raw


PAGE_H = {"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9",
          "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
          "Accept-Encoding": "gzip, deflate"}
MED_H = {"User-Agent": UA, "Referer": "https://www.tiktok.com/", "Accept": "*/*",
         "Range": "bytes=0-", "Accept-Language": "en-US,en;q=0.9"}


def one(vid, dest):
    """-> status in ok|exists|photo_post|unavailable|blocked|error:*"""
    if os.path.exists(dest) and os.path.getsize(dest) > MIN_BYTES:
        return "exists", os.path.getsize(dest)

    for attempt in range(3):
        try:
            code, raw = get("https://www.tiktok.com/@x/video/%s" % vid, PAGE_H)
            html = raw.decode("utf-8", "replace")
            m = BLOB.search(html)
            if not m:
                # no blob = challenge / throttle page, not a missing video
                time.sleep(4 * (attempt + 1))
                continue
            scope = json.loads(m.group(1)).get("__DEFAULT_SCOPE__", {})
            det = scope.get("webapp.video-detail", {})
            sc = det.get("statusCode")
            if sc not in (0, None):
                return "unavailable", 0           # 10204 deleted, 10216 private, etc.
            item = (det.get("itemInfo") or {}).get("itemStruct") or {}
            if item.get("imagePost"):
                return "photo_post", 0
            v = item.get("video") or {}
            src = v.get("playAddr") or v.get("downloadAddr")
            if not src:
                return "unavailable", 0

            mcode, media = get(src, MED_H, timeout=150)
            if mcode not in (200, 206) or len(media) < MIN_BYTES:
                time.sleep(2 * (attempt + 1))
                continue
            tmp = dest + ".part"
            with open(tmp, "wb") as fh:
                fh.write(media)
            os.replace(tmp, dest)
            return "ok", len(media)

        except urllib.error.HTTPError as e:
            if e.code in (403, 429, 503):
                time.sleep(5 * (attempt + 1))
                continue
            if e.code == 404:
                return "unavailable", 0
            time.sleep(2 * (attempt + 1))
        except Exception:
            time.sleep(2 * (attempt + 1))
    return "blocked", 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--meta", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--tag", default="tt")
    a = ap.parse_args()

    rows = [r for r in json.load(open(a.meta, encoding="utf-8")) if ID_RE.match(str(r.get("id", "")))]
    if a.limit:
        rows = rows[:a.limit]
    os.makedirs(a.outdir, exist_ok=True)
    logf = open(os.path.join(a.outdir, "_tiktok.log"), "a", encoding="utf-8")
    emit(logf, "=== pass2 start: %d ids, %d workers ===" % (len(rows), a.workers))

    total = len(rows)
    res = {}

    def work(row):
        global _done, _blocked
        vid = str(row["id"])
        st, n = one(vid, os.path.join(a.outdir, vid + ".mp4"))
        with _lock:
            _done += 1
            if st == "blocked":
                _blocked += 1
            d, b = _done, _blocked
        if d % 25 == 0:
            emit(logf, "%d/%d  blocked so far=%d" % (d, total, b))
        return vid, st, n

    with cf.ThreadPoolExecutor(max_workers=a.workers) as ex:
        for vid, st, n in ex.map(work, rows):
            res[vid] = (st, n)

    import collections
    tally = collections.Counter(s for s, _ in res.values())
    byt = sum(n for _, n in res.values())
    json.dump({k: [v for v, (s, _) in res.items() if s == k] for k in tally},
              open(os.path.join(a.outdir, "_pass2_%s.json" % a.tag), "w", encoding="utf-8"), indent=1)
    emit(logf, "=== pass2 done: %s | %.2f GB | %.1fs ===" % (dict(tally), byt / 1e9, time.time() - _t0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
