#!/usr/bin/env python
"""Coordinator-only, budgeted brand gap-fill.

Discovery-by-keyword was calibrated and proved useless on this endpoint: the
`query` term is silently dropped (the echoed `filters` never contain it), so a
text search just returns whatever matches the structural filters. Brand-targeted
requests are therefore the only precise way to spend credits.

Safety:
  * reads the key from the environment only, never from an argument;
  * one request at a time, reusing library.py's writer lock and request cache;
  * every request carries an explicit --gap string in the ledger;
  * stops immediately if credits fall below --floor or on any error, with no
    automatic retry of a billable call.
"""
import os, sys, json, time, types, argparse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import library  # noqa: E402

ROOT = library.ROOT


def run(brand, bids, limit, gap, floor, state):
    params = {'brand_ids': ','.join(bids), 'display_format': 'image',
              'order': 'longest_running', 'limit': limit}
    args = types.SimpleNamespace(endpoint='brand', params=json.dumps(params, sort_keys=True),
                                 gap=gap, refresh=False)
    import io, contextlib
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            library.fetch(args)
    except SystemExit as e:
        print('  SKIP %-26s %s' % (brand, e))
        return True
    except Exception as e:
        print('  STOP %-26s %s: %s' % (brand, type(e).__name__, e))
        state['stop'] = True
        return False
    out = buf.getvalue().strip()
    if out.startswith('Cache hit'):
        print('  cache %-26s %s' % (brand, out))
        return True
    try:
        res = json.loads(out)
    except Exception:
        print('  ?     %-26s %s' % (brand, out[:160]))
        return True
    rem = res.get('credits_remaining')
    got = (res.get('metadata') or {}).get('count')
    state['last_remaining'] = rem
    print('  ok    %-26s returned=%-4s library=%-6s credits_left=%s'
          % (brand, got, res.get('library_count'), rem))
    if rem is not None and str(rem).isdigit() and int(rem) < floor:
        print('  !! credit floor %d reached; stopping.' % floor)
        state['stop'] = True
        return False
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--limit', type=int, default=40)
    ap.add_argument('--floor', type=int, default=7000)
    ap.add_argument('--only', help='comma-separated brand names')
    a = ap.parse_args()
    if not os.environ.get('FOREPLAY_API_KEY'):
        raise SystemExit('FOREPLAY_API_KEY not in environment.')
    with open(os.path.join(ROOT, 'work', 'coordinator', 'target-brand-ids.json'), encoding='utf-8') as f:
        targets = json.load(f)
    if a.only:
        want = set(x.strip() for x in a.only.split(','))
        targets = {k: v for k, v in targets.items() if k in want}
    # Joan shares Fanka's brand id; skip it so we do not pay twice for one page.
    targets.pop('Joan', None)
    gap = ('Cache-only review found this brand too thin to show a format matrix, and format 13 '
           '(aggregate social proof) is the binding gap across the whole library. Discovery '
           'keyword search was calibrated and proved to ignore the query term, so this is a '
           'brand-scoped request for the longest-running image creative on this advertiser page.')
    state = {'stop': False, 'last_remaining': None}
    order = sorted(targets.items())
    print('brands to fill:', len(order), 'limit', a.limit, 'floor', a.floor)
    for brand, bids in order:
        if state['stop']:
            print('halted before', brand)
            break
        run(brand, bids, a.limit, gap, a.floor, state)
        time.sleep(0.4)
    print('done. credits_remaining:', state['last_remaining'])


if __name__ == '__main__':
    main()
