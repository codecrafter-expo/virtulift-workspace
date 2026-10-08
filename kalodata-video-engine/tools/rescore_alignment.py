"""
rescore_alignment.py - second-pass product fit, using what the video SAYS, not just its caption.

align_and_shortlist.py can only read the TikTok description, which is often three hashtags and an
emoji. That let wide-leg waffle pants, 7-inch shorts and flare jeans through as "unknown" - they
are Halara bestsellers, they clear $50k, and they are the wrong garment for a legging PDP.

detect.py has already transcribed every clip. The transcript names the product out loud
("$25 Halara waffle pants", "these shorts"), so re-scoring against it is free and catches what the
caption could not. Verdicts:

  leggings      positive evidence, no contradiction      -> use
  off_product   names a different garment                -> drop from the shortlist
  unclear       nothing decisive either way              -> keep, but marked for a human glance

Writes data/shortlist.json in place (with product_fit + fit_evidence) and a demoted list.

  python tools/rescore_alignment.py
"""
import json
import os
import re
import collections

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Garments that are NOT a legging. Ordered longest-first so "yoga pants" wins over "pants".
OFF_PRODUCT = [
    'waffle pant', 'wide leg pant', 'wide-leg pant', 'parachute pant', 'cargo pant',
    'dress pant', 'trouser', 'sweatpant', 'joggers', 'jogger', 'palazzo',
    'flare jean', 'jean', 'denim', 'skort', 'skirt', 'dress', 'romper', 'jumpsuit',
    'short', 'bodysuit', 'swimsuit', 'bikini', 'tankini', 'hoodie', 'sweater',
    'cardigan', 'jacket', 'coat', 'blazer', 'tank top', 'sports bra', 'bra top',
]
# Words that re-assert it IS a legging even if an off word appeared in passing.
ON_PRODUCT = [
    'legging', 'leggins', 'tights', 'yoga pant', 'compression pant',
    'tummy control', 'squat proof', 'squat-proof', 'scrunch', 'high waisted legging',
]
# "shorts" inside these is talking about something else, not the garment being sold.
OFF_EXCEPTIONS = ['short sleeve', 'short girl', 'shorter', 'short hair', 'in short', 'short on']


def evidence(text):
    t = ' ' + re.sub(r'\s+', ' ', (text or '').lower()) + ' '
    for ex in OFF_EXCEPTIONS:
        t = t.replace(ex, ' ')
    on = [w for w in ON_PRODUCT if w in t]
    off = [w for w in OFF_PRODUCT if re.search(r'\b' + re.escape(w), t)]
    return on, off


def verdict(on, off):
    if on and not off:
        return 'leggings'
    if off and not on:
        return 'off_product'
    if on and off:
        # both present: trust the legging words, these clips usually compare a legging to a top
        return 'leggings'
    return 'unclear'


def main():
    sl_path = os.path.join(HERE, 'data', 'shortlist.json')
    rows = json.load(open(sl_path, encoding='utf-8'))
    det_dir = os.path.join(HERE, 'data', 'detections')

    counts = collections.Counter()
    demoted = []
    for r in rows:
        f = os.path.join(det_dir, r['video_id'] + '.json')
        tr = ''
        if os.path.exists(f):
            try:
                d = json.load(open(f, encoding='utf-8'))
                tr = d.get('transcript') or ''
            except Exception:
                pass
        blob = (r.get('description') or '') + ' . ' + tr
        on, off = evidence(blob)
        v = verdict(on, off) if tr else 'unclear'
        r['product_fit'] = v
        r['fit_evidence'] = {'on': on[:5], 'off': off[:5], 'had_transcript': bool(tr)}
        counts[v] += 1
        if v == 'off_product':
            demoted.append({'rank': r.get('shortlist_rank'), 'video_id': r['video_id'],
                            'gmv_365d': r.get('gmv_365d'), 'off': off[:4],
                            'description': (r.get('description') or '')[:90]})

    json.dump(rows, open(sl_path, 'w', encoding='utf-8'), indent=1)
    json.dump(demoted, open(os.path.join(HERE, 'data', 'off_product.json'), 'w',
                            encoding='utf-8'), indent=1)
    print('product fit:', dict(counts))
    print('wrote data/off_product.json (%d clips that sell a different garment)' % len(demoted))
    for d in demoted[:10]:
        print('  #%-4s %-10s %s' % (d['rank'], ','.join(d['off']), d['description'][:60]))


if __name__ == '__main__':
    main()
