#!/usr/bin/env python
"""Build the JSON the static site runs on.

Writes site/public/data/{ads,top10,meta}.json.

Copy fidelity rules carried through from the research:
  * The Foreplay field `description` IS the ad's primary text. It is exposed as
    primary_text and never relabelled.
  * A separate Meta link description does NOT exist for single-image ads. It
    DOES exist per card on carousels. Both states are stated explicitly rather
    than left blank.
  * Nothing is paraphrased, translated or filled in.
"""
import json, os, collections, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, 'site', 'public', 'data')
COORD = os.path.join(ROOT, 'work', 'coordinator')
THUMB = os.path.join(ROOT, 'site', 'public', 'img', 'thumb')
FULLDIR = os.path.join(ROOT, 'site', 'public', 'img', 'full')


def key_for(p):
    return os.path.splitext(os.path.basename(p or ''))[0]


def main():
    os.makedirs(SITE, exist_ok=True)
    ref = json.load(open(os.path.join(COORD, 'reference-set.json'), encoding='utf-8'))
    lib = json.load(open(os.path.join(ROOT, 'library.json'), encoding='utf-8'))
    fsets = json.load(open(os.path.join(COORD, 'format-sets.json'), encoding='utf-8'))
    picks_path = os.path.join(ROOT, 'work', 'site', 'top10-picks.json')
    picks = json.load(open(picks_path, encoding='utf-8')) if os.path.exists(picks_path) else {}

    names = {f: d.get('format_name') for f, d in fsets['formats'].items()}
    have_full = {os.path.splitext(f)[0] for f in os.listdir(FULLDIR)} if os.path.isdir(FULLDIR) else set()
    ads = {}
    for f, rows in ref['by_format'].items():
        if f == 'unclassified':
            continue
        for r in rows:
            if not r.get('local_image'):
                continue
            code = r['code']
            car = r.get('carousel')
            cards = []
            if car:
                for c in car.get('cards', []):
                    if not c.get('local_image'):
                        continue
                    cards.append({
                        'i': c.get('index'),
                        'thumb': key_for(c['local_image']),
                        'headline': c.get('headline_raw'),
                        'description': c.get('description_raw'),
                        'link_description': c.get('link_description_raw'),
                        'title': c.get('title_raw'),
                        'cta': c.get('cta_text_raw'),
                        'src': c.get('source_url'),
                    })
            ads[code] = {
                'code': code, 'brand': r['brand'], 'fmt': f, 'fmt_name': names.get(f),
                'days': r.get('days_recorded'), 'live': bool(r.get('live')),
                'started': r.get('started_running'),
                'img': key_for(r['local_image']),
                'src': ((lib.get(r['id']) or {}).get('source') or {}).get('image'),
                'full': key_for(r['local_image']) in have_full,
                'primary_text': r.get('primary_text_raw'),
                'headline': r.get('headline_raw'),
                'link_description': (None if car else False),
                'cta': r.get('cta'),
                'dest': r.get('link_url'),
                'foreplay': r.get('foreplay_url'),
                'tags': r.get('secondary_tags') or [],
                'why': r.get('why_this_format'),
                'warn': r.get('claim_warning'),
                'cards': cards,
                'n_cards': len(cards),
                'reviewer': r.get('reviewer'),
            }

    # merge curator notes
    top = {}
    full_imgs = []
    for f, data in (picks or {}).items():
        sel = []
        for p in data.get('picks', []):
            code = p.get('code')
            ad = ads.get(code)
            if not ad:
                continue
            sel.append({**p, 'brand': ad['brand'], 'days': ad['days'], 'live': ad['live'],
                        'img': ad['img'], 'n_cards': ad['n_cards']})
            full_imgs.append(code)
        if sel:
            top[f] = {'format': f, 'format_name': names.get(f),
                      'diversity_note': data.get('diversity_note'),
                      'shortfall_note': data.get('shortfall_note'),
                      'picks': sel}

    counts = collections.Counter(a['fmt'] for a in ads.values())
    brands = sorted({a['brand'] for a in ads.values()})
    meta = {
        'built_at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'total_ads': len(ads), 'total_brands': len(brands),
        'formats': [{'id': f, 'name': names.get(f), 'count': counts[f],
                     'brands': len({a['brand'] for a in ads.values() if a['fmt'] == f}),
                     'recommended': len(top.get(f, {}).get('picks', []))}
                    for f in sorted(counts)],
        'brands': brands,
        'notes': {
            'evidence': ('days is the provider\'s recorded run duration and live status only. It is not '
                         'spend, ROAS, purchases or profit. Carousel records carry no running duration.'),
            'copy': ('primary_text is the Foreplay field `description` - the ad\'s primary text. A separate '
                     'Meta link description does not exist for single-image ads; it does exist per card on '
                     'carousels. Copy is byte-for-byte as served, never paraphrased.'),
            'claims': ('Any review count, rating, customer total or endorsement shown in a creative is that '
                       'advertiser\'s own unverified claim and is never a claim Celeste may make.'),
        },
    }

    json.dump(ads, open(os.path.join(SITE, 'ads.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, separators=(',', ':'))
    json.dump(top, open(os.path.join(SITE, 'top10.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    json.dump(meta, open(os.path.join(SITE, 'meta.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)

    # which images need the high-res tier
    want = []
    for code in set(full_imgs):
        a = ads[code]
        want.append('media/' + a['img'] + '.jpg')
        for c in a['cards']:
            want.append('media/' + c['thumb'] + '.jpg')
    # resolve real extensions
    resolved = []
    for rows in ref['by_format'].values():
        for r in rows:
            if r['code'] in set(full_imgs):
                if r.get('local_image'):
                    resolved.append(r['local_image'])
                for c in (r.get('carousel') or {}).get('cards', []):
                    if c.get('local_image'):
                        resolved.append(c['local_image'])
    os.makedirs(os.path.join(ROOT, 'work', 'site'), exist_ok=True)
    json.dump(sorted(set(resolved)),
              open(os.path.join(ROOT, 'work', 'site', 'full-image-list.json'), 'w', encoding='utf-8'),
              indent=1)

    print('ads: %d | brands: %d | formats: %d | recommended sets: %d | full-res images needed: %d'
          % (len(ads), len(brands), len(counts), len(top), len(set(resolved))))
    sizes = {f: os.path.getsize(os.path.join(SITE, f)) for f in os.listdir(SITE)}
    for k, v in sorted(sizes.items()):
        print('  %-14s %.1f MB' % (k, v / 1e6))


if __name__ == '__main__':
    main()
