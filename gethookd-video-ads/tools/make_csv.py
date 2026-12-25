import json, io, csv, sys
man = json.load(io.open(sys.argv[1], encoding='utf-8'))
cols = ['filename','brand','days_active','performance_score_title','performance_stars',
        'video_length_seconds','start_date','last_seen_date','status','ad_spend_range_score_title',
        'eu_total_reach','countries','language','cta_text','headline_raw','link_description_raw',
        'primary_text_raw','landing_page','share_url','meta_ad_library_url','ad_id','media_id']
man.sort(key=lambda r: -(r.get('days_active') or 0))
with io.open(sys.argv[2], 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore')
    w.writeheader()
    for r in man:
        r = dict(r)
        r['countries'] = ','.join(r['countries']) if isinstance(r.get('countries'), list) else r.get('countries')
        w.writerow(r)
print('csv rows:', len(man))
