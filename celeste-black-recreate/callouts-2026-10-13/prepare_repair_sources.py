import json
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parent
colors = json.loads((ROOT/'qa/diagnosis.json').read_text(encoding='utf-8'))[0]['colors']
for color in colors:
    if color['name'] not in ['Grass Grey Green', 'Evening Red']:
        continue
    url = 'https:' + color['image']
    response = requests.get(url, headers={'User-Agent':'CelesteQAbot/1.0 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)'}, timeout=60)
    response.raise_for_status()
    path = ROOT/'sources'/(color['name'].lower().replace(' ','-')+'-reference.png')
    path.write_bytes(response.content)
    print(path)
