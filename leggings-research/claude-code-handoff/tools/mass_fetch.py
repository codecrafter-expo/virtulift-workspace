#!/usr/bin/env python
"""Fetch ads for every brand in the discovery pool, across three API keys.

Design notes:
  * /api/brand/getAdsByBrandId is the only precise endpoint - the ads discovery
    endpoint silently drops its `query` term, so keyword search is never used.
  * order=longest_running puts each brand's most-proven creative first, which is
    the brief's evidence proxy.
  * 1 credit per ad returned; empty responses are free. Keys rotate and the run
    stops at --floor so a reserve always survives.
  * Resumable: every brand's outcome is recorded in fetch-state.json and skipped
    on re-run. Raw responses are kept per request signature.
"""
import os, sys, json, time, hashlib, urllib.request, urllib.error, urllib.parse, argparse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import library  # noqa: E402

ROOT = library.ROOT
COORD = os.path.join(str(ROOT), 'work', 'coordinator')
STATE = os.path.join(COORD, 'fetch-state.json')
POOL = os.path.join(COORD, 'brand-pool.json')

SKIP_CATEGORY_WORDS = (
    'politic', 'non profit', 'nonprofit', 'church', 'religio', 'news', 'media/news',
    'government', 'school', 'university', 'hospital', 'bank', 'insurance',
)


def plausible(b):
    """Light pre-filter for WHICH BRANDS TO PAY FOR. Never used to judge a
    creative - every fetched ad is still reviewed on its pixels."""
    name = (b.get('name') or '').casefold()
    cat = (b.get('category') or '').casefold()
    if any(w in cat for w in SKIP_CATEGORY_WORDS):
        return False
    if b.get('found_via') and any(str(s).startswith('curated:') for s in b['found_via']):
        return True
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--limit', type=int, default=40)
    ap.add_argument('--floor', type=int, default=1500)
    ap.add_argument('--max-brands', type=int, default=100000)
    ap.add_argument('--formats', default='image',
                    help='comma-separated display_format values to request per brand')
    ap.add_argument('--state', default='fetch-state.json')
    a = ap.parse_args()
    keys = [os.environ.get(n) for n in ('FOREPLAY_API_KEY', 'FOREPLAY_API_KEY_2', 'FOREPLAY_API_KEY_3')]
    keys = [k for k in keys if k]
    if not keys:
        raise SystemExit('no FOREPLAY_API_KEY* in environment')
    state_path = os.path.join(COORD, a.state)
    pool = json.load(open(POOL, encoding='utf-8'))
    state = json.load(open(state_path, encoding='utf-8')) if os.path.exists(state_path) else {}
    os.makedirs(COORD, exist_ok=True)

    order = [b for b in pool.values() if plausible(b)]
    order.sort(key=lambda b: (0 if any(str(s).startswith('curated:') for s in (b.get('found_via') or [])) else 1,
                              (b.get('name') or '').casefold()))
    todo = [b for b in order if b['id'] not in state][:a.max_brands]
    print('pool %d | plausible %d | already done %d | to fetch %d'
          % (len(pool), len(order), len(state), len(todo)), flush=True)

    ki = 0
    remaining = {}
    total_ads = 0
    for n, b in enumerate(todo, 1):
        params = {'brand_ids': b['id'],
                  'display_format': [f.strip() for f in a.formats.split(',') if f.strip()],
                  'order': 'longest_running', 'limit': a.limit}
        sig = hashlib.sha256(json.dumps(['/api/brand/getAdsByBrandId', params],
                                        sort_keys=True, separators=(',', ':')).encode()).hexdigest()
        cached = ROOT / 'raw/api' / ('%s.json' % sig)
        if cached.exists():
            state[b['id']] = {'name': b.get('name'), 'ads': 'cache-hit', 'sig': sig}
            continue
        url = ('https://public.api.foreplay.co/api/brand/getAdsByBrandId?'
               + urllib.parse.urlencode(params, doseq=True))
        got = None
        for _ in range(len(keys)):
            key = keys[ki % len(keys)]
            try:
                r = urllib.request.Request(url, headers={'Authorization': key})
                with urllib.request.urlopen(r, timeout=90) as resp:
                    data = json.load(resp)
                    rem = resp.headers.get('X-Credits-Remaining')
                remaining[ki % len(keys)] = rem
                got = data
                break
            except urllib.error.HTTPError as e:
                if e.code in (401, 402, 403):
                    remaining[ki % len(keys)] = 0
                    ki += 1
                    continue
                print('  HTTP %d %s' % (e.code, b.get('name')), flush=True)
                break
            except Exception as e:
                print('  %s %s' % (type(e).__name__, b.get('name')), flush=True)
                break
        if got is None:
            state[b['id']] = {'name': b.get('name'), 'ads': 'error'}
            ki += 1
            continue
        library.write(cached, got)
        nads = len(got.get('data') or [])
        total_ads += nads
        state[b['id']] = {'name': b.get('name'), 'ads': nads, 'sig': sig}
        if n % 10 == 0 or nads:
            print('%4d/%d %-32s +%-3d total=%d rem=%s'
                  % (n, len(todo), (b.get('name') or '')[:32], nads, total_ads, remaining), flush=True)
        if n % 25 == 0:
            json.dump(state, open(state_path, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
        vals = [int(v) for v in remaining.values() if str(v).isdigit()]
        if vals and sum(vals) < a.floor:
            print('!! credit floor %d reached (sum=%d); stopping' % (a.floor, sum(vals)), flush=True)
            break
        ki += 1
        time.sleep(0.1)

    json.dump(state, open(state_path, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    with open(os.path.join(str(ROOT), 'search-log.jsonl'), 'a', encoding='utf-8') as f:
        f.write(json.dumps({'at': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                            'action': 'mass-brand-fetch', 'endpoint': '/api/brand/getAdsByBrandId',
                            'brands_attempted': len(todo), 'ads_returned': total_ads,
                            'limit_per_brand': a.limit, 'display_formats': a.formats, 'credits_remaining_per_key': remaining,
                            'gap': 'Seeking up to 30 references for each of the 20 lesson formats '
                                   'across as many distinct leggings advertisers as the credits allow.'}) + '\n')
    print('DONE brands=%d ads=%d remaining=%s' % (len(todo), total_ads, remaining))


if __name__ == '__main__':
    main()
