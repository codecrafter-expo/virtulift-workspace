"""Authoritative census of CURRENT Halara leggings offers.
Pulls live collection slugs, fetches each PDP, records activity.label + price + linePrice.
No stale candidate lists, no shared temp files."""
import json, re, time, collections
from concurrent.futures import ThreadPoolExecutor
import requests
import halara_common as hc

UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36')
H = {'User-Agent': UA, 'Accept': 'text/html'}
HJ = {'User-Agent': UA, 'Accept': 'application/json',
      'Referer': 'https://www.halara.com/collections/leggings'}


def slugs(pages=60):
    out = []
    for pg in range(1, pages + 1):
        u = ('https://api-proxy.halara.com/mall-goods-rest/api/v1/product-list?'
             'handleName=leggings&isCmsList=true&searchKey=leggings&pageNum=%d'
             '&pageSize=20&style=collection&listId=grab' % pg)
        try:
            d = requests.get(u, headers=HJ, timeout=25).json()
        except Exception:
            break
        dd = d.get('data') or {}
        items = dd.get('data') or []
        if not items:
            break
        out += [it.get('searchKey') for it in items if it.get('searchKey')]
        uniq = len(dict.fromkeys(out))
        print('  page %-3d  +%-3d  unique=%-4d  (collection count=%s)' % (pg, len(items), uniq, dd.get('count')))
        if not dd.get('hasNext'):
            break
        time.sleep(0.3)
    return list(dict.fromkeys(out))


def money(v):
    if v in (None, ''):
        return None
    try:
        return round(float(str(v).replace('$', '').strip()), 2)
    except Exception:
        return None


def fetch(slug):
    for attempt in range(3):
        try:
            r = requests.get('https://www.halara.com/products/' + requests.utils.quote(slug),
                             headers=H, timeout=30)
            m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', r.text, re.S)
            if not m:
                time.sleep(1.2); continue
            info = json.loads(m.group(1))['props']['pageProps']['dataResult']['props']['reqGoodsBasicInfo']
            lbl = ((info.get('activity') or {}) or {}).get('label') or 'NONE'
            return {'slug': slug, 'label': str(lbl).strip(),
                    'price': money(info.get('price')),
                    'line': money(info.get('linePrice')),
                    'title': (info.get('title') or '')[:70]}
        except Exception:
            time.sleep(1.2)
    return None


def main():
    sl = slugs()
    print('live leggings slugs:', len(sl))
    rows = []
    with ThreadPoolExecutor(max_workers=8) as ex:
        for i, r in enumerate(ex.map(fetch, sl), 1):
            if r and r['price']:
                rows.append(r)
            if i % 50 == 0:
                print('  fetched %d/%d (ok=%d)' % (i, len(sl), len(rows)))
    hc.write_json(hc.OUTPUT.parent / 'cache' / 'live_offer_census.json', rows)
    print('parsed PDPs:', len(rows))
    print()
    by = collections.defaultdict(list)
    for r in rows:
        by[r['label']].append(r)
    print('%-42s %5s %7s %9s %10s' % ('LIVE OFFER', 'n', '%w/CA', 'modalPrice', 'modalLine'))
    spec = {}
    for lbl, v in sorted(by.items(), key=lambda kv: -len(kv[1])):
        prs = collections.Counter(x['price'] for x in v)
        lns = collections.Counter(x['line'] for x in v if x['line'])
        nca = sum(1 for x in v if x['line'])
        mp = prs.most_common(1)[0][0]
        # compare-at only if the MAJORITY of this offer's PDPs show one
        ml = lns.most_common(1)[0][0] if (lns and nca * 2 > len(v)) else None
        spec[lbl] = {'n': len(v), 'pct_ca': round(100 * nca / len(v)),
                     'price': mp, 'compare_at': ml,
                     'price_dist': dict(prs.most_common(5)),
                     'line_dist': dict(lns.most_common(5))}
        print('%-42s %5d %6d%% %9.2f %10s' % (lbl[:42], len(v), spec[lbl]['pct_ca'], mp,
                                              ('%.2f' % ml) if ml else 'NONE'))
    hc.write_json(hc.OUTPUT.parent / 'cache' / 'live_offer_spec.json', spec)


if __name__ == '__main__':
    main()
