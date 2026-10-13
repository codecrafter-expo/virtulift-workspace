#!/usr/bin/env python
"""Coordinator integration: merge worker classifications into library.json,
build the brand x format coverage matrix, and render the final local gallery.

Read-only with respect to worker folders. Writes library.json, the coverage
matrix, and FINAL_GALLERY.html. No network, no image generation.
"""
import json, os, collections, datetime, argparse, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.join(ROOT, 'work')
COORD = os.path.join(WORK, 'coordinator')

FORMATS = {
    '01': 'Features / benefits', '02': 'Benefits (Notes)', '03': 'Ingredients',
    '04': 'VIP list', '05': 'Product focused - styled hero',
    '06': 'Product focus - simple carousel', '07': 'Product drop', '08': 'Lifestyle',
    '09': 'PR / review', '10': 'Review / testimonial', '11': 'Samples / trial / welcome kit',
    '12': 'Google screenshot', '13': 'Social proof', '14': 'Combination',
    '15': '#1 best seller', '16': 'Product comparison', '17': 'Press / magazine',
    '18': 'Bundles', '19': 'Special offer', '20': 'Gift', '21': 'Founder story',
    '22': 'Viral-style UGC', '23': 'Problem / solution', '24': 'Value-based education',
    '25': 'Before & after', '26': 'Product demos', '27': 'Still interested? / reminder',
    '28': 'Urgency',
}


def load_json(p, default=None):
    if not os.path.exists(p):
        return default
    with open(p, encoding='utf-8') as f:
        return json.load(f)


# Reviewers wrote brand_verified free-hand, so the same advertiser arrives as
# "YEOREO", "Yeoreo" and "Ionix Labs (getionix.com)". Canonicalise before any
# brand is counted, or the unique-brand total silently inflates.
_ALIAS = {
    'ionix labs': 'Ionix Labs', 'stronger': 'STRONGER', 'stronger label': 'STRONGER',
    'yeoreo': 'YEOREO', 'fierce pulse': 'FIERCEPULSE', 'fiercepulse': 'FIERCEPULSE',
    'bara sportswear': 'BARA Sportswear', 'bara': 'BARA Sportswear',
    'cellumove fitwear': 'Cellumove', 'cellumove': 'Cellumove',
    'joan': 'Fanka', 'fanka': 'Fanka', 'dog and country': 'Dog and Country',
    'muscle nation': 'Muscle Nation', 'litb her lifestyle': 'LightInTheBox',
    'lightinthebox': 'LightInTheBox', 'p a c t': 'PACT', 'pact': 'PACT',
    'blanqi': 'BLANQI', 'lskd': 'LSKD', 'halara': 'Halara', 'vivacuerpo': 'VivaCuerpo',
    'sweaty betty': 'Sweaty Betty', 'gearbunch': 'GearBunch', 'ryderwear': 'Ryderwear',
    'mooslover': 'Mooslover', 'contur': 'Contur', 'sand cloud': 'Sand Cloud',
    'miss mary of sweden': 'Miss Mary of Sweden', 'luveon': 'Luveon',
    'leonie & co': 'Leonie & Co', 'preggo leggings': 'Preggo Leggings',
    'lululemon': 'lululemon', 'aybl': 'AYBL', 'figs': 'FIGS', 'oysho': 'Oysho',
}
_DROP = {'undetermined', 'unknown', 'none', 'n/a', '', None}


def canon(name):
    """Collapse free-hand brand spellings to one canonical label."""
    if not name:
        return None
    s = str(name).strip()
    # strip a trailing parenthetical qualifier: "Ionix Labs (getionix.com)"
    if '(' in s and s.endswith(')'):
        s = s[:s.index('(')].strip()
    key = s.casefold().strip(' .')
    if key in _DROP:
        return None
    return _ALIAS.get(key, s)


