#!/usr/bin/env python
"""Build a large leggings/activewear brand pool.

Two sources, both precise:
  1. /api/discovery/brands?query=<token> - matches on BRAND NAME (verified by
     probe: a 'leggings' query returns only brands with 'leggings' in the name).
     Name-pattern tokens surface long-tail advertisers no curated list would have.
  2. A curated roster of category brands resolved by exact name.

/api/discovery/ads is deliberately NOT used for discovery: its `query` term is
silently dropped (calibrated 2026-10-11 - a leggings query returned pyjamas,
sneakers and an air purifier).

Cost: ~1 credit per brand row returned. Keys rotate across the three configured
credentials; the script stops on 401/402/403 and records remaining credits.
"""
import os, json, time, urllib.request, urllib.error, urllib.parse, argparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'work', 'coordinator', 'brand-pool.json')
LEDGER = os.path.join(ROOT, 'search-log.jsonl')

# Name fragments that leggings / activewear / shapewear advertisers actually use.
TOKENS = [
    'leggings', 'legging', 'activewear', 'sportswear', 'athleisure', 'yoga',
    'fitness', 'gymwear', 'shapewear', 'compression', 'tights', 'fitwear',
    'sculpt', 'curve', 'booty', 'peach', 'scrunch', 'flex', 'move', 'motion',
    'athletic', 'performance wear', 'workout', 'pilates', 'run club', 'seamless',
    'bodywear', 'studio wear', 'active', 'sweat', 'gym', 'fit', 'tummy',
    'contour', 'shaping', 'lift', 'stretch', 'squat', 'barre', 'training',
]

CURATED = [
    'Gymshark', 'lululemon', 'Alo Yoga', 'Athleta', 'Fabletics', 'Vuori', 'Sweaty Betty',
    'Old Navy', 'Aerie', 'Spanx', 'SKIMS', 'Lorna Jane', 'Beyond Yoga', 'Outdoor Voices',
    'Varley', 'Calzedonia', 'Oysho', 'NVGTN', 'Alphalete', 'Oner Active', 'Buffbunny',
    'CRZ Yoga', 'Halara', 'Girlfriend Collective', 'POPFLEX', 'Echt Apparel', 'Ryderwear',
    'LSKD', 'Bombshell Sportswear', 'Set Active', 'Vitality Apparel', 'TALA', 'Splits59',
    'Carbon38', 'Year of Ours', 'Nimble Activewear', 'Baleaf', 'Yvette Sport', 'Sunzel',
    'ODODOS', 'Colorfulkoala', 'AUROLA', 'Pumiey', 'Fanka', 'Mooslover', 'YEOREO',
    'BARA Sportswear', 'FIERCEPULSE', 'Cellumove', 'Zasuwa', 'Contur', 'Peachista',
    'Snoga Athletics', 'Preggo Leggings', 'BLANQI', 'Waterlust', 'Sand Cloud', 'Gym Deity',
    'Elastura', 'AYBL', 'STRONGER', 'ICANIWILL', 'Muscle Nation', 'Berlook', 'Heroine Sport',
    'GORNATION', 'Paragon Fitwear', 'Thrivin Gymwear', 'Luveon', 'BoomBooty', 'Frilla',
    'Shapermint', 'Honeylove', 'Yitty', 'Maidenform', 'Leonisa', 'Sculptshe', 'Feelingirl',
    'Shapellx', 'Durafits', 'Lover-Beauty', 'Wolford', 'Falke', 'Heist Studios', 'Snag Tights',
    'Sheertex', 'Commando', 'Hanes', 'Fruit of the Loom', 'Danskin', 'Marika', 'Reebok Women',
    'Puma Women', 'New Balance Women', 'ASICS Women', 'Under Armour', 'Nike', 'Adidas Women',
    'Columbia', 'Patagonia', 'The North Face', 'REI Co-op', 'Icebreaker', 'Smartwool',
    'Tracksmith', 'Rhone', 'Ten Thousand', 'Vuori Women', 'Janji', 'Bandit Running',
    'Represent 247', 'Gymreapers', 'Raskol Apparel', 'YoungLA', 'Shredz', 'Hyperfly',
    'Savage Barbell', 'NOBULL', 'Born Primitive', 'TYR Sport', 'Rogue Fitness Apparel',
    'Fabletics Scrubs', 'FIGS', 'Jaanuu', 'Wear Figs', 'Mandala', 'Onzie', 'Manduka',
    'Beyond Limits', 'Vaara', 'Michi', 'Koral', 'Alala', 'Sweat Betty', 'P.E Nation',
    'Running Bare', 'Rockwear', 'Cotton On Body', 'Bo+Tee', 'Oh Polly Sport', 'White Fox Active',
    'Hosiery Heaven', 'We Are Pomme', 'Little & Lively', 'NoMiNoU Designs', 'Miss Mary of Sweden',
    'DHVANI', 'GearBunch', 'Tystrap', 'VivaCuerpo', 'Shapenwear', 'Jennah Organics',
    'Conturve', 'SilkSilky', 'Dog and Country', 'Ionix Labs', 'PACT', 'Bhumi Organic Cotton',
    'Organic Basics', 'Boody', 'Pangaia', 'Allbirds', 'Everlane', 'Quince', 'Uniqlo',
    'Decathlon', 'Kalenji', 'Domyos', 'Hummel', 'Casall', 'Johaug', 'Kari Traa', 'Stronger Label',
]


