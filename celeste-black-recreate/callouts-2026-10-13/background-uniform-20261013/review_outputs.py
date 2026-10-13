"""Copy opaque, shadow-preserving outputs unchanged and render QA sheets."""
import hashlib
import json
import shutil
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
jobs = json.loads((ROOT/'jobs.json').read_text(encoding='utf-8'))
(ROOT/'opaque-final').mkdir(exist_ok=True)
(ROOT/'qa').mkdir(exist_ok=True)
manifest=[]
for job in jobs:
    receipt=ROOT/'opaque-results'/f"{job['key']}.json"
    if not receipt.exists():
        continue
    result=json.loads(receipt.read_text(encoding='utf-8'))
    target=ROOT/'opaque-final'/f"{job['key']}.png"
    shutil.copyfile(result['generated_path'],target)
    im=Image.open(target)
    assert im.width==im.height if job['layout']=='mobile' else im.height>im.width, (job['key'],im.size)
    assert abs(im.width/im.height-job['dimensions'][0]/job['dimensions'][1])<.01, (job['key'],im.size)
    if im.mode=='RGBA': assert im.getchannel('A').getextrema()==(255,255), job['key']
    manifest.append({**job,**result,'final_path':str(target),'output_dimensions':list(im.size),'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'opaque':True})
(ROOT/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8',newline='\n')
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='chrome',headless=True)
    page=browser.new_page(viewport={'width':1320,'height':950},device_scale_factor=1)
    for color in dict.fromkeys(j['color'] for j in manifest):
        selected=[j for j in manifest if j['color']==color]
        cards=''.join('<figure><figcaption>'+j['key']+'</figcaption><img src="'+Path(j['final_path']).as_uri()+'"></figure>' for j in selected)
        html='<style>body{margin:12px;font:13px Arial;background:white}main{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}figure{margin:0}figcaption{height:24px}img{display:block;width:100%;height:385px;object-fit:contain;background:#d8dfe3}</style><h2>'+color+' — reference background #D8DFE3</h2><main>'+cards+'</main>'
        path=ROOT/'qa'/('review-'+color.lower().replace(' ','-')+'.html')
        path.write_text(html,encoding='utf-8')
        page.goto(path.as_uri())
        page.evaluate('Promise.all([...document.images].map(i=>i.decode()))')
        page.screenshot(path=str(path.with_suffix('.png')),full_page=True)
    browser.close()
print('Inspected',len(manifest),'opaque outputs; aspect ratios preserved, QA sheets saved.')
