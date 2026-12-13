import json, subprocess, sys, os
from concurrent.futures import ThreadPoolExecutor
ids=json.load(open(sys.argv[1])); src=sys.argv[2]; outdir=sys.argv[3]; mt=sys.argv[4]
os.makedirs(outdir,exist_ok=True)
def one(v):
    r=subprocess.run([sys.executable,'glyph_find.py','--video','%s/%s.mp4'%(src,v),
        '--step','5','--max-frames','100000','--max-tracks',mt,
        '--out','%s/%s.json'%(outdir,v)],capture_output=True,text=True)
    try: return json.loads(r.stdout.strip().splitlines()[-1])
    except Exception: return {'video_id':v,'error':(r.stderr or '')[-160:]}
with ThreadPoolExecutor(max_workers=4) as ex: res=list(ex.map(one,ids))
for r in res:
    if 'error' in r: print('%-22s ERROR %s'%(r['video_id'],r['error'])); continue
    print('%-22s %d tracks'%(r['video_id'],len(r['tracks'])))
print('SCANDONE')
