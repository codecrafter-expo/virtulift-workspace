#!/usr/bin/env python
"""Wave 2: index every cached record that has not yet been visually reviewed,
fetch its media, and build contact sheets.

Eligibility rule enforced here: nothing is filtered by brand name, category or
keyword. A brand can advertise leggings in a creative that never says the word,
and a creative whose copy says "leggings" may show shorts. Every record with a
media URL gets a picture and a reviewer's eyes; only the pixels decide.

Codes are W0001+ so they cannot collide with the worker slices (U....) or the
first coordinator lane (C....).
"""
import json, os, hashlib, time, collections, datetime, urllib.request, argparse, threading
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.join(ROOT, 'work')
W2 = os.path.join(WORK, os.environ.get('WAVE_DIR', 'wave2'))
EXT = {'image/png': '.png', 'image/jpeg': '.jpg', 'image/webp': '.webp', 'image/gif': '.gif'}


def reviewed_ids():
    """Ad ids already covered by a worker or coordinator classification."""
    done = set()
    idx = json.load(open(os.path.join(WORK, 'index.json'), encoding='utf-8'))
    units = {u['code']: u for u in idx['units']}
    for extra in [os.path.join(WORK, 'coordinator', 'backfill-index.json'),
                  os.path.join(WORK, 'wave2', 'index.json'),
                  os.path.join(WORK, 'wave3', 'index.json')]:
        if os.path.exists(extra):
            for u in json.load(open(extra, encoding='utf-8')).get('units', []):
                units[u['code']] = u
    lanes = ['agent-A', 'agent-B', 'agent-C', 'coordinator']
    lanes += [os.path.join('wave2', x) for x in ['A', 'B', 'C', 'D', 'E']]
    lanes += [os.path.join('wave3', x) for x in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ']
    lanes += [os.path.join('wave3', 'S%03d' % i) for i in range(1, 251)]
    for p in lanes:
        f = os.path.join(WORK, p, 'classifications.json')
        if not os.path.exists(f):
            continue
        d = json.load(open(f, encoding='utf-8'))
        for row in d.get('entries', []) + d.get('rejections', []):
            u = units.get(row['code'])
            if u:
                done.update(u.get('dup_ids', [u['id']]))
    return done, units


_disk_lock = threading.Lock()


def fetch_media(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'leggings-research/1.0 (local cache backfill)'})
    with urllib.request.urlopen(req, timeout=60) as resp:
        content = resp.read()
        kind = resp.headers.get('Content-Type', '').split(';')[0]
    if not kind.startswith('image/'):
        raise ValueError('not an image: ' + kind)
    digest = hashlib.sha256(content).hexdigest()
    dest = os.path.join(ROOT, 'media', digest + EXT.get(kind, '.img'))
    with _disk_lock:
        if not os.path.exists(dest):
            tmp = dest + '.part'
            with open(tmp, 'wb') as f:
                f.write(content)
            os.replace(tmp, dest)
    return 'media/' + os.path.basename(dest), digest


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--skip-download', action='store_true')
    ap.add_argument('--workers', type=int, default=28)
    a = ap.parse_args()
    os.makedirs(W2, exist_ok=True)
    L = json.load(open(os.path.join(ROOT, 'library.json'), encoding='utf-8'))
    done, prior_units = reviewed_ids()
    prior_sha = set(u.get('sha256') for u in prior_units.values())
    side = {}
    for p in [os.path.join(WORK, 'coordinator', 'backfill-media.json')]:
        if os.path.exists(p):
            side.update(json.load(open(p, encoding='utf-8')))
    stripf = os.path.join(WORK, 'coordinator', 'carousel-strips.json')
    strips = json.load(open(stripf, encoding='utf-8')) if os.path.exists(stripf) else {}
    cardf = os.path.join(WORK, 'coordinator', 'carousel-media.json')
    cardidx = json.load(open(cardf, encoding='utf-8')) if os.path.exists(cardf) else {}

    todo = [(k, r) for k, r in L.items() if k not in done]
    print('records not yet visually reviewed:', len(todo))

    manifest_path = os.path.join(W2, 'media.json')
    got = json.load(open(manifest_path, encoding='utf-8')) if os.path.exists(manifest_path) else {}
    fails = []
    if not a.skip_download:
        pending = []
        for k, r in todo:
            if k in got or k in side:
                continue
            if r.get('local_image'):
                got[k] = {'local_image': r['local_image'], 'media_sha256': r.get('media_sha256')}
                continue
            url = (r.get('source') or {}).get('image')
            if not url:
                fails.append({'id': k, 'reason': 'no image URL in snapshot'})
                continue
            pending.append((k, url))
        print('media to download: %d' % len(pending), flush=True)
        lock = threading.Lock()
        count = {'n': 0}

        def grab(item):
            k, url = item
            for attempt in range(3):
                try:
                    li, sha = fetch_media(url)
                    with lock:
                        got[k] = {'local_image': li, 'media_sha256': sha,
                                  'media_provenance': {'source_url': url,
                                                       'fetched_at': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                                                       'method': 'CDN GET, no auth header, no API credit'}}
                        count['n'] += 1
                        n = count['n']
                    if n % 2000 == 0:
                        with lock:
                            snap = dict(got)
                        json.dump(snap, open(manifest_path, 'w', encoding='utf-8'), indent=1)
                        print('  ...%d/%d media, %d fail' % (n, len(pending), len(fails)), flush=True)
                    return
                except Exception as exc:
                    if attempt == 2:
                        with lock:
                            fails.append({'id': k, 'reason': '%s: %s' % (type(exc).__name__, exc)})
                    else:
                        time.sleep(0.5 * (attempt + 1))

        with ThreadPoolExecutor(max_workers=a.workers) as ex:
            list(ex.map(grab, pending))
        json.dump(got, open(manifest_path, 'w', encoding='utf-8'), indent=1)
        json.dump(fails, open(os.path.join(W2, 'media-failures.json'), 'w', encoding='utf-8'), indent=1)
    print('media available for wave 2:', len(got), 'failures:', len(fails))

    # one visual unit per unique media file, skipping anything already reviewed
    by_sha = collections.OrderedDict()
    for k, r in todo:
        st = strips.get(k)
        m = got.get(k) or side.get(k)
        if st:
            m = {'local_image': st['strip'], 'media_sha256': 'strip:' + k}
        if not m:
            continue
        sha = m['media_sha256']
        if sha in prior_sha:
            continue
        src = r.get('source') or {}
        rd = (src.get('running_duration') or {}).get('days')
        started = None
        if src.get('started_running'):
            try:
                started = datetime.datetime.fromtimestamp(src['started_running'] / 1000,
                                                          datetime.timezone.utc).strftime('%Y-%m-%d')
            except Exception:
                pass
        row = {'id': k, 'ad_id': src.get('ad_id'), 'brand': r.get('brand') or r.get('advertiser'),
               'advertiser': r.get('advertiser'), 'brand_id': src.get('brand_id'),
               'image': m['local_image'], 'sha256': sha,
               'days': rd if isinstance(rd, int) else None, 'live': src.get('live'),
               'started': started, 'fmt': (src.get('display_format') or '').lower(),
               'headline': r.get('headline_raw'), 'primary': r.get('primary_text_raw'),
               'cta': src.get('cta_type') or src.get('cta_title'), 'link_url': src.get('link_url'),
               'foreplay_url': src.get('foreplay_url'), 'categories': src.get('categories') or [],
               'product_category': src.get('product_category')}
        if st:
            cm = cardidx.get(k, {})
            row['carousel'] = {
                'strip_image': st['strip'],
                'cards_shown': st.get('cards_shown'), 'cards_total': st.get('cards_total'),
                'truncated': st.get('truncated', False),
                'cards': [{'index': c.get('index'), 'local_image': c.get('local_image'),
                           'headline_raw': c.get('headline_raw'),
                           'description_raw': c.get('description_raw'),
                           'link_description_raw': c.get('link_description_raw'),
                           'title_raw': c.get('title_raw'), 'cta_text_raw': c.get('cta_text_raw'),
                           'type': c.get('type'), 'video_url': c.get('video_url')}
                          for c in cm.get('cards', [])]}
        if sha in by_sha:
            by_sha[sha]['dup_ids'].append(k)
            if (row['days'] or 0) > (by_sha[sha]['days'] or 0):
                by_sha[sha]['days'] = row['days']
            continue
        row['dup_ids'] = [k]
        by_sha[sha] = row
    units = list(by_sha.values())
    units.sort(key=lambda r: ((r['brand'] or '').lower(), -(r['days'] or 0)))
    for i, u in enumerate(units):
        u['code'] = (os.environ.get('WAVE_CODE', 'W') + '%04d') % (i + 1)
    json.dump({'built_at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
               'new_visual_units': len(units), 'units': units},
              open(os.path.join(W2, 'index.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print('new visual units:', len(units),
          'across', len(set((u['brand'] or '') for u in units)), 'advertiser pages')

    try:
        font = ImageFont.truetype('arial.ttf', 26); small = ImageFont.truetype('arial.ttf', 20)
    except Exception:
        font = small = ImageFont.load_default()
    cols, rows, tile, label_h = 5, 4, 380, 62
    sdir = os.path.join(W2, 'sheets'); os.makedirs(sdir, exist_ok=True)
    per = cols * rows; n = 0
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
        sheet.save(os.path.join(sdir, 'sheet-%02d.jpg' % n), quality=82)
    print('wave-2 sheets:', n)


if __name__ == '__main__':
    main()
