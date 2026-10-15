"""Upload only the three approved editorial assets; reuse recorded uploads."""
import hashlib
import json
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from inventory import session, BASE
s=session();s.headers['revision']='2026-07-15';s.headers.pop('Content-Type',None)
receipt=ROOT/'editorial-assets.json'
rows=json.loads(receipt.read_text()) if receipt.exists() else {}
for key,filename in [('hero','editorial-hero.png'),('row1','color-row-1.png'),('row2','color-row-2.png')]:
    p=ROOT/'assets'/filename
    digest=hashlib.sha256(p.read_bytes()).hexdigest()
    if rows.get(key,{}).get('sha256')==digest:continue
    assert p.stat().st_size<5_000_000
    with p.open('rb') as f:
        r=s.post(BASE+'/image-upload',data={'name':'Celeste Welcome 03 editorial v2 - '+key},files={'file':(p.name,f,'image/png')},timeout=60)
    assert r.status_code==201,r.status_code
    d=r.json()['data'];rows[key]={'id':d['id'],'url':d['attributes']['image_url'],'file':'assets/'+filename,'sha256':digest,'generated':True}
    receipt.write_text(json.dumps(rows,indent=2),encoding='utf-8')
print('Editorial assets ready:',list(rows))
