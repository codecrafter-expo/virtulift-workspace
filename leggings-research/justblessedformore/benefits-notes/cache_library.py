"""Index saved discovery results and images without making any API calls."""
import json, hashlib, shutil, re, argparse
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
LIB=ROOT/'ad-library'
def rebuild():
    LIB.mkdir(exist_ok=True)
    (LIB/'images').mkdir(exist_ok=True)
    records={}
    files=sorted((ROOT/'features-benefits-test').glob('foreplay-*.json'))+sorted((ROOT/'benefits-notes/raw').glob('*.json'))
    for p in files:
        data=json.loads(p.read_text(encoding='utf-8'))
        for ad in data.get('data',[]) if isinstance(data,dict) else data:
            if not isinstance(ad,dict) or not ad.get('id'): continue
            row=records.setdefault(ad['id'],{'ad':{},'source_files':[]})
            row['ad'].update(ad)
            row['source_files'].append(str(p.relative_to(ROOT)).replace('\\','/'))
    for aid,row in records.items():
        dest=LIB/'images'/f'{aid}.jpg'
        for folder in ['features-benefits-test','benefits-notes']:
            src=ROOT/folder/'reference-images'/f'{aid}.jpg'
            if src.exists() and not dest.exists(): shutil.copy2(src,dest)
        row['saved_image']=str(dest.relative_to(LIB)).replace('\\','/') if dest.exists() else None
        row['image_sha256']=hashlib.sha256(dest.read_bytes()).hexdigest() if dest.exists() else None
    (LIB/'index.json').write_text(json.dumps(list(records.values()),ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'saved_ads':len(records),'saved_images':sum(bool(x['saved_image']) for x in records.values())}))
if __name__=='__main__': rebuild()
