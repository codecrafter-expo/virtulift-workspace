#!/usr/bin/env python
"""Download EVERY card of every carousel ad, in order, and record each card's
own copy.

Why this exists: a carousel's persuasion lives across its cards. Judging one
still is not judging the ad, and a single still is useless as a recreation
reference. The earlier pipeline stored only `source.image`.

Verified against the API: carousel ads DO carry a populated `cards` array, each
card holding its own image, video, headline, description, link_description,
title, cta_text and type. Note that `link_description` exists at CARD level even
though the parent ad record has no such field - earlier notes in this package
saying the Meta link description is unavailable are correct only for
single-image ads.

CDN GET only: no Authorization header, no API endpoint, no credits.
"""
import os, sys, json, time, hashlib, urllib.request, argparse, threading
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, 'work', 'coordinator', 'carousel-media.json')
EXT = {'image/png': '.png', 'image/jpeg': '.jpg', 'image/webp': '.webp', 'image/gif': '.gif'}


_disk_lock = threading.Lock()


def fetch(url):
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
    ap.add_argument('--max-cards', type=int, default=12,
                    help='safety cap on cards stored per ad')
    ap.add_argument('--workers', type=int, default=24)
    a = ap.parse_args()
    with open(os.path.join(ROOT, 'library.json'), encoding='utf-8') as f:
        L = json.load(f)
    done = json.load(open(OUT, encoding='utf-8')) if os.path.exists(OUT) else {}

    targets = []
    for ad_id, rec in L.items():
        src = rec.get('source') or {}
        cards = src.get('cards')
        if isinstance(cards, list) and cards:
            targets.append((ad_id, rec, cards))
    print('ads with a populated cards array: %d' % len(targets), flush=True)

    fails = []
    counter = {'ads': 0, 'cards': 0}
    lock = threading.Lock()
    todo = [t for t in targets if t[0] not in done]
    print('to download: %d ads (%d already done)' % (len(todo), len(done)), flush=True)

    def one(t):
        ad_id, rec, cards = t
        out_cards = []
        for i, c in enumerate(cards[:a.max_cards]):
            url = c.get('image')
            entry = {'index': i, 'headline_raw': c.get('headline'),
                     'description_raw': c.get('description'),
                     'link_description_raw': c.get('link_description'),
                     'title_raw': c.get('title'), 'cta_text_raw': c.get('cta_text'),
                     'type': c.get('type'), 'video_url': c.get('video'),
                     'source_url': url, 'local_image': None, 'media_sha256': None}
            if url:
                for attempt in range(3):
                    try:
                        li, sha = fetch(url)
                        entry['local_image'] = li
                        entry['media_sha256'] = sha
                        with lock:
                            counter['cards'] += 1
                        break
                    except Exception as exc:
                        if attempt == 2:
                            with lock:
                                fails.append({'id': ad_id, 'card': i, 'reason': type(exc).__name__})
                        else:
                            time.sleep(0.5 * (attempt + 1))
            out_cards.append(entry)
        with lock:
            done[ad_id] = {'card_count_total': len(cards), 'card_count_stored': len(out_cards),
                           'truncated': len(cards) > a.max_cards, 'cards': out_cards,
                           'fetched_at': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                           'method': 'CDN GET, no auth header, no API credit'}
            counter['ads'] += 1
            n = counter['ads']
        if n % 250 == 0:
            with lock:
                snapshot = dict(done)
            json.dump(snapshot, open(OUT, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
            print('  %d/%d ads, %d card images, %d failures'
                  % (n, len(todo), counter['cards'], len(fails)), flush=True)

    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        list(ex.map(one, todo))
    saved_cards = counter['cards']

    json.dump(done, open(OUT, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    json.dump(fails, open(os.path.join(ROOT, 'work', 'coordinator', 'carousel-media-failures.json'),
                          'w', encoding='utf-8'), indent=1)
    tot = sum(v['card_count_stored'] for v in done.values())
    print(json.dumps({'carousel_ads': len(done), 'cards_recorded': tot,
                      'card_images_saved_this_run': saved_cards, 'failures': len(fails)}))


if __name__ == '__main__':
    main()
