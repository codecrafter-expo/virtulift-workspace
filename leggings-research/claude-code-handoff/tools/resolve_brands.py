#!/usr/bin/env python
"""Resolve Foreplay brand ids for a diverse leggings roster.

Why this exists: /api/discovery/ads silently DROPS the `query` term (calibrated
2026-10-11 - a leggings query returned pyjamas, sneakers and an air purifier),
so keyword discovery cannot find brands. /api/discovery/brands DOES honour the
query term, at roughly 1 credit per brand returned. Resolving ids here and then
using /api/brand/getAdsByBrandId is the only precise way to spend credits.

Key is read from the environment only.
"""
import os, json, time, urllib.request, urllib.error, argparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'work', 'coordinator', 'resolved-brands.json')
LEDGER = os.path.join(ROOT, 'search-log.jsonl')

# Deliberately spread across tiers so the library is not all one size of brand.
ROSTER = {
 'large': ['Gymshark', 'lululemon', 'Alo Yoga', 'Athleta', 'Fabletics', 'Vuori',
           'Sweaty Betty', 'Old Navy', 'Aerie', 'Spanx', 'SKIMS', 'Lorna Jane',
           'Beyond Yoga', 'Outdoor Voices', 'Varley', 'Calzedonia', 'Oysho',
           'Under Armour Women', 'Nike Women', 'Decathlon'],
 'mid':   ['NVGTN', 'Alphalete', 'Oner Active', 'Buffbunny', 'CRZ Yoga', 'Halara',
           'Girlfriend Collective', 'POPFLEX', 'Echt Apparel', 'Ryderwear', 'LSKD',
           'Bombshell Sportswear', 'Set Active', 'Vitality Apparel', 'TALA',
           'Splits59', 'Carbon38', 'Year of Ours', 'Nimble Activewear', 'Vuori Women',
           'Baleaf', 'Yvette Sport', 'Sunzel', 'ODODOS', 'Colorfulkoala', 'AUROLA'],
 'small': ['Pumiey', 'Fanka', 'Mooslover', 'YEOREO', 'BARA Sportswear', 'FIERCEPULSE',
           'Cellumove', 'Zasuwa', 'Contur', 'Peachista', 'Snoga Athletics',
           'Preggo Leggings', 'BLANQI', 'Waterlust', 'Sand Cloud', 'Gym Deity',
           'Elastura', 'AYBL', 'STRONGER', 'ICANIWILL', 'Muscle Nation', 'Berlook',
           'Heroine Sport', 'Yogalicious', 'GORNATION', 'Paragon Fitwear',
           'Thrivin Gymwear', 'Luveon', 'BoomBooty', 'Frilla'],
}


def log(obj):
    with open(LEDGER, 'a', encoding='utf-8') as f:
        f.write(json.dumps(obj, ensure_ascii=False) + '\n')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--limit', type=int, default=1, help='brands returned per name (1 credit each)')
    a = ap.parse_args()
    key = os.environ.get('FOREPLAY_API_KEY')
    if not key:
        raise SystemExit('FOREPLAY_API_KEY not in environment.')
    out = {}
    if os.path.exists(OUT):
        with open(OUT, encoding='utf-8') as f:
            out = json.load(f)
    spent = 0
    remaining = None
    for tier, names in ROSTER.items():
        for name in names:
            if name in out:
                continue
            q = urllib.parse.quote(name)
            url = 'https://public.api.foreplay.co/api/discovery/brands?query=%s&limit=%d' % (q, a.limit)
            try:
                req = urllib.request.Request(url, headers={'Authorization': key})
                with urllib.request.urlopen(req, timeout=45) as resp:
                    d = json.load(resp)
                    remaining = resp.headers.get('X-Credits-Remaining')
            except urllib.error.HTTPError as e:
                print('fail', name, e.code)
                if e.code in (401, 402, 403):
                    print('blocked access/credits; stopping')
                    break
                continue
            except Exception as e:
                print('err', name, type(e).__name__)
                continue
            rows = d.get('data') or []
            spent += len(rows)
            if not rows:
                out[name] = {'tier': tier, 'resolved': False}
                print('%-24s -> no match' % name)
                continue
            b = rows[0]
            out[name] = {'tier': tier, 'resolved': True, 'id': b.get('id'),
                         'matched_name': b.get('name'), 'category': b.get('category'),
                         'websites': b.get('websites'), 'url': b.get('url'),
                         'niches': b.get('niches')}
            print('%-24s -> %-26s %s' % (name, str(b.get('name'))[:26], b.get('id')))
            time.sleep(0.25)
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    log({'at': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'action': 'brand-resolve',
         'endpoint': '/api/discovery/brands', 'names_queried': len(out),
         'brands_returned': spent, 'credits_remaining': remaining,
         'gap': 'Keyword ad discovery proved to ignore the query term, so brand ids were resolved '
                'by name to enable precise brand-scoped ad requests across small, mid and large tiers.'})
    ok = sum(1 for v in out.values() if v.get('resolved'))
    print('resolved %d/%d names; brands returned (credits) %d; remaining %s' % (ok, len(out), spent, remaining))


if __name__ == '__main__':
    import urllib.parse
    main()
