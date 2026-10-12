#!/usr/bin/env python
"""Build the cache-first visual triage index and contact sheets.

Coordinator-owned. Reads library.json (read-only) and writes work/ artifacts.
No network access and no image generation: contact sheets are down-scaled
montages of already-saved source media, used only for review.
"""
import json, os, collections, datetime, argparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.join(ROOT, 'work')


def load():
    with open(os.path.join(ROOT, 'library.json'), encoding='utf-8') as f:
        return json.load(f)


def aliases():
    with open(os.path.join(ROOT, 'brand-aliases.json'), encoding='utf-8') as f:
        return dict((k.lower(), v) for k, v in json.load(f).items())


def norm_brand(rec, alias):
    raw = (rec.get('brand') or rec.get('advertiser') or '').strip()
    return alias.get(raw.lower(), raw)


def days(rec):
    rd = (rec.get('source') or {}).get('running_duration') or {}
    d = rd.get('days')
    return d if isinstance(d, int) else None


def started(rec):
    ms = (rec.get('source') or {}).get('started_running')
    if not ms:
        return None
    try:
        return datetime.datetime.fromtimestamp(ms / 1000, datetime.timezone.utc).strftime('%Y-%m-%d')
    except Exception:
        return None


def build_index():
    L = load()
    alias = aliases()
    with open(os.path.join(ROOT, 'duplicate-groups.json'), encoding='utf-8') as f:
        dups = json.load(f)
    sha2group = {}
    for i, sha in enumerate(sorted(dups.keys())):
        sha2group[sha] = 'G%03d' % (i + 1)

    by_sha = collections.OrderedDict()
    no_image = []
    for ad_id, rec in L.items():
        src = rec.get('source') or {}
        row = {
            'id': ad_id,
            'ad_id': src.get('ad_id'),
            'brand': norm_brand(rec, alias),
            'advertiser': rec.get('advertiser'),
            'brand_id': src.get('brand_id'),
            'image': rec.get('local_image'),
            'sha256': rec.get('media_sha256'),
            'days': days(rec),
            'live': src.get('live'),
            'started': started(rec),
            'fmt': (src.get('display_format') or '').lower(),
            'headline': rec.get('headline_raw'),
            'primary': rec.get('primary_text_raw'),
            'cta': src.get('cta_type') or src.get('cta_title') or None,
            'link_url': src.get('link_url'),
            'foreplay_url': src.get('foreplay_url'),
            'categories': src.get('categories') or [],
            'product_category': src.get('product_category'),
        }
        if not row['image']:
            no_image.append(row)
            continue
        sha = row['sha256']
        if sha in by_sha:
            by_sha[sha]['dup_ids'].append(ad_id)
            if (row['days'] or 0) > (by_sha[sha]['days'] or 0):
                by_sha[sha]['days'] = row['days']
            continue
        row['dup_ids'] = [ad_id]
        row['dup_group'] = sha2group.get(sha)
        by_sha[sha] = row

    units = list(by_sha.values())
    units.sort(key=lambda r: (r['brand'].lower(), -(r['days'] or 0), r['id']))
    for i, u in enumerate(units):
        u['code'] = 'U%04d' % (i + 1)
    os.makedirs(WORK, exist_ok=True)
    payload = {
        'built_at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'total_records': len(L),
        'records_with_image': len(L) - len(no_image),
        'visual_units': len(units),
        'records_without_image': len(no_image),
        'units': units,
        'no_image_records': no_image,
    }
    with open(os.path.join(WORK, 'index.json'), 'w', encoding='utf-8') as f:
        json.dump(payload, f, indent=1, ensure_ascii=False)
    print('visual units (unique media):', len(units))
    print('records with image:', len(L) - len(no_image))
    print('records without image:', len(no_image))
    return units


