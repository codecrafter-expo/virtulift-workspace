import json, os, subprocess, sys, urllib.parse, urllib.request

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36")
QUERIES = ["woman yoga outdoor","woman meditation","woman stretching at home","woman walking park",
           "beach yoga woman","sunrise run woman","pilates mat woman","woman morning routine",
           "woman nature walk","woman hiking","woman breathing exercise","woman sunset stretch",
           "woman relaxing home","woman dancing outdoors","woman jogging park"]
# "premium-" clips are served with a Coverr+ watermark burned in - unusable
BAD = ("premium",)   # substring, not prefix: real names are coverr-premium-...
BAD_WORDS = ("couple","-man-","-men-","boy","father","dad","husband","family","kid","child",
             "gymnastic","backflip","handstand","aerial","spinning","mirror-at-the-gym","walking-in-the-gym","trampolin")
GOOD_WORDS = ("woman","women","yoga","pilates","stretch","run","gym","workout","fitness","dance","legging")

def api(q, page=1, size=20):
    u = f"https://coverr.co/api/videos?page={page}&page_size={size}&query={urllib.parse.quote(q)}"
    r = urllib.request.Request(u, headers={"User-Agent": UA})
    return json.loads(urllib.request.urlopen(r, timeout=30).read())

seen, picked = set(), []
for q in QUERIES:
    try: d = api(q)
    except Exception as e: print(" api fail", q, e); continue
    for h in d.get("hits", []):
        bf = h.get("base_filename")
        if not bf or bf in seen: continue
        low = bf.lower()
        if any(b in low for b in BAD): continue
        if any(w in low for w in BAD_WORDS): continue
        if not any(w in low for w in GOOD_WORDS): continue
        seen.add(bf)
        picked.append(dict(bf=bf, title=h.get("title","")[:70],
                           vertical=bool(h.get("is_vertical")), dur=float(h.get("duration") or 0)))
print(f"candidates: {len(picked)}  vertical: {sum(1 for p in picked if p['vertical'])}")
picked.sort(key=lambda p: (not p["vertical"], abs((p["dur"] or 10.0) - 8.0)))
picked = picked[:28]

ok = 0
for p in picked:
    dst = os.path.join(OUT, p["bf"] + ".mp4")
    if os.path.exists(dst) and os.path.getsize(dst) > 200000: ok += 1; continue
    url = f"https://cdn.coverr.co/videos/{p['bf']}/1080p.mp4"
    r = subprocess.run(["curl","-sL","-A",UA,"-m","150","-o",dst,url])
    sz = os.path.getsize(dst) if os.path.exists(dst) else 0
    if sz > 200000:
        ok += 1
        print(f"  OK {'V' if p['vertical'] else 'H'} {sz//1024:6}KB  {p['title'][:52]}")
    else:
        if os.path.exists(dst): os.remove(dst)
        print(f"  -- fail {p['bf'][:50]}")
print(f"\ndownloaded {ok} clips -> {OUT}")
json.dump(picked, open(os.path.join(OUT,"manifest.json"),"w"), indent=1)
