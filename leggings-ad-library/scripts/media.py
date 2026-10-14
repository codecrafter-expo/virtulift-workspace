"""Build deduped poster images + hover preview clips for the live-ad-data tab.

Posters: one per unique creative (Meta video_id, else ad id). Downloaded from the
Graph thumbnail_url at 576x1024 (signed URLs expire, so they are localised now),
then re-encoded to a small webp.
Previews: one per unique LOCAL source file (64 of them), 4s muted h264.
"""
import json, io, re, subprocess, sys, hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import requests

S = Path(__file__).parent
OUT = S / "media"
(OUT / "poster").mkdir(parents=True, exist_ok=True)
(OUT / "clip").mkdir(parents=True, exist_ok=True)

ROOT = Path(r"C:\Users\keita\OneDrive\Desktop\BrandSearch-pipeline")
env = {}
for line in (ROOT / ".env").read_text(encoding="utf-8-sig").splitlines():
    line = line.strip()
    if not line or line.startswith("#") or "=" not in line:
        continue
    k, v = line.split("=", 1)
    env[k.strip()] = v.strip().strip('"').strip("'")
TOKEN = env["META_ACCESS_TOKEN"]
VER = env.get("GRAPH_VERSION", "v21.0")
BASE = f"https://graph.facebook.com/{VER}"

rows = json.load(io.open(S / "live_rows.json", encoding="utf-8"))

FF = "ffmpeg"


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=300)


# ---------- 1. preview clips from unique local sources ----------
srcs = sorted({r["_src"] for r in rows if r["_src"]})
VIDEXT = {".mp4", ".mov", ".m4v", ".webm"}


def clip_key(path):
    return hashlib.md5(path.encode("utf-8")).hexdigest()[:12]


def make_clip(path):
    p = Path(path)
    key = clip_key(path)
    if p.suffix.lower() not in VIDEXT:
        return key, None
    dst = OUT / "clip" / f"{key}.mp4"
    if dst.exists() and dst.stat().st_size > 1000:
        return key, dst.name
    # 4s from 0.5s in, scaled to 300px wide, no audio, faststart
    r = run([FF, "-y", "-loglevel", "error", "-ss", "0.5", "-t", "4", "-i", str(p),
             "-vf", "scale=300:-2:flags=lanczos,fps=24", "-an",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "30",
             "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(dst)])
    if r.returncode != 0 or not dst.exists():
        print("  clip FAIL", p.name, r.stderr[:160], file=sys.stderr)
        return key, None
    return key, dst.name


print(f"clips: {len(srcs)} unique sources", file=sys.stderr)
clipmap = {}
with ThreadPoolExecutor(max_workers=6) as ex:
    for key, name in ex.map(make_clip, srcs):
        clipmap[key] = name
ok = sum(1 for v in clipmap.values() if v)
print(f"  made/have {ok} clips", file=sys.stderr)


# ---------- 2. posters ----------
# key: prefer local source (true aspect + quality), else meta creative
def poster_key(r):
    if r["_src"]:
        return "L" + clip_key(r["_src"])
    if r.get("video_id"):
        return "V" + str(r["video_id"])
    return "A" + str(r["id"])


def poster_from_local(path, dst):
    p = Path(path)
    if p.suffix.lower() in VIDEXT:
        r = run([FF, "-y", "-loglevel", "error", "-ss", "1", "-i", str(p), "-frames:v", "1",
                 "-vf", "scale=270:-2:flags=lanczos", "-c:v", "libwebp", "-quality", "72", str(dst)])
    else:
        r = run([FF, "-y", "-loglevel", "error", "-i", str(p),
                 "-vf", "scale=270:-2:flags=lanczos", "-c:v", "libwebp", "-quality", "72", str(dst)])
    return r.returncode == 0 and dst.exists()


sess = requests.Session()


def fetch_thumb_url(ad_id):
    try:
        r = sess.get(f"{BASE}/{ad_id}", params={
            "fields": "creative{thumbnail_url}", "thumbnail_width": 576,
            "thumbnail_height": 1024, "access_token": TOKEN}, timeout=90)
        if r.status_code != 200:
            return None
        return ((r.json().get("creative") or {}).get("thumbnail_url"))
    except Exception:
        return None


def make_poster(job):
    key, r = job
    dst = OUT / "poster" / f"{key}.webp"
    if dst.exists() and dst.stat().st_size > 400:
        return key, dst.name
    if r["_src"] and Path(r["_src"]).exists():
        if poster_from_local(r["_src"], dst):
            return key, dst.name
    url = fetch_thumb_url(r["id"]) or r.get("_thumb")
    if not url:
        return key, None
    try:
        g = sess.get(url, timeout=90)
        if g.status_code != 200 or len(g.content) < 400:
            return key, None
        tmp = OUT / "poster" / f"_{key}.jpg"
        tmp.write_bytes(g.content)
        rr = run([FF, "-y", "-loglevel", "error", "-i", str(tmp),
                  "-vf", "scale=270:-2:flags=lanczos", "-c:v", "libwebp", "-quality", "72", str(dst)])
        tmp.unlink(missing_ok=True)
        if rr.returncode == 0 and dst.exists():
            return key, dst.name
    except Exception as e:
        print("  poster err", r["id"], str(e)[:80], file=sys.stderr)
    return key, None


jobs = {}
for r in rows:
    jobs.setdefault(poster_key(r), r)
print(f"posters: {len(jobs)} unique creatives", file=sys.stderr)
postermap = {}
with ThreadPoolExecutor(max_workers=8) as ex:
    for i, (key, name) in enumerate(ex.map(make_poster, jobs.items()), 1):
        postermap[key] = name
        if i % 50 == 0:
            print(f"  {i}/{len(jobs)}", file=sys.stderr)
okp = sum(1 for v in postermap.values() if v)
print(f"  made/have {okp} posters", file=sys.stderr)

# ---------- 3. attach to rows ----------
for r in rows:
    pk = poster_key(r)
    r["poster"] = postermap.get(pk)
    r["clip"] = clipmap.get(clip_key(r["_src"])) if r["_src"] else None

json.dump(rows, io.open(S / "live_rows_media.json", "w", encoding="utf-8"))

def mb(p):
    return sum(f.stat().st_size for f in p.rglob("*") if f.is_file()) / 1e6

print(f"\nposters {okp}/{len(jobs)}  {mb(OUT/'poster'):.1f} MB")
print(f"clips   {ok}/{len(srcs)}  {mb(OUT/'clip'):.1f} MB")
print(f"rows with poster: {sum(1 for r in rows if r['poster'])}/{len(rows)}")
print(f"rows with clip:   {sum(1 for r in rows if r['clip'])}/{len(rows)}")
spend_clip = sum(r["spend"] for r in rows if r["clip"])
tot = sum(r["spend"] for r in rows)
print(f"spend covered by hover video: ${spend_clip:,.0f} ({100*spend_clip/tot:.0f}%)")
