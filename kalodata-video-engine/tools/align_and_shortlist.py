"""
align_and_shortlist.py - score each >=$50k video for fit against a landing page, emit the top-N shortlist.

The landing page spec lives in data/landing_page.json (built by tools/read_landing_page.py).
Scoring is deterministic and explainable - every video carries the terms that earned its score,
so a human can audit why a video made the cut.

  python tools/align_and_shortlist.py --limit 250
"""
import argparse, json, os, re, collections

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Terms that say "this video sells the same KIND of product as the landing page".
POSITIVE = {
    'legging': 6, 'leggins': 6, 'leggings': 6, 'tights': 4,
    'so cinched': 6, 'cinch': 4, 'bbl': 4, 'snatch': 3, 'sculpt': 4, 'shaping': 4,
    'tummy': 5, 'tummy control': 6, 'compression': 5, 'high waist': 4, 'highwaist': 4,
    'high-rise': 4, 'high rise': 4, 'scrunch': 5, 'crossover': 4, 'flare': 3,
    'squat': 4, 'seamless': 3, 'buttery': 3, 'butter': 2, 'pocket': 3,
    'activewear': 4, 'gym': 3, 'workout': 3, 'yoga': 3, 'athleisure': 3,
    'booty': 3, 'butt': 2, 'thigh': 2, 'lulu': 3, 'dupe': 3, 'align': 2,
    'active in halara': 3, 'halaraleggings': 6,
}
# Terms that say "different product category" - a dress/jean/top video cannot brief a legging PDP.
NEGATIVE = {
    'dress': -6, 'jean': -5, 'denim': -5, 'skirt': -4, 'swimsuit': -5, 'bikini': -5,
    'jacket': -4, 'coat': -4, 'sweater': -4, 'hoodie': -3, 'pajama': -4, 'pyjama': -4,
    'shoe': -4, 'sneaker': -4, 'boot': -4, 'bag': -4, 'purse': -4, 'jumpsuit': -3,
    'romper': -3, 'skort': -2, 'shorts': -2, 'bra': -1, 'top': -1,
}


def score(desc):
    d = (desc or '').lower()
    hits, pts = [], 0
    for term, w in POSITIVE.items():
        if term in d:
            pts += w; hits.append('+' + term)
    for term, w in NEGATIVE.items():
        if re.search(r'\b' + re.escape(term), d):
            pts += w; hits.append(term)
    return pts, hits


def band(pts):
    if pts >= 6:
        return 'aligned'
    if pts >= 1:
        return 'likely'
    if pts <= -4:
        return 'off_category'
    return 'unknown'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--pool', default=os.path.join(HERE, 'data', 'halara_365d_over50k.json'))
    ap.add_argument('--limit', type=int, default=250)
    ap.add_argument('--min-gmv', type=int, default=50000)
    a = ap.parse_args()

    pool = json.load(open(a.pool, encoding='utf-8'))
    rows = []
    for r in pool:
        if r['gmv_365d'] < a.min_gmv:
            continue
        if r.get('content_type') != 'video':      # photo carousels have no video stream to edit
            continue
        pts, hits = score(r.get('description'))
        r = dict(r); r['align_score'] = pts; r['align_terms'] = ' '.join(hits); r['align_band'] = band(pts)
        rows.append(r)

    # Rank by GMV inside band priority: proven-aligned first, then likely, then unknown.
    order = {'aligned': 0, 'likely': 1, 'unknown': 2, 'off_category': 3}
    rows.sort(key=lambda r: (order[r['align_band']], -r['gmv_365d']))
    short = [r for r in rows if r['align_band'] != 'off_category'][:a.limit]
    for i, r in enumerate(short, 1):
        r['shortlist_rank'] = i

    json.dump(short, open(os.path.join(HERE, 'data', 'shortlist.json'), 'w', encoding='utf-8'), indent=1)
    json.dump(rows, open(os.path.join(HERE, 'data', 'scored_pool.json'), 'w', encoding='utf-8'), indent=1)

    c = collections.Counter(r['align_band'] for r in rows)
    print('scored pool :', len(rows), dict(c))
    print('shortlist   :', len(short))
    print('GMV range   : $%s .. $%s' % (max(r['gmv_365d'] for r in short), min(r['gmv_365d'] for r in short)))
    print('bands in shortlist:', dict(collections.Counter(r['align_band'] for r in short)))
    print()
    for r in short[:6]:
        print('  %3d %-18s $%-9s %-8s %s' % (r['shortlist_rank'], r['creator_handle'], r['gmv_raw'],
                                             r['align_band'], r['align_terms'][:60]))


if __name__ == '__main__':
    main()
