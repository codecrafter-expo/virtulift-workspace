#!/usr/bin/env python
"""Index and contact-sheet the back-filled media as the coordinator's own review
lane (unit codes C0001+). These units were image-less when the worker slices were
cut, so they overlap with no worker's assignment.
"""
import json, os, collections, datetime
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COORD = os.path.join(ROOT, 'work', 'coordinator')

with open(os.path.join(ROOT, 'work', 'index.json'), encoding='utf-8') as f:
    idx = json.load(f)
with open(os.path.join(COORD, 'backfill-media.json'), encoding='utf-8') as f:
    bf = json.load(f)

by_id = {r['id']: r for r in idx['no_image_records']}
seen_sha = {u['sha256'] for u in idx['units']}

by_sha = collections.OrderedDict()
dupes_of_existing = []
for ad_id, patch in bf.items():
    row = dict(by_id.get(ad_id, {'id': ad_id}))
    row['image'] = patch['local_image']
    row['sha256'] = patch['media_sha256']
    row['media_provenance'] = patch['media_provenance']
    if row['sha256'] in seen_sha:
        dupes_of_existing.append(ad_id)
        continue
    sha = row['sha256']
    if sha in by_sha:
        by_sha[sha]['dup_ids'].append(ad_id)
        if (row.get('days') or 0) > (by_sha[sha].get('days') or 0):
            by_sha[sha]['days'] = row.get('days')
        continue
    row['dup_ids'] = [ad_id]
    by_sha[sha] = row

units = list(by_sha.values())
units.sort(key=lambda r: (r['brand'].lower(), -(r.get('days') or 0)))
for i, u in enumerate(units):
    u['code'] = 'C%04d' % (i + 1)

with open(os.path.join(COORD, 'backfill-index.json'), 'w', encoding='utf-8') as f:
    json.dump({'built_at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
               'backfilled_records': len(bf),
               'new_visual_units': len(units),
               'identical_to_already_reviewed_media': dupes_of_existing,
               'units': units}, f, indent=1, ensure_ascii=False)

print('back-filled records:', len(bf))
print('new unique visual units:', len(units))
print('exact dupes of media already in a worker slice:', len(dupes_of_existing))
print(collections.Counter(u['brand'] for u in units).most_common())

try:
    font = ImageFont.truetype('arial.ttf', 26); small = ImageFont.truetype('arial.ttf', 20)
except Exception:
    font = small = ImageFont.load_default()
cols, rows, tile, label_h = 5, 4, 380, 62
sdir = os.path.join(COORD, 'sheets')
os.makedirs(sdir, exist_ok=True)
per = cols * rows
n = 0
for s in range(0, len(units), per):
    chunk = units[s:s + per]
    sheet = Image.new('RGB', (cols * tile, rows * (tile + label_h)), (248, 248, 250))
    d = ImageDraw.Draw(sheet)
    for i, u in enumerate(chunk):
        cx = (i % cols) * tile; cy = (i // cols) * (tile + label_h)
        try:
            im = Image.open(os.path.join(ROOT, u['image'])).convert('RGB')
            im.thumbnail((tile - 10, tile - 10))
            sheet.paste(im, (cx + (tile - im.width) // 2, cy + (tile - im.height) // 2))
        except Exception:
            d.text((cx + 12, cy + tile // 2), 'MISSING', fill=(200, 0, 0), font=font)
        d.rectangle([cx + 2, cy + 2, cx + tile - 3, cy + tile + label_h - 3], outline=(190, 190, 200))
        d.text((cx + 10, cy + tile + 4), u['code'], fill=(10, 10, 10), font=font)
        d.text((cx + 10, cy + tile + 32), u['brand'][:22], fill=(60, 60, 70), font=small)
        dd = u.get('days')
        tag = ('%sd' % dd if dd is not None else '?d') + (' LIVE' if u.get('live') else '')
        d.text((cx + tile - 115, cy + tile + 32), tag,
               fill=(0, 110, 60) if u.get('live') else (120, 120, 120), font=small)
    n += 1
    sheet.save(os.path.join(sdir, 'sheet-%02d.jpg' % n), quality=82)
print('coordinator sheets:', n)
