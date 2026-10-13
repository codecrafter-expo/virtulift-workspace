"""Validate and copy source outputs; map uploaded mobile and portrait artwork."""
import hashlib
import json
import shutil
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent
jobs = json.loads((ROOT/'responsive-generation-results.json').read_text(encoding='utf-8'))
uploads = json.loads((ROOT/'responsive-upload-receipts.json').read_text(encoding='utf-8'))
by_key = {u['key']:u for u in uploads}
assert len(jobs) == len(by_key) == 30
colors = json.loads((ROOT/'qa/diagnosis.json').read_text(encoding='utf-8'))[0]['colors']
old = json.loads((ROOT/'shopify-callouts.json').read_text(encoding='utf-8'))
mapping = {}
deliverables = []
for color in colors:
    name = color['name']
    mobile = sorted([j for j in jobs if j['color']==name and j['layout']=='mobile'], key=lambda j:j['type'])
    portrait = sorted([j for j in jobs if j['color']==name and j['layout']=='desktop'], key=lambda j:j['type'])
    assert len(mobile)==4
    hero = color['image']
    if hero.startswith('//'):
        hero = 'https:'+hero
    callouts = [by_key[j['key']]['url'] for j in portrait] if portrait else [x['url'] for x in old[name]]
    assert len(callouts)==3
    mapping[name] = {'mobile':[by_key[j['key']]['url'] for j in mobile],'desktop':[hero]+callouts}
for j in jobs:
    source = Path(j['output'])
    with Image.open(source) as im:
        im.load()
        width,height=im.size
    assert (width==height) if j['layout']=='mobile' else (height>width),j['key']
    target = ROOT/'responsive'/j['layout']/(j['key']+'.png')
    target.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(source,target)
    deliverables.append({'key':j['key'],'color':j['color'],'layout':j['layout'],'dimensions':[width,height],'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'file':str(target.relative_to(ROOT)),**by_key[j['key']]})
for filename,data in [('responsive-shopify-images.json',mapping),('responsive-deliverables.json',deliverables)]:
    (ROOT/filename).write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8',newline='\n')
print('Validated 24 square mobile images, six portrait callouts, and 48 responsive gallery mappings.')
