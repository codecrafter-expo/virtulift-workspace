"""Download TikTok videos from signed embed URLs captured in the browser.

The embed page is client-rendered, so the URL has to come from a real browser;
these are signed and expire within the hour. Take the LAST src on the page: the
first <video> element is sometimes left over from the previously loaded embed,
and downloading that silently fetches the wrong video under the right filename.
Verify every file has a video stream and the expected duration before keeping it.
"""
import json, os, subprocess, sys
import requests

HERE = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(HERE, "videos")
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/131.0 Safari/537.36",
     "Referer": "https://www.tiktok.com/", "Accept": "*/*", "Range": "bytes=0-"}

jobs = json.load(open(sys.argv[1], encoding="utf-8"))
want = {str(r["vid"]): r for r in json.load(open(os.path.join(HERE, "batch2.json"),
                                                encoding="utf-8"))}
ok = bad = 0
for j in jobs:
    vid = str(j["id"])
    srcs = j.get("src") or []
    if not srcs:
        print("  NO SRC  %s" % vid); bad += 1; continue
    url = srcs[-1]
    dst = os.path.join(DEST, vid + ".mp4")
    try:
        r = requests.get(url, headers=H, stream=True, timeout=180)
        if r.status_code not in (200, 206):
            print("  HTTP %s  %s" % (r.status_code, vid)); bad += 1; continue
        n = 0
        with open(dst, "wb") as f:
            for ch in r.iter_content(1 << 20):
                if ch:
                    f.write(ch); n += len(ch)
        p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=codec_type,width,height,nb_frames",
            "-of", "csv=p=0", dst], capture_output=True, text=True)
        d = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
            "format=duration", "-of", "csv=p=0", dst], capture_output=True, text=True)
        dur = float(d.stdout.strip() or 0)
        exp = float(want.get(vid, {}).get("dur") or 0)
        okdur = exp == 0 or abs(dur - exp) < 2.0
        if "video" in p.stdout and okdur:
            print("  ok    #%-3s %s %6.1f MB  %s  dur %.1fs (expected %.1fs)"
                  % (want.get(vid, {}).get("rank", "?"), vid, n / 1048576,
                     p.stdout.strip(), dur, exp))
            ok += 1
        else:
            print("  WRONG #%-3s %s dur %.1fs vs expected %.1fs - discarding"
                  % (want.get(vid, {}).get("rank", "?"), vid, dur, exp))
            os.remove(dst); bad += 1
    except Exception as e:
        print("  ERR   %s %s" % (vid, str(e)[:70])); bad += 1
print("ok=%d bad=%d" % (ok, bad))
