import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
ids=json.load(open('all20.json'))
def one(v):
    r=subprocess.run([sys.executable,'glyph_find.py','--video','clean/%s.mp4'%v,
        '--step','5','--max-frames','110','--sheet','findc/%s.png'%v,'--out','findc/%s.json'%v],
        capture_output=True,text=True)
    try: return json.loads(r.stdout.strip().splitlines()[-1])
    except Exception: return {'video_id':v,'error':(r.stderr or '')[-120:]}
with ThreadPoolExecutor(max_workers=5) as ex:
    res=list(ex.map(one,ids))
json.dump(res,open('find_clean.json','w'),indent=1)
for r in sorted(res,key=lambda z:-(z.get('tracks') or [{}])[0].get('ncc_max',0) if z.get('tracks') else 0):
    if 'error' in r: print('%-22s ERROR'%r['video_id']); continue
    t=r['tracks'][0] if r['tracks'] else None
    print('%-22s top ncc=%.3f n=%-3d move=%.0f'%(r['video_id'], t['ncc_max'] if t else 0,
          t['n'] if t else 0, t['move'] if t else 0))
print('SCANDONE')
