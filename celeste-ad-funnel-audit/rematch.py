import json, re, unicodedata, urllib.request, hashlib
from pathlib import Path
DESK = Path(r"C:\Users\keita\OneDrive\Desktop")
idx=[DESK/l.strip() for l in open('data/allvid.txt',encoding='utf8') if l.strip()]
byid={}
for p in idx:
    for m in re.findall(r'(\d{15,})',p.name): byid.setdefault(m,[]).append(p)
def norm(s):
    s=unicodedata.normalize('NFKD',s)
    return re.sub(r'[^a-z0-9]+','',s.lower())
bynorm={}
for p in idx: bynorm.setdefault(norm(p.stem),[]).append(p)
NAMED={
 'UGC - Latina Testimonial via Halara':'Other Creatives/Latina Testimonial via Halara.mp4',
 'UGC - Latina Testimonial via Halara Correct Ad Copy':'Other Creatives/Latina Testimonial via Halara.mp4',
 'UGC - Comedic Angle Via Halara':'Other Creatives/Comedic Angel via Halara.mp4',
 'UGC - Music via Halara':'Other Creatives/Music.mp4',
 'UGC - Testimonial via Oner':'Other Creatives/Testimonal via Oner.mp4',
}
VROOT=DESK/'BrandSearch-pipeline'/'Making Creatives'/'Videos'
v=json.load(open('data/videos.json'))
STRICT_MIN=10
hit=0
for vid,x in v.items():
    cand=None; how=None
    names=' | '.join(x['ads'])
    for t in re.findall(r'(\d{15,})',names):
        if t in byid: cand,how=byid[t][0],'tiktok_id'; break
    if not cand:
        for a in x['ads']:
            if a in NAMED and (VROOT/NAMED[a]).exists(): cand,how=VROOT/NAMED[a],'named_map'; break
    if not cand:
        for a in x['ads']:
            n=norm(a)
            if len(n)>=STRICT_MIN and n in bynorm: cand,how=bynorm[n][0],'exact_norm'; break
    if not cand:
        for a in x['ads']:
            n=norm(a)
            if len(n)<STRICT_MIN: continue
            for k,fs in bynorm.items():
                if len(k)>=STRICT_MIN and (n==k or (len(k)>=14 and k in n) or (len(n)>=14 and n in k)):
                    cand,how=fs[0],'substr'; break
            if cand: break
    x['local']=str(cand) if cand else None
    x['match']=how
    if cand: hit+=1
json.dump(v,open('data/videos.json','w'),indent=1)
import collections
print(f"STRICT match: {hit}/{len(v)}  by method: {collections.Counter(x['match'] for x in v.values())}")
print(f"unmatched spend: ${sum(x['spend'] for x in v.values() if not x['local']):,.2f} of ${sum(x['spend'] for x in v.values()):,.2f}")
