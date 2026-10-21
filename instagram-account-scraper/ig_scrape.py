"""Scrape a whole public Instagram account: post list -> metadata -> video files.

Only the *listing* step needs a logged-in browser. Every anonymous listing
endpoint is dead from this machine (web_profile_info 429, graphql/query 401
require_login), so shortcodes are harvested once in the user's own Chrome by
harvest_reels.js and dropped here as shortcodes.json.

Everything after that is anonymous and local. `/p/<shortcode>/embed/captioned/`
serves the full post JSON -- but only to a request carrying a complete Chrome
header set. Miss the Accept / sec-fetch / sec-ch-ua headers and Instagram hands
back a ~589 KB JS login shell with HTTP 200, which is why every fetch here is
validated on content, not status code. The signed CDN URL the embed hands over
needs no cookies, so curl can pull the .mp4 directly -- but it expires in a few
hours, hence `download` re-extracts on a 403 instead of failing.

Idempotent throughout: existing raw HTML and verified .mp4 files are not
re-fetched unless --force is passed.

    python ig_scrape.py extract  --account thebranding.ai
    python ig_scrape.py download --account thebranding.ai --limit 100
    python ig_scrape.py probe    --account thebranding.ai
"""
import argparse
import html as htmllib
import json
import random
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36")
MIN_VIDEO_BYTES = 20000
EMBED_MARKER = "EmbeddedMediaImage"  # present only on a real embed render

# The header set that separates a real embed from the login shell.
BROWSER_HEADERS = [
    "-H", f"User-Agent: {UA}",
    "-H", ("Accept: text/html,application/xhtml+xml,application/xml;q=0.9,"
           "image/avif,image/webp,*/*;q=0.8"),
    "-H", "Accept-Language: en-US,en;q=0.9",
    "-H", ('sec-ch-ua: "Chromium";v="140", "Not=A?Brand";v="24", '
           '"Google Chrome";v="140"'),
    "-H", "sec-ch-ua-mobile: ?0",
    "-H", 'sec-ch-ua-platform: "Windows"',
    "-H", "Sec-Fetch-Dest: iframe",
    "-H", "Sec-Fetch-Mode: navigate",
    "-H", "Sec-Fetch-Site: cross-site",
    "-H", "Upgrade-Insecure-Requests: 1",
]
MEDIA_HEADERS = [
    "-H", f"User-Agent: {UA}",
    "-H", "Accept: */*",
    "-H", "Referer: https://www.instagram.com/",
]


def account_dir(account):
    # "thebranding.ai" -> "thebranding_ai". The repo .gitignore denies **/*.ai for
    # Illustrator files, and a handle ending in .ai makes the whole data directory
    # match it, so the dataset silently stops being tracked.
    return ROOT / "data" / account.replace(".", "_")


def curl(url, out_path, headers, timeout=120):
    """Fetch url to out_path. Returns (http_code, bytes)."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = (["curl", "-sS", "--compressed", "-L", "--max-time", str(timeout),
            "-o", str(out_path), "-w", "%{http_code} %{size_download}"]
           + headers + [url])
    res = subprocess.run(cmd, capture_output=True, text=True)
    parts = (res.stdout or "").strip().split()
    if len(parts) != 2:
        return 0, 0
    return int(parts[0]), int(parts[1])


def flatten(raw):
    """Undo Instagram's double JSON escaping so one regex pass can read it."""
    return (raw.replace("\\\\/", "/").replace("\\/", "/")
               .replace('\\\\"', '"').replace('\\"', '"'))


def _scalar(flat, key):
    m = re.search(r'"%s":\s*"([^"]*)"' % key, flat)
    if m:
        return htmllib.unescape(m.group(1))
    m = re.search(r'"%s":\s*(-?[\d.]+|true|false)' % key, flat)
    if not m:
        return None
    val = m.group(1)
    if val in ("true", "false"):
        return val == "true"
    return float(val) if "." in val else int(val)


def _count(flat, key):
    m = re.search(r'"%s":\s*\{\s*"count":\s*(\d+)' % key, flat)
    return int(m.group(1)) if m else None