def collect():
    """Gather every worker + coordinator classification keyed by unit code."""
    entries, rejections = {}, {}
    sources = []
    lanes = [os.path.join(WORK, 'agent-%s' % a) for a in ['A', 'B', 'C']]
    lanes += [os.path.join(WORK, 'wave2', a) for a in ['A', 'B', 'C', 'D', 'E']]
    lanes += [os.path.join(WORK, 'wave3', a) for a in list('ABCDEFGHIJKLMNOPQRSTUVWXYZ')]
    lanes += [os.path.join(WORK, 'wave3', 'S%03d' % i) for i in range(1, 251)]
    for lane in lanes:
        pref = 'wave2-' if os.sep + 'wave2' + os.sep in lane else ('wave3-' if os.sep + 'wave3' + os.sep in lane else '')
        agent = pref + os.path.basename(lane)
        p = os.path.join(lane, 'classifications.json')
        d = load_json(p)
        if not d:
            continue
        sources.append(agent)
        for e in d.get('entries', []):
            e['reviewer'] = e.get('reviewer') or agent
            entries[e['code']] = e
        for r in d.get('rejections', []):
            r['reviewer'] = r.get('reviewer') or agent
            rejections[r['code']] = r
    d = load_json(os.path.join(COORD, 'classifications.json'))
    if d:
        sources.append('coordinator')
        for e in d.get('entries', []):
            e['reviewer'] = e.get('reviewer', 'coordinator')
            entries[e['code']] = e
        for r in d.get('rejections', []):
            r['reviewer'] = 'coordinator'
            rejections[r['code']] = r
    ov = load_json(os.path.join(COORD, 'overrides.json'), {}) or {}
    for code, patch in ov.items():
        if code.startswith('_'):
            continue
        if code in entries:
            entries[code].update(patch)
            sources.append('coordinator-override:' + code)
    return entries, rejections, sources


def unit_map():
    idx = load_json(os.path.join(WORK, 'index.json'))
    m = {u['code']: u for u in idx['units']}
    for extra_path in [os.path.join(COORD, 'backfill-index.json'),
                       os.path.join(WORK, 'wave2', 'index.json'),
                       os.path.join(WORK, 'wave3', 'index.json')]:
        extra = load_json(extra_path, {'units': []}) or {'units': []}
        for u in extra.get('units', []):
            m[u['code']] = u
    return m


def merge(args):
    entries, rejections, sources = collect()
    units = unit_map()
    with open(os.path.join(ROOT, 'library.json'), encoding='utf-8') as f:
        L = json.load(f)
    backfill = load_json(os.path.join(COORD, 'backfill-media.json'), {})
    today = datetime.date.today().isoformat()

    for ad_id, patch in backfill.items():
        if ad_id in L and not L[ad_id].get('local_image'):
            L[ad_id].update(patch)

    applied = 0
    for code, e in entries.items():
        u = units.get(code)
        if not u:
            continue
        for ad_id in u.get('dup_ids', [u['id']]):
            rec = L.get(ad_id)
            if not rec:
                continue
            rec['leggings_relevance'] = 'leggings confirmed visually' if e.get('leggings') else 'not leggings'
            rec['classification'] = {
                'primary_format': e.get('primary_format'),
                'format_name': FORMATS.get(e.get('primary_format') or '', e.get('format_name')),
                'secondary_tags': e.get('secondary_tags', []),
                'status': 'reviewed',
                'confidence': e.get('confidence'),
                'why': e.get('why'),
                'visible_text_ocr': e.get('visible_text_ocr'),
                'brand_verified': e.get('brand_verified'),
                'brand_evidence': e.get('brand_evidence'),
                'evidence_label': e.get('evidence_label', 'longevity-based candidate'),
                'duplicate_group': u.get('dup_group'),
                'unit_code': code,
                'reviewer': e.get('reviewer'),
                'review_date': e.get('review_date', today),
                'reviewed_full_size': e.get('reviewed_full_size'),
            }
            applied += 1
    for code, r in rejections.items():
        u = units.get(code)
        if not u:
            continue
        for ad_id in u.get('dup_ids', [u['id']]):
            rec = L.get(ad_id)
            if not rec:
                continue
            rec['leggings_relevance'] = 'rejected: ' + r.get('reason', 'no reason recorded')
            rec['classification'] = {
                'primary_format': None, 'secondary_tags': [], 'status': 'reviewed-rejected',
                'why': r.get('reason'), 'unit_code': code, 'reviewer': r.get('reviewer'),
                'review_date': today,
            }
            applied += 1

    tmp = os.path.join(ROOT, 'library.json.tmp')
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(L, f, indent=1, ensure_ascii=False)
    os.replace(tmp, os.path.join(ROOT, 'library.json'))
    print(json.dumps({'sources': sources, 'entries': len(entries), 'rejections': len(rejections),
                      'records_updated': applied, 'backfilled_media': len(backfill)}))