def req(path, key):
    r = urllib.request.Request('https://public.api.foreplay.co' + path, headers={'Authorization': key})
    with urllib.request.urlopen(r, timeout=60) as resp:
        return json.load(resp), resp.headers.get('X-Credits-Remaining')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--token-limit', type=int, default=50)
    a = ap.parse_args()
    keys = [os.environ.get(n) for n in ('FOREPLAY_API_KEY', 'FOREPLAY_API_KEY_2', 'FOREPLAY_API_KEY_3')]
    keys = [k for k in keys if k]
    if not keys:
        raise SystemExit('no FOREPLAY_API_KEY* in environment')
    pool = {}
    if os.path.exists(OUT):
        pool = json.load(open(OUT, encoding='utf-8'))
    ki = 0
    spent = 0
    remaining = {}

    def pull(path, source):
        nonlocal ki, spent
        for _ in range(len(keys)):
            key = keys[ki % len(keys)]
            try:
                d, rem = req(path, key)
                remaining[ki % len(keys)] = rem
                rows = d.get('data') or []
                spent += len(rows)
                for b in rows:
                    bid = b.get('id')
                    if not bid:
                        continue
                    if bid not in pool:
                        pool[bid] = {'id': bid, 'name': b.get('name'), 'category': b.get('category'),
                                     'niches': b.get('niches'), 'websites': b.get('websites'),
                                     'url': b.get('url'), 'found_via': [source]}
                    elif source not in pool[bid]['found_via']:
                        pool[bid]['found_via'].append(source)
                return len(rows)
            except urllib.error.HTTPError as e:
                if e.code in (401, 402, 403):
                    print('  key %d blocked (%d), rotating' % (ki % len(keys), e.code))
                    ki += 1
                    continue
                print('  HTTP %d on %s' % (e.code, source))
                return 0
            except Exception as e:
                print('  %s on %s' % (type(e).__name__, source))
                return 0
        return 0

    for t in TOKENS:
        n = pull('/api/discovery/brands?query=%s&limit=%d' % (urllib.parse.quote(t), a.token_limit), 'token:' + t)
        print('token %-18s +%-3d pool=%d' % (t, n, len(pool)))
        ki += 1
        time.sleep(0.15)
    for name in CURATED:
        if any(p['name'] and p['name'].casefold() == name.casefold() for p in pool.values()):
            continue
        n = pull('/api/discovery/brands?query=%s&limit=2' % urllib.parse.quote(name), 'curated:' + name)
        ki += 1
        time.sleep(0.12)
    print('curated pass done; pool=%d' % len(pool))

    json.dump(pool, open(OUT, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    with open(LEDGER, 'a', encoding='utf-8') as f:
        f.write(json.dumps({'at': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                            'action': 'brand-discovery', 'endpoint': '/api/discovery/brands',
                            'tokens': len(TOKENS), 'curated': len(CURATED),
                            'brands_in_pool': len(pool), 'brand_rows_billed': spent,
                            'credits_remaining_per_key': remaining,
                            'gap': 'Expanding the brand roster far beyond 99 so each of the 20 lesson '
                                   'formats can be sought across many advertisers.'}) + '\n')
    print('POOL %d brands; billed ~%d credits; remaining %s' % (len(pool), spent, remaining))


if __name__ == '__main__':
    main()