def parse_embed(raw, shortcode):
    """Pull post fields out of an embed page. Missing keys come back None."""
    flat = flatten(raw)
    post = {"shortcode": shortcode, "url": f"https://www.instagram.com/p/{shortcode}/"}

    m = re.search(r'"video_url":"(https://[^"]+\.mp4[^"]*)"', flat)
    post["video_url"] = m.group(1) if m else None
    m = re.search(r'"display_url":"(https://[^"]+)"', flat)
    post["poster_url"] = m.group(1) if m else None

    post["is_video"] = _scalar(flat, "is_video")
    post["product_type"] = _scalar(flat, "product_type")   # "clips" == reel
    post["taken_at_timestamp"] = _scalar(flat, "taken_at_timestamp")
    post["video_duration"] = _scalar(flat, "video_duration")
    post["video_view_count"] = _scalar(flat, "video_view_count")
    post["play_count"] = _scalar(flat, "play_count")
    post["owner"] = _scalar(flat, "username")
    post["owner_followers"] = _count(flat, "edge_followed_by")
    post["likes"] = _count(flat, "edge_media_preview_like") or _count(flat, "edge_liked_by")
    post["comments"] = _count(flat, "edge_media_to_comment")
    post["is_carousel"] = '"edge_sidecar_to_children"' in flat
    post["music"] = _scalar(flat, "song_name")
    post["music_artist"] = _scalar(flat, "artist_name")

    # Embeds zero out the like count and drop taken_at_timestamp, so a 0 here
    # means "not disclosed", not "no likes". The relative age in the footer
    # ("2w") is the only dating signal an anonymous fetch gets.
    if not post["likes"]:
        post["likes"] = None
    m = re.search(r">(\d+[wdhms]|[A-Z][a-z]{2} \d{1,2}, \d{4})<", raw)
    post["age_text"] = m.group(1) if m else None

    m = re.search(r'"dimensions":\s*\{"height":\s*(\d+),\s*"width":\s*(\d+)', flat)
    if m:
        post["dimensions"] = {"height": int(m.group(1)), "width": int(m.group(2))}

    # The rendered caption block is more reliable than the escaped JSON copy.
    cap = None
    m = re.search(r'class="Caption"[^>]*>(.*?)</div>', raw, re.S)
    if m:
        body = re.sub(r"<br\s*/?>", "\n", m.group(1))
        body = re.sub(r"<[^>]+>", "", body)
        cap = htmllib.unescape(body).strip()
        cap = re.sub(r"^%s\s*" % re.escape(post["owner"] or ""), "", cap).strip()
        cap = re.sub(r"\n?View all \d[\d,]* comments\s*$", "", cap).strip()
        cap = re.sub(r"\n?\d[\d,]*[wdhms]\s*$", "", cap).strip()
    post["caption"] = cap or None

    if cap:
        post["hashtags"] = re.findall(r"#(\w+)", cap)
        post["mentions"] = sorted(set(re.findall(r"@([A-Za-z0-9_.]+)", cap)))
    else:
        post["hashtags"], post["mentions"] = [], []

    m = re.search(r"View all ([\d,]+) comments", raw)
    if m and not post["comments"]:
        post["comments"] = int(m.group(1).replace(",", ""))
    return post


def load_shortcodes(account):
    path = account_dir(account) / "shortcodes.json"
    if not path.exists():
        sys.exit(f"missing {path} -- run the discovery step first (see README)")
    data = json.loads(path.read_text(encoding="utf-8"))
    items = data["items"] if isinstance(data, dict) else data
    out = []
    for i, it in enumerate(items):
        if isinstance(it, str):
            it = {"shortcode": it}
        it.setdefault("grid_rank", i + 1)
        out.append(it)
    return out


def cmd_extract(args):
    """Fetch + parse one embed page per shortcode into posts.json."""
    adir = account_dir(args.account)
    raw_dir = adir / "raw_embed"
    items = load_shortcodes(args.account)[: args.limit]
    posts, failures = [], []

    for n, item in enumerate(items, 1):
        sc = item["shortcode"]
        raw_path = raw_dir / f"{sc}.html"
        cached = (raw_path.exists() and not args.force
                  and EMBED_MARKER in raw_path.read_text(encoding="utf-8", errors="replace"))
        if not cached:
            ok = False
            for attempt in range(1, 4):
                code, size = curl(f"https://www.instagram.com/p/{sc}/embed/captioned/",
                                  raw_path, BROWSER_HEADERS)
                raw = raw_path.read_text(encoding="utf-8", errors="replace") if raw_path.exists() else ""
                if code == 200 and EMBED_MARKER in raw:
                    ok = True
                    break
                # 200 + no marker == login shell: back off, it is rate limiting.
                time.sleep(args.delay * attempt * 3)
            if not ok:
                failures.append({"shortcode": sc, "http": code, "bytes": size})
                print(f"  [{n}/{len(items)}] {sc} FAILED http={code}", flush=True)
                continue
            time.sleep(args.delay + random.uniform(0, args.jitter))

        raw = raw_path.read_text(encoding="utf-8", errors="replace")
        post = parse_embed(raw, sc)
        post["grid_rank"] = item.get("grid_rank")
        for k in ("grid_views", "grid_caption", "post_kind"):
            if item.get(k) is not None:
                post[k] = item[k]
        posts.append(post)
        cap = (post["caption"] or "").split("\n")[0][:58]
        print(f"  [{n}/{len(items)}] {sc} video={bool(post['video_url'])} {cap}", flush=True)

    (adir / "posts.json").write_text(
        json.dumps({"account": args.account, "extracted": len(posts),
                    "failures": failures, "posts": posts}, indent=2),
        encoding="utf-8")
    print(f"\nextracted {len(posts)} posts, {len(failures)} failures -> {adir/'posts.json'}")


