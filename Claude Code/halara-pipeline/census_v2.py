"""Complete census of Halara leggings via the COLLECTION LIST API.
The list payload carries price, linePrice (compare-at), the SALE badge and the
per-color activity label -- so all 436 products are covered in ~22 requests
instead of 436 rate-limited PDP fetches."""
import json, time, collections
import requests
import halara_common as hc

H = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/124.0',
     'Accept': 'application/json',
     'Referer': 'https://www.halara.com/collections/leggings'}
URL = ('https://api-proxy.halara.com/mall-goods-rest/api/v1/product-list?'
       'handleName=leggings&isCmsList=true&searchKey=leggings&pageNum=%d'
       '&pageSize=20&style=collection&listId=grab')


def money(v):
    if v in (None, ''):
        return None
    try:
        return round(float(str(v).replace('$', '').replace(',', '').strip()), 2)
    except Exception:
        return None


def main():
    rows, seen = [], set()
    for pg in range(1, 60):
        try:
            d = requests.get(URL % pg, headers=H, timeout=30).json()
        except Exception as e:
            print('page %d ERR %s' % (pg, str(e)[:60])); break
        dd = d.get('data') or {}
        items = dd.get('data') or []
        if not items:
            break
        for it in items:
            sk = it.get('searchKey')
            if not sk or sk in seen:
                continue
            seen.add(sk)
            labs = [((c.get('activity') or {}) or {}).get('activityLabel')
                    for c in (it.get('colors') or [])]
            labs = [str(x).strip() for x in labs if x]
            offer = collections.Counter(labs).most_common(1)[0][0] if labs else 'NONE'
            rows.append({
                'slug': sk, 'title': (it.get('title') or '')[:80],
                'price': money(it.get('basePrice') or it.get('price')),
                'line': money(it.get('baseLinePrice') or it.get('linePrice')),
                'offer': offer,
                'offers_all': sorted(set(labs)),
                'badge': ((it.get('spuCoverConfig') or {}) or {}).get('title') or '',
                'min': money(it.get('spuMinPrice')), 'max': money(it.get('spuMaxPrice')),
            })
        print('  page %-3d unique=%-4d / count=%s' % (pg, len(rows), dd.get('count')))
        if not dd.get('hasNext'):
            break
        time.sleep(0.3)

    rows = [r for r in rows if r['price']]
    hc.write_json(hc.OUTPUT.parent / 'cache' / 'census_v2.json', rows)
    print('\nPRODUCTS CAPTURED:', len(rows))
    nca = sum(1 for r in rows if r['line'] and r['line'] > r['price'])
    print('with compare-at: %d (%d%%)' % (nca, round(100 * nca / len(rows))))
    print('SALE badge     : %d' % sum(1 for r in rows if r['badge']))

    print('\n=== PRICE POINTS (all) ===')
    for p, n in sorted(collections.Counter(r['price'] for r in rows).items()):
        print('   $%-8.2f %d' % (p, n))

    print('\n=== OFFER x COMPARE-AT ===')
    by = collections.defaultdict(lambda: {'w': [], 'o': []})
    for r in rows:
        (by[r['offer']]['w'] if (r['line'] and r['line'] > r['price']) else by[r['offer']]['o']).append(r)
    spec = {}
    print('%-36s %5s %6s %6s  %-26s %s' % ('OFFER', 'n', 'w/CA', 'no CA', 'top WITH (price/CA)', 'top WITHOUT'))
    for lbl, d in sorted(by.items(), key=lambda kv: -(len(kv[1]['w']) + len(kv[1]['o']))):
        w = collections.Counter((x['price'], x['line']) for x in d['w'])
        o = collections.Counter(x['price'] for x in d['o'])
        spec[lbl] = {
            'n': len(d['w']) + len(d['o']), 'n_with': len(d['w']), 'n_without': len(d['o']),
            'with': [{'price': p, 'compare_at': c, 'n': n} for (p, c), n in w.most_common(5)],
            'without': [{'price': p, 'n': n} for p, n in o.most_common(5)],
        }
        ws = ' · '.join('$%s/$%s x%d' % (p, c, n) for (p, c), n in w.most_common(2)) or '—'
        os_ = ' · '.join('$%s x%d' % (p, n) for p, n in o.most_common(2)) or '—'
        print('%-36s %5d %6d %6d  %-26s %s' % (lbl[:36], spec[lbl]['n'], len(d['w']), len(d['o']), ws[:26], os_[:24]))
    hc.write_json(hc.OUTPUT.parent / 'cache' / 'census_v2_spec.json', spec)


if __name__ == '__main__':
    main()
