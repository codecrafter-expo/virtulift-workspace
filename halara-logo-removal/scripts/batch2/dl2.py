"""Download a batch of Kalodata videos and ffprobe-verify each one.

A 200 response is not proof of a video: the CDN will hand back an HTML error
page with a 200 and the file lands looking plausible. Check for a real video
stream before counting it, and delete what fails so a re-run retries it.
"""
import json, os, subprocess, sys, time
import requests

HERE = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(HERE, "videos")
os.makedirs(DEST, exist_ok=True)
rows = json.load(open(sys.argv[1], encoding="utf-8"))


def probe(p):
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=codec_type,width,height,nb_frames",
            "-of", "csv=p=0", p], capture_output=True, text=True, timeout=60)
        return "video" in (r.stdout or ""), (r.stdout or "").strip()
    except Exception as e:
        return False, str(e)[:60]


ok = fail = skip = 0
failed = []
for r in rows:
    vid = str(r["vid"])
    dst = os.path.join(DEST, vid + ".mp4")
    if os.path.exists(dst) and probe(dst)[0]:
        skip += 1
        continue
    url = "https://live.kalocdn.com/video/%s.mp4" % vid
    try:
        resp = requests.get(url, stream=True, timeout=180)
        if resp.status_code != 200:
            print("  FAIL  #%-3s %s http %s" % (r["rank"], vid, resp.status_code), flush=True)
            failed.append(r); fail += 1; continue
        n = 0
        with open(dst, "wb") as f:
            for ch in resp.iter_content(1 << 20):
                if ch:
                    f.write(ch); n += len(ch)
        good, info = probe(dst)
        if good:
            print("  ok    #%-3s %s  %6.1f MB  %s" % (r["rank"], vid, n / 1048576, info), flush=True)
            ok += 1
        else:
            print("  BAD   #%-3s %s no video stream (%s)" % (r["rank"], vid, info), flush=True)
            os.remove(dst)
            failed.append(r); fail += 1
    except Exception as e:
        print("  ERR   #%-3s %s %s" % (r["rank"], vid, str(e)[:70]), flush=True)
        failed.append(r); fail += 1
    time.sleep(0.4)

print("\ndownloaded=%d skipped=%d failed=%d" % (ok, skip, fail))
if failed:
    json.dump(failed, open(os.path.join(HERE, "dl_failed.json"), "w"), indent=1)
    print("failed ranks:", [r["rank"] for r in failed])
