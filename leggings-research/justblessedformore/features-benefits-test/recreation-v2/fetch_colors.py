import json
from pathlib import Path
import requests
ROOT=Path(__file__).resolve().parent
data=json.loads((ROOT/'product-snapshot.json').read_text(encoding='utf-8'))
headers={'User-Agent':'Mozilla/5.0 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)'}
sources=[]
for color,name in [('Dawn Brown','brown'),("Night's Purple",'purple'),('Mood Indigo','blue'),('Falling Gray Purple','mauve')]:
    record=next(v for v in data['variants'] if v['option1']==color and v.get('featured_image'))
    url=record['featured_image']['src']
    if url.startswith('//'): url='https:'+url
    r=requests.get(url,headers=headers,timeout=60)
    r.raise_for_status()
    path=ROOT/'product-reference'/f'{name}.jpg'
    path.write_bytes(r.content)
    sources.append({'color':color,'file':path.name,'source_url':url})
(ROOT/'product-reference-sources.json').write_text(json.dumps(sources,indent=2),encoding='utf-8')
print('Saved actual color references:',', '.join(x['color'] for x in sources))
