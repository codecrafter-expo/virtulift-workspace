import json, re, os, subprocess, unicodedata
from pathlib import Path

DESK = Path(r"C:\Users\keita\OneDrive\Desktop")
idx = [Path(l.strip()) for l in open('data/allvid.txt', encoding='utf8') if l.strip()]
idx = [DESK / p if not p.is_absolute() else p for p in idx]
byid = {}
for p in idx:
    for m in re.findall(r'(\d{15,})', p.name):
        byid.setdefault(m, []).append(p)

def norm(s):
    s = unicodedata.normalize('NFKD', s)
    return re.sub(r'[^a-z0-9]+', '', s.lower())

bynorm = {}
for p in idx:
    bynorm.setdefault(norm(p.stem), []).append(p)

NAMED_MAP = {
    'UGC - Latina Testimonial via Halara': 'Other Creatives/Latina Testimonial via Halara.mp4',
    'UGC - Latina Testimonial via Halara Correct Ad Copy': 'Other Creatives/Latina Testimonial via Halara.mp4',
    'UGC - Comedic Angle Via Halara': 'Other Creatives/Comedic Angel via Halara.mp4',
    'UGC - Music via Halara': 'Other Creatives/Music.mp4',
    'UGC - Testimonial via Oner': 'Other Creatives/Testimonal via Oner.mp4',
}
VROOT = DESK / 'BrandSearch-pipeline' / 'Making Creatives' / 'Videos'

vids = json.load(open('data/videos.json'))
res = {}
hit = miss = 0
for vid, x in vids.items():
    cand = None
    allnames = ' | '.join(x['ads'])
    m = re.findall(r'(\d{15,})', allnames)
    for t in m:
        if t in byid:
            cand = byid[t][0]; break
    if not cand:
        for a in x['ads']:
            if a in NAMED_MAP and (VROOT / NAMED_MAP[a]).exists():
                cand = VROOT / NAMED_MAP[a]; break
    if not cand:
        for a in x['ads']:
            n = norm(a)
            if n in bynorm: cand = bynorm[n][0]; break
            for k, v in bynorm.items():
                if len(n) > 8 and (n in k or k in n): cand = v[0]; break
            if cand: break
    x['local'] = str(cand) if cand else None
    if cand: hit += 1
    else: miss += 1
print(f"matched {hit} / {len(vids)} unique videos to local files ({miss} unmatched)")
json.dump(vids, open('data/videos.json', 'w'), indent=1)
print("\n=== unmatched (by spend) ===")
for vid, x in sorted(vids.items(), key=lambda y: -y[1]['spend']):
    if not x['local']:
        print(f"  ${x['spend']:7,.0f} imp={x['imp']:6,d} {x['ads'][0][:70]}")
