import json, subprocess, sys, os
from concurrent.futures import ThreadPoolExecutor
ids=json.load(open(sys.argv[1])); outdir=sys.argv[2]
os.makedirs(outdir,exist_ok=True)
def one(v):
    o='%s/%s.json'%(outdir,v)
    if os.path.exists(o) and os.path.getsize(o)>200: return (v,'cached')
    r=subprocess.run([sys.executable,'glyph_sweep.py','--video','../videos/%s.mp4'%v,'--out',o],
                     capture_output=True,text=True)
    if r.returncode!=0: return (v,'ERROR '+(r.stderr or '')[-120:])
    try:
        d=json.loads(r.stdout.strip().splitlines()[-1]); return (v,'%d frames, %d chains'%(d['frames'],len(d['tracks'])))
    except Exception: return (v,'ok')
with ThreadPoolExecutor(max_workers=4) as ex:
    for v,msg in ex.map(one,ids): print('%-22s %s'%(v,msg), flush=True)
print('SWEEPDONE')
