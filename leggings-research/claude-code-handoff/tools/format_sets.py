#!/usr/bin/env python
"""Build up to 30 references per lesson format, one per brand, plus the full
retained library. Never pads: a format short of 30 reports its true ceiling.
"""
import json, os, sys, collections, datetime
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from integrate import canon, collect, unit_map, FORMATS
ROOT=os.path.dirname(HERE); COORD=os.path.join(ROOT,'work','coordinator')
CONF={'high':3,'medium':2,'low':1,None:0}
TARGET=30

entries,rejections,sources=collect(); units=unit_map()
by_fmt=collections.defaultdict(list); brands_all=set()
for code,e in entries.items():
    if not e.get('leggings'): continue
    u=units.get(code)
    if not u: continue
    brand=canon(e.get('brand_verified')) or canon(u.get('brand'))
    if not brand: continue
    brands_all.add(brand)
    f=e.get('primary_format')
    if not f: continue
    car=u.get('carousel')
    by_fmt[f].append({
        'code':code,'brand':brand,'id':u['id'],'ad_id':u.get('ad_id'),
        'advertiser_page':u.get('advertiser'),'api_brand_id':u.get('brand_id'),
        'foreplay_url':u.get('foreplay_url'),'link_url':u.get('link_url'),
        'local_image':u.get('image'),'media_sha256':u.get('sha256'),
        'display_format':u.get('fmt'),
        'days_recorded':u.get('days'),'live':u.get('live'),'started_running':u.get('started'),
        'primary_text_raw':u.get('primary'),'headline_raw':u.get('headline'),
        'cta':u.get('cta'),
        'link_description':None if not car else 'per-card; see carousel.cards',
        'link_description_status':('available per card on carousels; not present in the single-image schema'
                                    if car else 'not available in observed API schema'),
        'carousel':car,
        'visible_text_ocr':e.get('visible_text_ocr'),
        'primary_format':f,'format_name':FORMATS.get(f),
        'secondary_tags':e.get('secondary_tags',[]),'why_this_format':e.get('why'),
        'confidence':e.get('confidence'),'reviewed_full_size':e.get('reviewed_full_size'),
        'reviewer':e.get('reviewer'),'review_date':e.get('review_date'),
        'claim_warning':e.get('claim_warning'),
        'evidence_label':'longevity-based candidate',
        'claim_limitations':('Recorded run duration and live flag only; no spend, ROAS, purchase or CPA data. '
                             'Any review count, rating or endorsement in the creative is that advertiser\'s own '
                             'source claim, never a Celeste claim. Carousel records carry no running_duration.'),
    })

def key(r):
    return (-(r['days_recorded'] or 0), -CONF.get(r.get('confidence'),0),
            0 if r.get('reviewed_full_size') else 1, r['code'])

out={'built_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),
     'target_per_format':TARGET,'lanes':len([s for s in sources if not s.startswith('coordinator-override')]),
     'distinct_brands_with_eligible_creative':len(brands_all),'formats':{}}
for f in sorted(by_fmt):
    rows=sorted(by_fmt[f],key=key); sel=[]; seen=set(); bench=[]
    for r in rows:
        if len(sel)<TARGET and r['brand'] not in seen:
            seen.add(r['brand']); sel.append(r)
        else: bench.append(r)
    out['formats'][f]={'format_name':FORMATS.get(f),'total_eligible_ads':len(rows),
        'unique_brands_available':len({r['brand'] for r in rows}),
        'selected_count':len(sel),'shortfall_vs_30':max(0,TARGET-len(sel)),
        'held_back_by_one_brand_rule':len(bench),'selected':sel}
json.dump(out,open(os.path.join(COORD,'format-sets.json'),'w',encoding='utf-8'),indent=1,ensure_ascii=False)
json.dump({'built_at':out['built_at'],'by_format':{f:by_fmt[f] for f in sorted(by_fmt)},
           'brands':sorted(brands_all)},
          open(os.path.join(COORD,'reference-set.json'),'w',encoding='utf-8'),indent=1,ensure_ascii=False)
print('distinct brands:',len(brands_all))
print(f"{'fmt':<4}{'name':<34}{'ads':>6}{'brands':>8}{'picked':>8}{'short':>7}")
for f in sorted(out['formats']):
    d=out['formats'][f]
    print(f"{f:<4}{(d['format_name'] or '')[:33]:<34}{d['total_eligible_ads']:>6}{d['unique_brands_available']:>8}{d['selected_count']:>8}{d['shortfall_vs_30']:>7}")
