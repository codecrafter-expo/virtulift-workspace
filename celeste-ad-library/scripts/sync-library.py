"""Read existing creative-session outputs; never modify their source files."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import html
import json
import re
import shutil

APP = Path(__file__).resolve().parents[1]
DESKTOP = APP.parent
BASE = DESKTOP / 'leggings-research/justblessedformore'
MEDIA = APP / 'public/media'
MEDIA.mkdir(parents=True, exist_ok=True)
manifest = {}

def read(path, fallback=None):
    return json.loads(path.read_text(encoding='utf-8-sig')) if path.exists() else fallback

def plain(value):
    if not value or not isinstance(value, str):
        return ''
    value = re.sub(r'<br\s*/?>', '\n', value, flags=re.I)
    return html.unescape(re.sub(r'<[^>]*>', '', value)).strip()

def media(path):
    path = path.resolve()
    if not path.is_file():
        return None
    relative = path.relative_to(DESKTOP).as_posix()
    name = hashlib.sha256(relative.encode()).hexdigest()[:16] + path.suffix.lower()
    target = MEDIA / name
    if not target.exists() or target.stat().st_mtime_ns != path.stat().st_mtime_ns or target.stat().st_size != path.stat().st_size:
        shutil.copy2(path, target)
    manifest[name] = relative
    return '/media/' + name

def copy_data(primary='', headline='', description=''):
    return {'primary': plain(primary), 'headline': plain(headline), 'description': plain(description)}

ads = []
refresh = BASE / 'offer-refresh-2026-10-13'
jobs = {j['key']: j for j in read(refresh / 'jobs.json', [])}
historic_root = BASE / 'features-benefits-test/recreation-v2'
historic = {j['source_id']: j for j in read(historic_root / 'creative-package.json', [])}
for j in read(refresh / 'review-manifest.json', []):
    job = jobs[j['key']]
    s = j['source']
    old = historic.get(s.get('id', ''))
    versions = []
    if old:
        versions.append({'id': 'oct10', 'label': 'Oct 10 · FALLSALE archive', 'image': media(historic_root / old['image']), 'copy': copy_data(old.get('adapted_primary'), old.get('adapted_headline'), old.get('adapted_description')), 'prompt': old.get('prompt', ''), 'promptNote': old.get('prompt_note', ''), 'note': old.get('change_note', ''), 'archived': True})
    record_files = sorted((refresh / 'generation-records').glob(j['key'] + '*.json'), key=lambda p: p.stat().st_mtime)
    record = read(record_files[-1], {}) if record_files else {}
    output = media(refresh / j['output']) if j.get('output') else None
    ac = j.get('adapted_copy', {})
    versions.append({'id': 'oct13', 'label': 'Oct 13 · Offer refresh', 'image': output, 'copy': copy_data(ac.get('primary'), ac.get('headline'), ac.get('description')), 'prompt': record.get('prompt') or job.get('prompt', ''), 'promptNote': 'Saved session prompt. The selected asset remains a review draft.', 'note': j.get('note', ''), 'archived': False})
    oc = j.get('original_copy', {})
    raw = s.get('source_ad', {})
    started = s.get('started_utc')
    if not started and raw.get('started_running'):
        started = datetime.fromtimestamp(raw['started_running'] / 1000, timezone.utc).strftime('%Y-%m-%d')
    review_state = 'attention' if j.get('status') in ['blocked', 'needs-review', 'needs-correction'] else ('review' if output else 'pending')
    ads.append({'id': j['key'], 'brand': j['brand'], 'format': 'Features / benefits' if j['key'].startswith('fb') else 'Product hero / social proof', 'title': s.get('layout') or s.get('reason') or s.get('format') or j['category'], 'batch': 'Original 30 · offer refresh', 'sourceId': s.get('id', ''), 'sourceUrl': s.get('foreplay_url') or raw.get('foreplay_url', ''), 'days': s.get('days', raw.get('running_duration', {}).get('days')), 'started': started, 'sourceLive': s.get('live', raw.get('live')), 'original': media(refresh / j['original']), 'originalCopy': copy_data(oc.get('primary'), oc.get('headline'), oc.get('description')), 'versions': versions, 'cards': [], 'rank': s.get('rank', job.get('number')), 'note': j.get('note', ''), 'status': review_state, 'session': 'Resume creative format video review', 'sessionId': '01a1376a-a540-7683-8e33-a26e77b7cea2'})

top = BASE / 'top3-static-2026-10-13'
status = read(top / 'STATUS.json', {})
blocked = set(status.get('generation_blocked_ads', []))
cards = read(top / 'cards.json', [])
for j in read(top / 'selection.json', []):
    key, s = j['key'], j['source']
    versions = []
    for suffix, label in [('', 'Initial draft'), ('-exact-claims', 'Exact-claims mockup'), ('-english', 'English revision'), ('-corrected', 'Corrected draft')]:
        image = media(top / 'images' / (key + suffix + '.png'))
        if image:
            record = read(top / 'records' / (key + suffix + '.json'), {})
            if not record:
                record = read(top / 'records' / (key + '.json'), {})
            versions.append({'id': suffix or 'initial', 'label': label, 'image': image, 'copy': copy_data(), 'prompt': record.get('prompt', ''), 'promptNote': 'Saved generation record; companion copy has not been supplied in this batch.', 'note': 'Internal mockup. Source claims, endorsements, deadlines or results are not verified Celeste evidence.', 'archived': False})
    card_items = []
    for c in cards:
        if c['parent'] != key:
            continue
        cs = c.get('source', {})
        ci = media(top / 'images' / (c['key'] + '.png'))
        card_items.append({'id': c['key'], 'original': media(Path(c['original'])), 'generated': ci, 'headline': plain(cs.get('headline') or cs.get('title')), 'description': plain(cs.get('description') or cs.get('link_description'))})
    has_output = bool(versions) or any(c['generated'] for c in card_items)
    note = 'Generation and final quality review are separate; these assets are review drafts.'
    state = 'review' if has_output else 'pending'
    if key in blocked:
        note = 'The regeneration session recorded a failed generation attempt. No finished recreation is available.'
        state = 'attention'
    if key == '17-01-W1154':
        note = 'Known model/layout mismatch in the draft; correction was rejected. This ad remains unfinished.'
        state = 'attention'
    ads.append({'id': key, 'brand': s['brand'], 'format': j['format_name'], 'title': j.get('selection_notes', {}).get('distinct_approach') or s.get('why') or j['format_name'], 'batch': 'Top 3 per format', 'sourceId': s.get('code', ''), 'sourceUrl': s.get('foreplay', ''), 'days': s.get('days'), 'started': s.get('started'), 'sourceLive': s.get('live'), 'original': media(top / 'originals' / (key + '.webp')), 'originalCopy': copy_data(s.get('primary_text'), s.get('headline'), s.get('link_description')), 'versions': versions, 'cards': card_items, 'rank': j.get('dashboard_rank'), 'note': note, 'status': state, 'session': 'Regenerate top ads by format', 'sessionId': '01a13795-d295-74c1-b23d-f8519b9d372a'})

data = {'syncedAt': datetime.now(timezone.utc).isoformat(), 'ads': ads, 'shortfalls': read(top / 'shortfalls.json', []), 'sources': ['features-benefits-test/recreation-v2/creative-package.json', 'offer-refresh-2026-10-13/review-manifest.json', 'top3-static-2026-10-13/selection.json'], 'notice': 'Internal design review. Generated assets are drafts, not approved advertisements. Some mockups retain competitor claims or endorsements that are not verified Celeste evidence.'}
(APP / 'data').mkdir(exist_ok=True)
(APP / 'data/library.json').write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
(APP / 'data/media-manifest.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8', newline='\n')
assert len({a['id'] for a in ads}) == len(ads), 'Duplicate ad IDs'
print(json.dumps({'ads': len(ads), 'with_generated_image': sum(bool(a['versions']) and any(v['image'] for v in a['versions']) or any(c['generated'] for c in a['cards']) for a in ads), 'media_files': len(manifest), 'media_mb': round(sum((MEDIA / n).stat().st_size for n in manifest) / 1024**2, 1)}))
