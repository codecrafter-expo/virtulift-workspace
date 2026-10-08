"""Download SMALL thumbnails (width=180) of every TC media item used by the family into the session
scratchpad (NOT the project) - analysis only, for the contact sheets. Cached; polite spacing."""
import json, os, re, sys, time, urllib.request, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(os.path.dirname(HERE), "data", "gallery", "raw")
SCRATCH = r"C:\Users\keita\AppData\Local\Temp\claude\C--Users-keita-OneDrive-Desktop\371bc74f-0688-460b-8e4c-5a102be6bed3\scratchpad\tc_thumbs"
os.makedirs(SCRATCH, exist_ok=True)
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36"


def norm(src):
    s = src if src.startswith("http") else "https:" + src
    return s.split("?")[0]


def key(src):
    base = norm(src).split("/")[-1]
    return hashlib.md5(norm(src).encode()).hexdigest()[:8] + "_" + re.sub(r"[^A-Za-z0-9._-]", "_", base)[-60:]


def thumb(src, width=180):
    fp = os.path.join(SCRATCH, key(src))
    if not fp.lower().endswith((".jpg", ".png", ".jpeg", ".webp")):
        fp += ".jpg"
    if os.path.exists(fp) and os.path.getsize(fp) > 0:
        return fp
    u = norm(src) + "?width=%d" % width
    req = urllib.request.Request(u, headers={"User-Agent": UA, "Accept": "image/jpeg,image/png;q=0.9,*/*;q=0.5"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                data = r.read()
            with open(fp, "wb") as f:
                f.write(data)
            time.sleep(0.15)
            return fp
        except Exception as e:
            time.sleep(2 * (attempt + 1))
    return None


if __name__ == "__main__":
    srcs = []
    for fn in os.listdir(RAW):
        if not fn.endswith(".js.json"):
            continue
        d = json.load(open(os.path.join(RAW, fn), encoding="utf-8"))
        for m in d.get("media", []):
            srcs.append(m.get("src") or (m.get("preview_image") or {}).get("src"))
    ctx = json.load(open(os.path.join(RAW, "ctx_the-staple-6-pack.json"), encoding="utf-8"))
    for grp in ("packs_data_json", "singles_data_json", "families_data_json", "alternative_length_family_data_json"):
        for p in ctx[grp]:
            for m in (p.get("media") or [])[:2] if grp == "singles_data_json" else (p.get("media") or []):
                srcs.append(m.get("src"))
            cv = p.get("carousel_video")
            if cv and (cv.get("preview_image") or {}).get("src"):
                srcs.append(cv["preview_image"]["src"])
    fam = (ctx.get("video_data") or {}).get("family_carousel_video") or {}
    if (fam.get("preview_image") or {}).get("src"):
        srcs.append(fam["preview_image"]["src"])
    for b in ctx.get("bundle_products_data_json", []):
        if b.get("featured_image"):
            srcs.append(b["featured_image"])
    extra = sys.argv[1:]
    srcs += extra
    uniq = list(dict.fromkeys(norm(s) for s in srcs if s))
    print("unique", len(uniq))
    ok = 0
    for i, s in enumerate(uniq):
        if thumb(s):
            ok += 1
    print("downloaded/cached", ok)
