# -*- coding: utf-8 -*-
"""Re-extract each product's REAL Halara offer from the cached PDP payloads.

halara_next.normalise() only kept `goods.activity`, which is populated for a minority of SPUs.
Halara also hangs an `activity` off each colour's sizeGroup entries, and that is where the offer
actually lives for most products. Walk the whole goods payload and take the most common label.

  python bsc_offers.py extract    # rebuild _bsc_offers.json from halara_cache (no network)
  python bsc_offers.py plan       # show the mapping to store collections
  python bsc_offers.py apply      # write offer metafields + collection membership
"""
from __future__ import annotations

import json
import pathlib
import re
import sys
from collections import Counter, defaultdict

CACHE = pathlib.Path('halara_cache')
OUT = pathlib.Path('_bsc_offers.json')
OPEN_TAG = b'<script id="__NEXT_DATA__"'

# Halara label -> the store collection that already carries that offer
COLLECTION_FOR = {
    'Buy 2, Get 1 Free': 'buy-2-get-1-free',
    'Buy 2 For $59, 4 For $118': 'buy-2-for-59',
    'Buy 2 For $69 ,4 For $138': 'buy-2-for-69',
    'Buy 2 For $69, 4 For $138': 'buy-2-for-69',
    'Buy 2, 10% Off | Buy 3, 20% Off': 'buy-2-10-off-buy-3-20-off',
    'Buy 3 For $59': 'buy-3-for-59',
    'Buy 3 for $99': 'buy-3-for-99',
    'Buy 1, Get 1 Free': 'buy-1-get-1-free',
    'Buy 2, Get 32% OFF': 'buy-2-get-32-off',
}


def props_of(path: pathlib.Path):
    b = path.read_bytes()
    i = b.find(OPEN_TAG)
    if i < 0:
        return None
    st = b.find(b'>', i) + 1
    en = b.find(b'</script>', st)
    if st <= 0 or en < 0:
        return None
    try:
        j = json.loads(b[st:en].decode('utf-8', 'replace'))
    finally:
        del b
    return j.get('props', {}).get('pageProps', {}).get('dataResult', {}).get('props')


def labels_in(node, acc):
    """Every activity label anywhere in the payload, with how often it appears."""
    if isinstance(node, dict):
        if 'label' in node and ('activityId' in node or 'type' in node):
            lab = node.get('label')
            if isinstance(lab, str) and lab.strip():
                acc[lab.strip()] += 1
        for k, v in node.items():
            if k == 'activity' and isinstance(v, dict):
                lab = v.get('label')
                if isinstance(lab, str) and lab.strip():
                    acc[lab.strip()] += 3          # an explicit activity block outranks a stray label
            labels_in(v, acc)
    elif isinstance(node, list):
        for v in node[:400]:
            labels_in(v, acc)
    return acc


def cmd_extract(argv):
    src = json.loads(pathlib.Path('_bsc_halara.json').read_text(encoding='utf-8'))
    out = {}
    for slug in src:
        safe = re.sub(r'[^A-Za-z0-9._-]', '_', slug)[:150]
        p = CACHE / (safe + '.html')
        if not p.exists():
            out[slug] = {'label': None, 'why': 'no cache'}
            continue
        pr = props_of(p)
        if not pr:
            out[slug] = {'label': None, 'why': 'no props'}
            continue
        acc = labels_in(pr.get('reqGoodsBasicInfo') or {}, Counter())
        lab = acc.most_common(1)[0][0] if acc else None
        out[slug] = {'label': lab, 'counts': dict(acc.most_common(5)),
                     'collection': COLLECTION_FOR.get(lab or '')}
        del pr
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding='utf-8')
    got = sum(1 for v in out.values() if v['label'])
    print('offers extracted: %d/%d' % (got, len(out)))
    print()
    c = Counter(v['label'] for v in out.values())
    for lab, n in c.most_common():
        print('   %-36s %2d   -> %s' % (str(lab)[:34], n, COLLECTION_FOR.get(lab or '', 'NO MAPPING')))


def cmd_plan(argv):
    data = json.loads(OUT.read_text(encoding='utf-8'))
    missing = [s for s, v in data.items() if not v.get('label')]
    unmapped = sorted({v['label'] for v in data.values() if v.get('label') and not v.get('collection')})
    print('products with an offer : %d/%d' % (len(data) - len(missing), len(data)))
    print('unmapped labels        :', unmapped or 'none')
    if missing:
        print('no offer found for     :')
        for s in missing[:12]:
            print('   ', s[:70])


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'extract'
    {'extract': cmd_extract, 'plan': cmd_plan}[cmd](sys.argv[2:])
