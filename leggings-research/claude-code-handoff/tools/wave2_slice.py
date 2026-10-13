#!/usr/bin/env python
"""Split the wave-2 index into per-worker slices with their own contact sheets.

Slices are cut by brand so no two workers ever judge the same advertiser, and
balanced greedily by unit count.
"""
import json, os, collections, argparse
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import os as _o
W2 = os.path.join(ROOT, 'work', _o.environ.get('WAVE_DIR', 'wave2'))


def sheets_for(units, sdir, cols=None, rows=None, tile=None):
    cols = cols or int(_o.environ.get('SHEET_COLS', 5))
    rows = rows or int(_o.environ.get('SHEET_ROWS', 4))
    tile = tile or int(_o.environ.get('SHEET_TILE', 380))
    try:
        font = ImageFont.truetype('arial.ttf', 26); small = ImageFont.truetype('arial.ttf', 20)
    except Exception:
        font = small = ImageFont.load_default()
    label_h = 62
    os.makedirs(sdir, exist_ok=True)
    per = cols * rows
    n = 0
    man = []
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
            d.text((cx + 10, cy + tile + 32), (u['brand'] or '?')[:22], fill=(60, 60, 70), font=small)
            dd = u['days']
            tag = ('%sd' % dd if dd is not None else '?d') + (' LIVE' if u['live'] else '')
            d.text((cx + tile - 115, cy + tile + 32), tag,
                   fill=(0, 110, 60) if u['live'] else (120, 120, 120), font=small)
        n += 1
        name = 'sheet-%02d.jpg' % n
        sheet.save(os.path.join(sdir, name), quality=82)
        man.append({'sheet': name, 'codes': [u['code'] for u in chunk]})
    json.dump(man, open(os.path.join(sdir, 'sheets.json'), 'w', encoding='utf-8'), indent=1)
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--workers', type=int, default=4)
    a = ap.parse_args()
    idx = json.load(open(os.path.join(W2, 'index.json'), encoding='utf-8'))
    units = idx['units']
    per_brand = collections.OrderedDict()
    for u in units:
        per_brand.setdefault(u['brand'] or '?', []).append(u)
    keys = ([chr(ord('A') + i) for i in range(a.workers)] if a.workers <= 26
            else ['S%03d' % (i + 1) for i in range(a.workers)])
    buckets = dict((k, []) for k in keys)
    for brand, rows in sorted(per_brand.items(), key=lambda kv: -len(kv[1])):
        tgt = min(keys, key=lambda k: len(buckets[k]))
        buckets[tgt].extend(rows)
    for k in keys:
        rows = buckets[k]
        rows.sort(key=lambda r: ((r['brand'] or '').lower(), -(r['days'] or 0)))
        d = os.path.join(W2, k)
        os.makedirs(d, exist_ok=True)
        brands = sorted(set((r['brand'] or '?') for r in rows))
        json.dump({'agent': 'W-' + k, 'brands': brands, 'units': rows},
                  open(os.path.join(d, 'assignment.json'), 'w', encoding='utf-8'),
                  indent=1, ensure_ascii=False)
        n = sheets_for(rows, os.path.join(d, 'sheets'))
        print('W-%s units %-5d brands %-3d sheets %d' % (k, len(rows), len(brands), n))


if __name__ == '__main__':
    main()
