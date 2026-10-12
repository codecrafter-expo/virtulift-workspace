#!/usr/bin/env python
"""Coordinator-only media back-fill for cached records that have an image URL
but no local file.

This is a plain CDN GET against the media host already recorded in the cached
snapshot. It sends no Authorization header, hits no Foreplay API endpoint and
consumes no provider credits -- it only materialises media for records that were
already paid for and saved. Results go to a side manifest so library.json is not
rewritten while parallel workers are reading the package.
"""
import json, os, hashlib, time, urllib.request, urllib.error, argparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.join(ROOT, 'work', 'coordinator')
OUT = os.path.join(WORK, 'backfill-media.json')
EXT = {'image/png': '.png', 'image/jpeg': '.jpg', 'image/webp': '.webp', 'image/gif': '.gif'}

# Advertiser pages whose cached records plausibly show leggings / tights / activewear.
# Everything else in the image-less set is broad-search noise (politics, non-profits,
# news, software, pool parts) and is deliberately not fetched.
TARGETS = {
    'FIERCEPULSE', 'Halara', 'BARA Sportswear', 'DHVANI', 'BLANQI', 'Sweaty Betty',
    'GearBunch', 'Yeoreo', 'Contur', 'Fabletics', 'Little & Lively', 'Ryderwear',
    'NoMiNoU Designs', 'Miss Mary of Sweden', 'VERO MODA', 'Fanka', 'STRONGER',
    'Zasuwa', 'Peachista', "Women's Best", 'Intwine Fashion', 'AYBL', 'Balzac Paris',
    'Preggo Leggings', 'Snoga Athletics', 'LSKD', 'Rihoas', 'ShapellxOfficial',
    'Cellumove', 'Cellumove Fitwear', 'We are Pomme', 'Mooslover', 'FIGS', 'Shapenwear',
    'Thrivin Gymwear', 'Waterlust', 'Sand Cloud', 'Jennah Organics', 'Oratory06',
    'LITB Her Lifestyle', 'Athletic Bee', 'Calzedonia', 'Anaconda Fightwear',
    'Muscle Nation', 'OYSHO', 'Berlook', 'PACT', 'Mlewstyling', 'Ionix Labs',
    'Dancing Queens - your onlineshop for dancing shoes & apparel',
}


def targets():
    with open(os.path.join(ROOT, 'work', 'index.json'), encoding='utf-8') as f:
        idx = json.load(f)
    out = []
    for r in idx['no_image_records']:
        if r['brand'] in TARGETS:
            out.append(r['id'])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--limit', type=int, default=0)
    a = ap.parse_args()
    with open(os.path.join(ROOT, 'library.json'), encoding='utf-8') as f:
        L = json.load(f)
    ids = targets()
    if a.limit:
        ids = ids[:a.limit]
    os.makedirs(WORK, exist_ok=True)
    done = {}
    if os.path.exists(OUT):
        with open(OUT, encoding='utf-8') as f:
            done = json.load(f)
    saved, skipped, failures = 0, 0, []
    for n, key in enumerate(ids, 1):
        if key in done and done[key].get('local_image'):
            skipped += 1
            continue
        rec = L.get(key)
        url = (rec or {}).get('source', {}).get('image')
        if not url:
            failures.append({'id': key, 'reason': 'no image URL in snapshot'})
            continue
        ok = False
        for attempt in range(3):
            try:
                req = urllib.request.Request(url, headers={'User-Agent': 'leggings-research/1.0 (local cache backfill)'})
                with urllib.request.urlopen(req, timeout=60) as resp:
                    content = resp.read()
                    kind = resp.headers.get('Content-Type', '').split(';')[0]
                if not kind.startswith('image/'):
                    raise ValueError('not an image: ' + kind)
                digest = hashlib.sha256(content).hexdigest()
                dest = os.path.join(ROOT, 'media', digest + EXT.get(kind, '.img'))
                if not os.path.exists(dest):
                    with open(dest, 'wb') as f:
                        f.write(content)
                done[key] = {
                    'local_image': 'media/' + os.path.basename(dest),
                    'media_sha256': digest,
                    'media_provenance': {'source_url': url, 'fetched_at': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                                         'method': 'CDN GET, no auth header, no API credit'},
                }
                saved += 1
                ok = True
                break
            except Exception as exc:
                if attempt == 2:
                    failures.append({'id': key, 'reason': '%s: %s' % (type(exc).__name__, exc)})
                else:
                    time.sleep(1 + attempt)
        if n % 25 == 0:
            with open(OUT, 'w', encoding='utf-8') as f:
                json.dump(done, f, indent=1)
            print('  ...%d/%d saved=%d fail=%d' % (n, len(ids), saved, len(failures)), flush=True)
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(done, f, indent=1)
    with open(os.path.join(WORK, 'backfill-failures.json'), 'w', encoding='utf-8') as f:
        json.dump(failures, f, indent=1)
    print(json.dumps({'attempted': len(ids), 'saved': saved, 'already_had': skipped,
                      'failures': len(failures)}))


if __name__ == '__main__':
    main()
