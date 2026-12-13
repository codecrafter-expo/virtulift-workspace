import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
acc=json.load(open('accept_all.json'))
def one(kv):
    v,(findir,idx)=kv
    r=subprocess.run([sys.executable,'glyph_erase.py','--video','../videos/%s.mp4'%v,
        '--out','clean/%s.mp4'%v,'--find','%s/%s.json'%(findir,v),
        '--accept',','.join(str(i) for i in idx),'--mask-r','18'],capture_output=True,text=True)
    return (r.stdout or r.stderr or '').strip().splitlines()[-1] if (r.stdout or r.stderr) else v
with ThreadPoolExecutor(max_workers=3) as ex:
    for line in ex.map(one,list(acc.items())): print(line,flush=True)
print('ERASEDONE')
