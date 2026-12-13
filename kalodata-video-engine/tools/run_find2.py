import json, subprocess, sys, os
from concurrent.futures import ThreadPoolExecutor
# Cover the WHOLE video. The old --max-frames 110 at step 5 stopped at frame 550,
# so anything past 18 s was never looked at -- on a 58 s clip that is two thirds blind.
ids=json.load(open(sys.argv[1])); src=sys.argv[2]; outdir=sys.argv[3]
os.makedirs(outdir,exist_ok=True)
def one(v):
    r=subprocess.run([sys.executable,'glyph_find.py','--video','%s/%s.mp4'%(src,v),
        '--step','5','--max-frames','100000','--sheet','%s/%s.png'%(outdir,v),
        '--out','%s/%s.json'%(outdir,v)],capture_output=True,text=True)
    try: return json.loads(r.stdout.strip().splitlines()[-1])
    except Exception: return {'video_id':v,'error':(r.stderr or '')[-160:]}
with ThreadPoolExecutor(max_workers=5) as ex: res=list(ex.map(one,ids))
json.dump(res,open('%s/_all.json'%outdir,'w'),indent=1)
for r in res:
    if 'error' in r: print('%-22s ERROR %s'%(r['video_id'],r['error'])); continue
    t=r['tracks'][0] if r['tracks'] else None
    print('%-22s scanned %-5s top ncc=%.3f n=%-3d'%(r['video_id'],r.get('frames_scanned','?'),
          t['ncc_max'] if t else 0, t['n'] if t else 0))
print('SCANDONE')
