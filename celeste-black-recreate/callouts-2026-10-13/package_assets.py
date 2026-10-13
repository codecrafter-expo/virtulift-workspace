"""Copy generated files, verify the deliverable set, and build a local review gallery."""
import hashlib
import json
import shutil
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from PIL import Image

ROOT = Path(__file__).resolve().parent
COLORS = ['Black', 'Carbon', 'Hot Fudge', 'Mood Indigo', 'Volcanic Ash', 'Aura Orange']
NAMES = {'1': '02-shape-support.png', '2': '03-slimming-look.png', '3': '04-no-roll-no-slip.png'}

for job in json.loads((ROOT / 'generation-manifest.json').read_text(encoding='utf-8')):
    path = ROOT / 'final' / job['key'][:-1] / NAMES[job['key'][-1]]
    path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(job['generated_path'], path)
for i, name in NAMES.items():
    path = ROOT / 'final/black' / name
    path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / f'sources/black-callout-{i}.png', path)

manifest = []
sections = []
for color in COLORS:
    slug = color.lower().replace(' ', '-')
    cards = [f'<figure><img src="sources/{slug}-reference.png" alt="{color} existing hero reference"><figcaption>Existing color reference</figcaption></figure>']
    for i, name in NAMES.items():
        path = ROOT / 'final' / slug / name
        if not path.exists():
            raise RuntimeError(f'Missing required deliverable: {path}')
        with Image.open(path) as image:
            image.verify()
        with Image.open(path) as image:
            dimensions = list(image.size)
        manifest.append({'color': color, 'gallery_position': int(i)+1, 'file': path.relative_to(ROOT).as_posix(), 'dimensions': dimensions, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest(), 'method': 'original-black-source' if color == 'Black' else 'built-in-imagegen-edit'})
        cards.append(f'<figure><a href="final/{slug}/{name}" target="_blank"><img src="final/{slug}/{name}" alt="{color} {name[3:-4].replace("-", " ")}"></a><figcaption>Gallery image {int(i)+1}</figcaption></figure>')
    sections.append(f'<section id="{slug}"><h2>{color}</h2><div class="grid">{"".join(cards)}</div></section>')
assert len(manifest) == 18
assert len({item['sha256'] for item in manifest}) == 18
(ROOT / 'deliverables.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8', newline='\n')
nav = ''.join(f'<a href="#{c.lower().replace(" ", "-")}">{c}</a>' for c in COLORS)
html = '''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>UltraSculpt color callouts</title>
<style>body{margin:0;background:#f7f5f0;color:#202523;font:16px/1.5 system-ui,sans-serif}header,main{max-width:1500px;margin:auto;padding:32px}h1{font-size:36px;margin:0}header p{max-width:850px;color:#56605b}nav{display:flex;gap:10px;flex-wrap:wrap}nav a{padding:8px 15px;border:1px solid #bdc4bb;border-radius:20px;color:#254329;text-decoration:none}section{padding:12px 0 40px;scroll-margin-top:20px}.grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px}figure{margin:0;background:white;border-radius:12px;overflow:hidden;border:1px solid #e1e1d9}img{display:block;width:100%;height:auto;aspect-ratio:1164/1351;object-fit:contain;background:#d8dde0}figcaption{padding:12px;color:#5d665f;font-size:14px}h2{font-size:24px}@media(max-width:850px){.grid{grid-template-columns:repeat(2,minmax(0,1fr))}header,main{padding:20px}h1{font-size:28px}}</style>
<header><h1>UltraSculpt · color callouts</h1><p>Three callouts for each of the six available colors. Compare each set with its existing product color reference. Click a callout to inspect the full-resolution file.</p><p>Aura Orange follows its current red-toned product photo. The color galleries are connected to the unpublished simple-bogo preview.</p><nav>''' + nav + '</nav></header><main>' + ''.join(sections) + '</main></html>'
(ROOT / 'review.html').write_text(html, encoding='utf-8', newline='\n')
with ZipFile(ROOT / 'callouts-six-colors.zip', 'w', ZIP_DEFLATED) as archive:
    for item in manifest:
        archive.write(ROOT / item['file'], item['file'])
    archive.write(ROOT / 'deliverables.json', 'deliverables.json')
    archive.write(ROOT / 'review.html', 'review.html')
    archive.write(ROOT / 'shopify-callouts.json', 'shopify-callouts.json')
    for color in COLORS:
        ref = 'sources/' + color.lower().replace(' ', '-') + '-reference.png'
        archive.write(ROOT / ref, ref)
print(f'Validated {len(manifest)} unique images across {len(COLORS)} colors.')
print('Created review.html, deliverables.json, and callouts-six-colors.zip')
