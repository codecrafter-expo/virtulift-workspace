"""Download source previews and assemble a contact sheet for visual inspection only."""
import json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import requests
from PIL import Image, ImageOps, ImageDraw

ROOT = Path(__file__).resolve().parent
data = json.loads((ROOT / 'audit-before.json').read_text(encoding='utf-8'))
COLORS = ['Black', 'Carbon', 'Hot Fudge', 'Grass Grey Green', 'Volcanic Ash', 'Evening Red']
photos = [m for m in data['product']['media']['nodes'] if m['alt'] in COLORS and m.get('image')]
(ROOT / 'source-previews').mkdir(exist_ok=True)
def fetch(m):
    path = ROOT / 'source-previews' / (m['id'].split('/')[-1] + '.png')
    if not path.exists():
        r = requests.get(m['image']['url'] + '&width=300', headers={'User-Agent':'Mozilla/5.0 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)'}, timeout=45)
        r.raise_for_status()
        path.write_bytes(r.content)
    return path
with ThreadPoolExecutor(max_workers=6) as pool:
    list(pool.map(fetch, photos))
sheet = Image.new('RGB', (11*150, 6*200), '#ffffff')
draw = ImageDraw.Draw(sheet)
for row, color in enumerate(COLORS):
    for col, m in enumerate(m for m in photos if m['alt'] == color):
        path = ROOT / 'source-previews' / (m['id'].split('/')[-1] + '.png')
        im = Image.open(path).convert('RGB')
        im.thumbnail((146, 170))
        sheet.paste(im, (col*150+(150-im.width)//2, row*200+20))
        draw.text((col*150+3,row*200+2), color+' '+str(col+1), fill='black')
sheet.save(ROOT/'source-contact.jpg')
print('Inspected source inventory:', len(photos), 'images including color swatches')
