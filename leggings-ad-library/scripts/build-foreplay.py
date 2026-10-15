"""Export the sibling creative library into this static site, preserving its source.

Run with Python (Pillow installed) after `npm ci` in ../celeste-ad-library.
Only the generated foreplay/ directory is replaced; existing site files stay intact.
"""
import hashlib
import json
import shutil
import subprocess
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT.parent / 'celeste-ad-library'
STAGE = ROOT / '.foreplay-build'
OUT = ROOT / 'foreplay'
STAGE.mkdir(exist_ok=True)
for name in ('app', 'data'):
    shutil.copytree(SOURCE / name, STAGE / name, dirs_exist_ok=True)
for name in ('package.json', 'tsconfig.json', 'postcss.config.mjs'):
    shutil.copy2(SOURCE / name, STAGE / name)

def remap(value):
    if isinstance(value, dict):
        return {k: remap(v) for k, v in value.items()}
    if isinstance(value, list):
        return [remap(v) for v in value]
    if isinstance(value, str) and value.startswith('/media/'):
        return '/foreplay' + value
    return value

data = json.loads((SOURCE / 'data/library.json').read_text(encoding='utf-8'))
(STAGE / 'data/library.json').write_text(json.dumps(remap(data), ensure_ascii=False), encoding='utf-8')
library = (STAGE / 'app/library.tsx').read_text(encoding='utf-8')
library = library.replace('<Image src={src}', '<Image src={src.replace("/media/", "/previews/").replace(/\\.[^/.]+$/, ".webp")}')
library = library.replace('The automatic sync checks saved Codex regeneration outputs every 15 minutes while the local computer and Codex scheduler are available. New images, revisions, and saved copy are checked and built before a fresh preview is deployed. The snapshot time above shows the data included in this version.', 'This tab refreshes automatically after the original creative library syncs. Checks run every 15 minutes while the local computer and Codex scheduler are available. The snapshot time above shows the latest imported version.')
(STAGE / 'app/library.tsx').write_text(library, encoding='utf-8')
(STAGE / 'next.config.ts').write_text('''import type { NextConfig } from "next";
const config: NextConfig = { output: "export", basePath: "/foreplay", images: { unoptimized: true }, trailingSlash: true };
export default config;
''', encoding='utf-8')
modules = STAGE / 'node_modules'
if not modules.exists():
    # A junction reuses installed dependencies; it does not move the source project.
    subprocess.run(['powershell', '-NoProfile', '-Command',
        f"New-Item -ItemType Junction -Path '{modules}' -Target '{SOURCE / 'node_modules'}' | Out-Null"], check=True)
subprocess.run(['node', str(SOURCE / 'node_modules/next/dist/bin/next'), 'build', str(STAGE), '--webpack'], check=True, cwd=STAGE)
OUT.mkdir(exist_ok=True)
shutil.copytree(STAGE / 'out', OUT, dirs_exist_ok=True)
shutil.copytree(SOURCE / 'public/media', OUT / 'media', dirs_exist_ok=True)
(OUT / 'previews').mkdir(exist_ok=True)
media = []
for path in sorted((SOURCE / 'public/media').iterdir()):
    if not path.is_file():
        continue
    preview = OUT / 'previews' / (path.stem + '.webp')
    if not preview.exists() or preview.stat().st_mtime < path.stat().st_mtime:
        with Image.open(path) as im:
            im.thumbnail((1200, 1200))
            im.convert('RGB').save(preview, quality=85)
    media.append({'file': path.name, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()})
receipt = {'source': 'celeste-ad-library', 'syncedAt': data.get('syncedAt'), 'ads': len(data['ads']),
           'generatedAds': sum(bool(any(v.get('image') for v in a['versions']) or any(c.get('generated') for c in a['cards'])) for a in data['ads']),
           'media': media}
(ROOT / 'data/foreplay-import.json').write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8', newline='\n')
print(f"Exported {receipt['ads']} ads, {receipt['generatedAds']} with drafts, {len(media)} original files.")