def coverage(args):
    entries, rejections, _ = collect()
    units = unit_map()
    grid = collections.defaultdict(lambda: collections.defaultdict(list))
    brand_units = collections.Counter()
    brand_reviewed = collections.Counter()
    for code, u in units.items():
        brand = canon((entries.get(code) or {}).get('brand_verified')) or canon(u['brand'])
        if not brand:
            continue
        brand_units[brand] += 1
        if code in entries or code in rejections:
            brand_reviewed[brand] += 1
    leggings_brands = set()
    for code, e in entries.items():
        if not e.get('leggings'):
            continue
        u = units.get(code)
        brand = canon(e.get('brand_verified')) or canon((u or {}).get('brand'))
        if not brand:
            continue
        leggings_brands.add(brand)
        f = e.get('primary_format')
        if f:
            grid[brand][f].append(code)
    out = {
        'built_at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'formats': FORMATS,
        'brands_with_confirmed_leggings_creative': sorted(leggings_brands),
        'brand_count_with_confirmed_leggings_creative': len(leggings_brands),
        'matrix': {b: {f: v for f, v in sorted(d.items())} for b, d in sorted(grid.items())},
        'units_per_brand': dict(brand_units),
        'units_reviewed_per_brand': dict(brand_reviewed),
    }
    os.makedirs(COORD, exist_ok=True)
    with open(os.path.join(COORD, 'coverage-matrix.json'), 'w', encoding='utf-8') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)

    lines = ['# Brand x format coverage (visually reviewed cache only)', '',
             'Blank = not found in reviewed sample. Never read a blank as "the brand does not run this format".', '']
    cols = [f for f in sorted(FORMATS) if any(f in d for d in grid.values())]
    lines.append('| Brand | units | reviewed | ' + ' | '.join(cols) + ' |')
    lines.append('|---|---|---|' + '---|' * len(cols))
    for b in sorted(grid, key=lambda x: (-len(grid[x]), x.lower())):
        row = [b, str(brand_units.get(b, 0)), str(brand_reviewed.get(b, 0))]
        row += [str(len(grid[b].get(c, []))) if c in grid[b] else '' for c in cols]
        lines.append('| ' + ' | '.join(row) + ' |')
    lines.append('')
    lines.append('Format key: ' + '; '.join('%s=%s' % (c, FORMATS[c]) for c in cols))
    with open(os.path.join(COORD, 'coverage-matrix.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')
    print('brands with a visually confirmed leggings creative:', len(leggings_brands))
    print('formats present:', cols)


def gallery(args):
    entries, rejections, _ = collect()
    units = unit_map()
    short = load_json(os.path.join(COORD, 'final-shortlists.json'), {})
    e = html.escape
    cards = []
    order = sorted(entries.values(),
                   key=lambda x: (x.get('primary_format') or 'zz', -(x.get('days') or 0)))
    for en in order:
        u = units.get(en['code'])
        if not u:
            continue
        img = u.get('image') or ''
        fmt = en.get('primary_format') or '--'
        blob = json.dumps([u['brand'], en.get('brand_verified'), fmt, FORMATS.get(fmt, ''),
                           en.get('secondary_tags'), u.get('headline'), u.get('primary'),
                           en.get('why')], ensure_ascii=False).lower()
        cards.append(
            '<article data-s="' + e(blob, quote=True) + '">'
            '<span class="tag">' + e(fmt + ' ' + FORMATS.get(fmt, 'unclassified')) + '</span>'
            '<h2>' + e(canon(en.get('brand_verified')) or canon(u['brand']) or '?') + '</h2>'
            '<p class="m">' + e(str(u.get('days'))) + ' recorded days'
            + (' &middot; live' if u.get('live') else ' &middot; not live')
            + ' &middot; started ' + e(str(u.get('started'))) + ' &middot; ' + e(u['code']) + '</p>'
            + ('<a href="' + e(img) + '"><img loading="lazy" src="' + e(img) + '"></a>' if img else '<p>media not downloaded</p>')
            + '<p class="w">' + e(en.get('why') or '') + '</p>'
            '<details><summary>Exact source copy and evidence</summary>'
            '<h3>Primary text (API field <code>description</code>)</h3><pre>' + e(u.get('primary') or '[not available in observed schema]') + '</pre>'
            '<h3>Headline</h3><pre>' + e(u.get('headline') or '[not available in observed schema]') + '</pre>'
            '<h3>Separate Meta link description</h3><pre>not available in observed API schema</pre>'
            '<h3>CTA</h3><pre>' + e(str(u.get('cta'))) + '</pre>'
            '<h3>Destination</h3><pre>' + e(str(u.get('link_url'))) + '</pre>'
            '<h3>Manual OCR of visible text</h3><pre>' + e(en.get('visible_text_ocr') or '[not recorded]') + '</pre>'
            '<h3>Provenance</h3><pre>ad id ' + e(str(u.get('ad_id'))) + '\nforeplay id ' + e(u['id'])
            + '\nadvertiser page ' + e(str(u.get('advertiser'))) + '\nAPI brand id ' + e(str(u.get('brand_id')))
            + '\nmedia sha256 ' + e(str(u.get('sha256'))) + '\nduplicate group ' + e(str(u.get('dup_group')))
            + '\nsame-file ad ids ' + e(', '.join(u.get('dup_ids', []))) + '</pre>'
            '<h3>Evidence limits</h3><pre>' + e(en.get('evidence_label', 'longevity-based candidate'))
            + '. Recorded run duration and live flag only; no spend, ROAS, purchase or CPA data exists for this ad.'
              ' Any review count, rating or customer number shown in the creative is the advertiser\'s own source claim.</pre>'
            '<p><a href="' + e(u.get('foreplay_url') or '#', quote=True) + '">Open in Foreplay</a></p>'
            '<p class="m">reviewed by ' + e(str(en.get('reviewer'))) + ' on ' + e(str(en.get('review_date', ''))) + '</p>'
            '</details></article>')
    page = ('<!doctype html><meta charset="utf-8"><title>Leggings ad references - reviewed</title>'
            '<style>body{font:15px/1.5 system-ui;background:#f4f5f7;margin:24px;color:#111}'
            'input{padding:12px;width:100%;max-width:720px;position:sticky;top:8px;font:inherit;border:1px solid #ccd;border-radius:8px}'
            'main{display:grid;grid-template-columns:repeat(auto-fill,minmax(310px,1fr));gap:16px;margin-top:16px}'
            'article{background:#fff;padding:14px;border-radius:12px;border:1px solid #e3e5ea}'
            'img{width:100%;height:330px;object-fit:contain;background:#fafafa}'
            'pre{white-space:pre-wrap;font:13px/1.45 ui-monospace,monospace;background:#f7f8fa;padding:8px;border-radius:6px}'
            'h2{font-size:18px;margin:6px 0}.m{color:#667;font-size:13px;margin:2px 0}'
            '.w{font-size:14px}.tag{display:inline-block;background:#eef;color:#224;padding:2px 8px;border-radius:99px;font-size:12px}'
            'summary{cursor:pointer;font-weight:600;margin-top:8px}</style>'
            '<h1>Leggings ad references &mdash; visually reviewed</h1>'
            '<p>Every card here was opened and judged against the lesson taxonomy. Run duration is a '
            'longevity proxy only: it is not spend, ROAS, purchases or profit. Competitor review counts, '
            'ratings and endorsements are those advertisers\' source claims and are never claims about Celeste. '
            'Research reference only &mdash; no creative was generated or edited.</p>'
            '<input placeholder="Filter by brand, format, copy or reason" '
            'oninput="document.querySelectorAll(\'article\').forEach(x=>x.hidden=!x.dataset.s.includes(this.value.toLowerCase()))">'
            '<main>' + ''.join(cards) + '</main>')
    with open(os.path.join(ROOT, 'FINAL_GALLERY.html'), 'w', encoding='utf-8') as f:
        f.write(page)
    print('FINAL_GALLERY.html:', len(cards), 'reviewed cards')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['merge', 'coverage', 'gallery', 'all'])
    a = ap.parse_args()
    if a.cmd in ('merge', 'all'):
        merge(a)
    if a.cmd in ('coverage', 'all'):
        coverage(a)
    if a.cmd in ('gallery', 'all'):
        gallery(a)