def cmd_download(args):
    """Download every video in posts.json, re-extracting expired URLs."""
    adir = account_dir(args.account)
    data = json.loads((adir / "posts.json").read_text(encoding="utf-8"))
    vids = [p for p in data["posts"] if p.get("video_url")][: args.limit]
    out_dir = adir / "videos"
    report = []

    for n, post in enumerate(vids, 1):
        sc = post["shortcode"]
        path = out_dir / f"{post.get('grid_rank', n):03d}_{sc}.mp4"
        if path.exists() and path.stat().st_size >= MIN_VIDEO_BYTES and not args.force:
            report.append({"shortcode": sc, "path": path.name,
                           "bytes": path.stat().st_size, "status": "cached"})
            print(f"  [{n}/{len(vids)}] {sc} cached", flush=True)
            continue

        code, size = curl(post["video_url"], path, MEDIA_HEADERS, timeout=300)
        if code in (403, 410) or size < MIN_VIDEO_BYTES:
            # Signed URL expired -- re-extract the embed and retry once.
            raw_path = adir / "raw_embed" / f"{sc}.html"
            curl(f"https://www.instagram.com/p/{sc}/embed/captioned/", raw_path, BROWSER_HEADERS)
            fresh = parse_embed(raw_path.read_text(encoding="utf-8", errors="replace"), sc)
            if fresh.get("video_url"):
                post["video_url"] = fresh["video_url"]
                code, size = curl(post["video_url"], path, MEDIA_HEADERS, timeout=300)

        ok = size >= MIN_VIDEO_BYTES
        report.append({"shortcode": sc, "path": path.name, "bytes": size,
                       "http": code, "status": "ok" if ok else "failed"})
        print(f"  [{n}/{len(vids)}] {sc} {'ok' if ok else 'FAILED'} "
              f"{size/1e6:.2f} MB", flush=True)
        if not ok and path.exists():
            path.unlink()
        time.sleep(args.delay * 0.4)

    (adir / "download_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    good = sum(1 for r in report if r["status"] in ("ok", "cached"))
    print(f"\n{good}/{len(vids)} videos on disk -> {out_dir}")


def cmd_probe(args):
    """ffprobe every downloaded file so posts.json carries real media facts."""
    adir = account_dir(args.account)
    data = json.loads((adir / "posts.json").read_text(encoding="utf-8"))
    by_sc = {p["shortcode"]: p for p in data["posts"]}

    for path in sorted((adir / "videos").glob("*.mp4")):
        sc = path.stem.split("_", 1)[1]
        res = subprocess.run(
            ["ffprobe", "-v", "error", "-of", "json", "-show_format",
             "-show_streams", str(path)], capture_output=True, text=True)
        try:
            probe = json.loads(res.stdout)
        except json.JSONDecodeError:
            continue
        v = next((s for s in probe.get("streams", []) if s.get("codec_type") == "video"), {})
        a = next((s for s in probe.get("streams", []) if s.get("codec_type") == "audio"), None)
        num, _, den = (v.get("r_frame_rate") or "0/1").partition("/")
        post = by_sc.setdefault(sc, {"shortcode": sc})
        post["media"] = {
            "file": path.name,
            "bytes": path.stat().st_size,
            "duration_s": round(float(probe.get("format", {}).get("duration", 0)), 2),
            "width": v.get("width"),
            "height": v.get("height"),
            "fps": round(int(num) / int(den or 1), 2) if num else None,
            "vcodec": v.get("codec_name"),
            "acodec": a.get("codec_name") if a else None,
            "has_audio": a is not None,
        }
        print(f"  {path.name} {post['media']['duration_s']}s "
              f"{post['media']['width']}x{post['media']['height']} "
              f"audio={post['media']['has_audio']}", flush=True)

    data["posts"] = [by_sc[k] for k in sorted(by_sc, key=lambda s: by_sc[s].get("grid_rank") or 999)]
    (adir / "posts.json").write_text(json.dumps(data, indent=2), encoding="utf-8")
    probed = sum(1 for p in data["posts"] if p.get("media"))
    print(f"\nprobed {probed} files")


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["extract", "download", "probe"])
    ap.add_argument("--account", required=True)
    ap.add_argument("--limit", type=int, default=100)
    ap.add_argument("--delay", type=float, default=1.6, help="seconds between IG requests")
    ap.add_argument("--jitter", type=float, default=1.2)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    {"extract": cmd_extract, "download": cmd_download, "probe": cmd_probe}[args.command](args)


if __name__ == "__main__":
    main()
