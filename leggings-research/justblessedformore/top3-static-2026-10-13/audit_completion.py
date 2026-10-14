"""Reconcile requested image slots, saved revisions and the Vercel upload inventory."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json

ROOT = Path(__file__).resolve().parent
APP = ROOT.parents[2] / 'celeste-ad-library'

def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

selection, cards = read(ROOT / 'selection.json'), read(ROOT / 'cards.json')
parents = {c['parent'] for c in cards}
slots = [{'key': s['key'], 'parent': s['key']} for s in selection if s['key'] not in parents] + cards
assert len(slots) == len({s['key'] for s in slots})
inventory = []
for slot in slots:
    key = slot['key']
    files = sorted((ROOT / 'images').glob(key + '*.png'), key=lambda p: (p.stat().st_mtime_ns, p.name))
    inventory.append({'key': key, 'parent': slot['parent'], 'versions': [f.name for f in files], 'latest': files[-1].name if files else None})
missing = [s['key'] for s in inventory if not s['latest']]
per_ad = []
for s in selection:
    images = [i for i in inventory if i['parent'] == s['key']]
    per_ad.append({'key': s['key'], 'expected': len(images), 'generated': sum(bool(i['latest']) for i in images)})
manifest = read(APP / 'data/media-manifest.json')
tree = read(APP / '.sync/deployed-files-current.json')
deployed = {}
def walk(nodes, prefix=''):
    for node in nodes:
        path = prefix + node['name']
        if node['type'] == 'directory':
            walk(node.get('children', []), path + '/')
        else:
            deployed[path] = node.get('uid')
walk(tree)
upload = []
for name, source in manifest.items():
    if '/images/' not in source:
        continue
    local = APP.parent / source
    sha = hashlib.sha1(local.read_bytes()).hexdigest()
    upload.append({'source': source, 'media': name, 'deployed_bytes_match': deployed.get('src/public/media/' + name) == sha})
unimported = []
for folder in ['top3-static-2026-10-13', 'offer-refresh-2026-10-13', 'features-benefits-test/recreation-v2']:
    for f in (ROOT.parent / folder / 'images').glob('*'):
        if f.suffix.lower() in ['.png', '.jpg', '.jpeg', '.webp'] and f.relative_to(APP.parent).as_posix() not in manifest.values():
            unimported.append(f.name)
result = {'checked_at': datetime.now(timezone.utc).isoformat(), 'selected_ads': len(selection), 'expected_images': len(slots), 'generated_image_slots': len(slots)-len(missing), 'saved_image_files': len(list((ROOT / 'images').glob('*.png'))), 'ads_with_all_images': sum(a['expected'] == a['generated'] for a in per_ad), 'missing_images': missing, 'ads': per_ad, 'image_slots': inventory, 'upload': {'deployment': read(APP / '.sync/state.json')['deploymentId'], 'generated_files': len(upload), 'matching_deployed_files': sum(i['deployed_bytes_match'] for i in upload), 'unimported': unimported, 'files': upload}, 'quality': 'Contact-sheet screening completed; detailed correction queue remains open. Not approved for ad publication.'}
(ROOT / 'completion-audit.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8', newline='\n')
status = read(ROOT / 'STATUS.json')
status.update({'selected_ads': len(selection), 'ads_with_generated_image': sum(a['generated'] > 0 for a in per_ad), 'remaining_ads': sum(a['generated'] == 0 for a in per_ad), 'ads_with_all_images': result['ads_with_all_images'], 'total_image_assets': len(slots), 'generated_unique_image_assets': result['generated_image_slots'], 'remaining_image_assets': len(missing), 'missing_image_keys': missing, 'final_quality_review': 'screening completed; corrections and source comparison remain open', 'generation_service': 'Generation resumed on October 14. Remaining exact-composition requests received safety rejections; see saved records. Higher-coverage wardrobe alternatives are explicitly labelled.'})
status['generation_blocked_ads'] = [a['key'] for a in per_ad if a['generated'] == 0]
status['higher_coverage_alternatives'] = [s['key'] for s in inventory if s['latest'] and 'coverage-alternative' in s['latest']]
(ROOT / 'STATUS.json').write_text(json.dumps(status, indent=2) + '\n', encoding='utf-8', newline='\n')
print(json.dumps({k:v for k,v in result.items() if k not in ['ads','image_slots','upload']}))
print(json.dumps({k:v for k,v in result['upload'].items() if k != 'files'}))
