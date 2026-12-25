import json, io, os, glob, sys, re
PAGES = sys.argv[1]; OUT = sys.argv[2]
rows, seen = [], set()
for f in sorted(glob.glob(os.path.join(PAGES, 'page-*.json'))):
    d = json.load(io.open(f, encoding='utf-8'))
    sc = d.get('result', {}).get('structuredContent') or {}
    for r in (sc.get('data') or []):
        if r['id'] in seen: continue
        seen.add(r['id'])
        rows.append(r)

def slug(s):
    s = re.sub(r'[^A-Za-z0-9]+', '-', str(s or 'unknown')).strip('-').lower()
    return (s or 'unknown')[:40]

man = []
for r in rows:
    vids = [m for m in (r.get('media') or []) if m.get('type') == 'video' and m.get('download_url')]
    b = r.get('brand') or {}
    for i, m in enumerate(vids):
        man.append({
            'ad_id': r['id'],
            'media_id': m['id'],
            'filename': f"{slug(b.get('name'))}__{r['id']}" + (f"-{i+1}" if len(vids) > 1 else "") + ".mp4",
            'download_url': m['download_url'],
            'brand': b.get('name'), 'brand_id': b.get('id'),
            'platform': r.get('platform'), 'display_format': r.get('display_format'),
            'video_length_seconds': m.get('video_length_seconds'),
            'days_active': r.get('days_active'), 'status': r.get('status'),
            'start_date': r.get('start_date'), 'last_seen_date': r.get('last_seen_date'),
            'performance_score_title': r.get('performance_score_title'),
            'performance_stars': r.get('performance_stars'),
            'ad_spend_range_score_title': r.get('ad_spend_range_score_title'),
            'eu_total_reach': r.get('eu_total_reach'),
            'primary_text_raw': r.get('body'), 'headline_raw': r.get('title'),
            'link_description_raw': r.get('link_description'),
            'hook_raw': r.get('hook'),
            'cta_text': r.get('cta_text'), 'cta_type': r.get('cta_type'),
            'landing_page': r.get('landing_page'),
            'share_url': r.get('share_url'),
            'meta_ad_library_url': r.get('meta_ad_library_url'),
            'countries': r.get('countries'), 'language': r.get('language'),
            'transcript_status': r.get('transcript_status'),
            'video_length_bucket': None,
        })
json.dump(man, io.open(OUT, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('ads:', len(rows), 'video files:', len(man))
from collections import Counter
print('brands:', len({x['brand'] for x in man}))
print('perf:', dict(Counter(x['performance_score_title'] for x in man)))
print('status:', dict(Counter(x['status'] for x in man)))
ds = sorted(x['days_active'] or 0 for x in man)
print('days_active min/median/max:', ds[0], ds[len(ds)//2], ds[-1])