def assign(nslices=3):
    with open(os.path.join(WORK, 'index.json'), encoding='utf-8') as f:
        idx = json.load(f)
    units = idx['units']
    per_brand = collections.OrderedDict()
    for u in units:
        per_brand.setdefault(u['brand'], []).append(u)
    order = sorted(per_brand.items(), key=lambda kv: -len(kv[1]))
    keys = list('ABC')[:nslices]
    buckets = dict((k, []) for k in keys)
    for brand, rows in order:
        tgt = min(keys, key=lambda k: len(buckets[k]))
        buckets[tgt].extend(rows)
    for k in keys:
        rows = buckets[k]
        rows.sort(key=lambda r: (r['brand'].lower(), -(r['days'] or 0)))
        brands = sorted(set(r['brand'] for r in rows))
        print('agent', k, 'units', len(rows), 'brands', len(brands))
        os.makedirs(os.path.join(WORK, 'agent-' + k), exist_ok=True)
        with open(os.path.join(WORK, 'agent-%s' % k, 'assignment.json'), 'w', encoding='utf-8') as f:
            json.dump({'agent': k, 'brands': brands, 'units': rows}, f, indent=1, ensure_ascii=False)


def sheets(cols=5, rows=4, tile=380):
    from PIL import Image, ImageDraw, ImageFont
    try:
        font = ImageFont.truetype('arial.ttf', 26)
        small = ImageFont.truetype('arial.ttf', 20)
    except Exception:
        font = small = ImageFont.load_default()
    label_h = 62
    for agent in 'ABC':
        apath = os.path.join(WORK, 'agent-%s' % agent, 'assignment.json')
        if not os.path.exists(apath):
            continue
        with open(apath, encoding='utf-8') as f:
            units = json.load(f)['units']
        sdir = os.path.join(WORK, 'agent-%s' % agent, 'sheets')
        os.makedirs(sdir, exist_ok=True)
        per = cols * rows
        n = 0
        manifest = []
        for s in range(0, len(units), per):
            chunk = units[s:s + per]
            sheet = Image.new('RGB', (cols * tile, rows * (tile + label_h)), (248, 248, 250))
            d = ImageDraw.Draw(sheet)
            for i, u in enumerate(chunk):
                cx = (i % cols) * tile
                cy = (i // cols) * (tile + label_h)
                try:
                    im = Image.open(os.path.join(ROOT, u['image'])).convert('RGB')
                    im.thumbnail((tile - 10, tile - 10))
                    sheet.paste(im, (cx + (tile - im.width) // 2, cy + (tile - im.height) // 2))
                except Exception:
                    d.text((cx + 12, cy + tile // 2), 'MISSING', fill=(200, 0, 0), font=font)
                d.rectangle([cx + 2, cy + 2, cx + tile - 3, cy + tile + label_h - 3],
                            outline=(190, 190, 200))
                d.text((cx + 10, cy + tile + 4), u['code'], fill=(10, 10, 10), font=font)
                d.text((cx + 10, cy + tile + 32), u['brand'][:22], fill=(60, 60, 70), font=small)
                dd = u['days']
                tag = ('%sd' % dd if dd is not None else '?d') + (' LIVE' if u['live'] else '')
                d.text((cx + tile - 115, cy + tile + 32), tag,
                       fill=(0, 110, 60) if u['live'] else (120, 120, 120), font=small)
            n += 1
            name = 'sheet-%02d.jpg' % n
            sheet.save(os.path.join(sdir, name), quality=82)
            manifest.append({'sheet': name, 'codes': [u['code'] for u in chunk]})
        with open(os.path.join(sdir, 'sheets.json'), 'w', encoding='utf-8') as f:
            json.dump(manifest, f, indent=1)
        print('agent', agent, 'sheets', n)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['index', 'assign', 'sheets', 'all'])
    a = ap.parse_args()
    if a.cmd in ('index', 'all'):
        build_index()
    if a.cmd in ('assign', 'all'):
        assign()
    if a.cmd in ('sheets', 'all'):
        sheets()
