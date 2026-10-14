"""Audit every imported original and edit against the live image renderer."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen
import argparse
import json
import subprocess
from PIL import Image

APP = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('--base-url', default='https://celeste-creative-library-preview-virtulift.vercel.app')
parser.add_argument('--output', default='.sync/live-media-audit.json')
parser.add_argument('--authenticated', action='store_true', help='Use the installed Vercel CLI authorization for a protected preview.')
args = parser.parse_args()
data = json.loads((APP / 'data/library.json').read_text(encoding='utf-8'))
manifest = json.loads((APP / 'data/media-manifest.json').read_text(encoding='utf-8'))
missing = []
for ad in data['ads']:
    if ad['cards']:
        missing.extend({'ad': ad['id'], 'slot': c['id'], 'reason': 'No generated file'} for c in ad['cards'] if not c['generated'])
    elif not any(v['image'] for v in ad['versions']):
        missing.append({'ad': ad['id'], 'slot': ad['id'], 'reason': 'No generated file'})

def inspect(name):
    result = {'media': name, 'source': manifest[name]}
    try:
        url = args.base_url.rstrip('/') + '/media/' + quote(name)
        with urlopen(Request(url, method='HEAD'), timeout=30) as response:
            result['raw_status'] = response.status
            result['raw_type'] = response.headers.get('Content-Type')
            if not (result['raw_type'] or '').startswith('image/'):
                return {**result, 'ok': False, 'audit_blocked': True, 'error': 'Authentication or non-image response; not evidence of a missing asset.'}
        optimized = args.base_url.rstrip('/') + '/_next/image?url=' + quote('/media/' + name, safe='') + '&w=640&q=75'
        with urlopen(Request(optimized, headers={'Accept': 'image/webp,image/*'}), timeout=45) as response:
            content = response.read()
            result['render_status'] = response.status
            result['render_type'] = response.headers.get('Content-Type')
        with Image.open(BytesIO(content)) as image:
            image.load()
            result['size'] = list(image.size)
        result['ok'] = result['raw_status'] == result['render_status'] == 200 and all(result['size'])
    except Exception as error:
        result.update(ok=False, error=str(error))
    return result

results = []
if args.authenticated:
    folder = APP / '.sync/authenticated-render-audit'
    folder.mkdir(parents=True, exist_ok=True)
    lines = []
    for index, name in enumerate(manifest):
        url = args.base_url.rstrip('/') + '/_next/image?url=' + quote('/media/' + name, safe='') + '&w=640&q=75'
        lines += ['url = ' + json.dumps(url), 'output = ' + json.dumps((folder / f'{index}.bin').as_posix())]
    config = folder / 'requests.cfg'
    config.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    first = next(iter(manifest))
    subprocess.run(['vercel.cmd', 'curl', '/media/' + first, '--deployment', args.base_url, '--', '--output', str(folder / 'raw-probe.bin'), '--config', str(config), '--parallel', '--parallel-max', '6', '--silent', '--show-error'], cwd=APP, check=True)
    for index, name in enumerate(manifest):
        result = {'media': name, 'source': manifest[name]}
        try:
            with Image.open(folder / f'{index}.bin') as image:
                image.load()
                result.update(ok=True, size=list(image.size), format=image.format)
        except Exception as error:
            result.update(ok=False, error=str(error))
        results.append(result)
else:
    # A login redirect must not be misreported as hundreds of broken images.
    probe = inspect(next(iter(manifest)))
    if probe.get('audit_blocked'):
        results.append(probe)
    else:
        with ThreadPoolExecutor(max_workers=6) as pool:
            pending = [pool.submit(inspect, name) for name in manifest]
            for future in as_completed(pending):
                results.append(future.result())
                if len(results) % 50 == 0:
                    print(f'Checked {len(results)}/{len(manifest)} image URLs', flush=True)
report = {'checked_at': datetime.now(timezone.utc).isoformat(), 'url': args.base_url, 'authenticated': args.authenticated, 'ads': len(data['ads']), 'expected_media': len(manifest), 'missing_slots': missing, 'media_checked': len(results), 'media_passed': sum(r['ok'] for r in results), 'failures': [r for r in results if not r['ok']], 'results': sorted(results, key=lambda r: r['media'])}
output = APP / args.output
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8', newline='\n')
print(json.dumps({k:v for k,v in report.items() if k not in ['results', 'failures']}))
