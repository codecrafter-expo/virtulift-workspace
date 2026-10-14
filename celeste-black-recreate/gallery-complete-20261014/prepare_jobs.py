"""Prepare exact-source square conversions without changing product photography."""
import json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import requests
ROOT = Path(__file__).resolve().parent
data = json.loads((ROOT/'audit-before.json').read_text(encoding='utf-8'))
colors = ['Black','Carbon','Hot Fudge','Grass Grey Green','Volcanic Ash','Evening Red']
jobs = []
for color in colors:
    media = [m for m in data['product']['media']['nodes'] if m['alt']==color and m.get('image') and m['image']['width']>100]
    for i,m in enumerate(media):
        if color=='Black' and i in (1,2,3):
            continue  # Already represented by the existing responsive benefit artwork.
        key=color.lower().replace(' ','-')+'-'+('hero' if i==0 else f'photo-{i+1:02d}')
        prompt=f'Use case: identity-preserve. Edit target: the provided original {color} leggings product photograph. Create ONE square 1:1 mobile product-gallery image, 1254x1254. Preserve the original photograph faithfully: exact same model identity, anatomy, pose, clothing, leggings color, seams, pockets, fabric texture, shoes, lighting, natural contact and floor shadows, and any existing text. Extend ONLY the studio background horizontally to make a square composition; fit the complete original portrait vertically, with its subject centered horizontally. Do not crop the existing photograph or cut off any originally visible detail. No model shift to the right, no empty reserved sticker area, no promotional sticker, no new text, no new objects, no collage, no split layout. Match the existing pale cool-gray studio background naturally across the extensions with gentle photographic falloff. Fully opaque background. Preserve any intentional close-up framing; do not invent missing body parts. Return only the single square photo.'
        jobs.append({'key':key,'color':color,'hero':i==0,'originalIndex':i,'mediaId':m['id'],'sourceUrl':m['image']['url'],'source':str(ROOT/'originals'/f'{key}.png'),'prompt':prompt})
jobs.sort(key=lambda j:not j['hero'])
(ROOT/'originals').mkdir(exist_ok=True)
(ROOT/'square').mkdir(exist_ok=True)
(ROOT/'records').mkdir(exist_ok=True)
(ROOT/'generation-jobs.json').write_text(json.dumps(jobs,indent=2),encoding='utf-8')
def fetch(j):
    p=Path(j['source'])
    if not p.exists():
        r=requests.get(j['sourceUrl']+'&width=1600',headers={'User-Agent':'Mozilla/5.0 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)'},timeout=60)
        r.raise_for_status(); p.write_bytes(r.content)
with ThreadPoolExecutor(max_workers=6) as pool:
    list(pool.map(fetch,jobs))
print('Prepared',len(jobs),'exact original sources and square-edit prompts')
