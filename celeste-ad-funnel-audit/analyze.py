import json, csv
from pathlib import Path

d = json.load(open('data/meta_lifetime_pull.json'))
ads = {a['id']: a for a in d['ads']}
camps = {c['id']: c for c in d['campaigns']}
asets = {s['id']: s for s in d['adsets']}

def act(row, key, field='actions'):
    for a in row.get(field, []) or []:
        if a['action_type'] == key:
            return float(a['value'])
    return 0.0

rows = []
for r in d['insights_lifetime']:
    imp = int(r.get('impressions', 0))
    ad = ads.get(r['ad_id'], {})
    cr = ad.get('creative', {}) or {}
    oss = cr.get('object_story_spec', {}) or {}
    vd = oss.get('video_data', {}) or {}
    ld = oss.get('link_data', {}) or {}
    afs = cr.get('asset_feed_spec', {}) or {}

    video_id = cr.get('video_id') or vd.get('video_id')
    if not video_id and afs.get('videos'):
        video_id = afs['videos'][0].get('video_id')
    img = cr.get('image_url') or ld.get('picture') or cr.get('thumbnail_url')
    body = cr.get('body') or vd.get('message') or ld.get('message') or ''
    if not body and afs.get('bodies'):
        body = afs['bodies'][0].get('text', '')
    title = cr.get('title') or vd.get('title') or ld.get('name') or ''
    if not title and afs.get('titles'):
        title = afs['titles'][0].get('text', '')
    link = cr.get('link_url') or ld.get('link') or (vd.get('call_to_action', {}) or {}).get('value', {}).get('link', '')
    if not link and afs.get('link_urls'):
        link = afs['link_urls'][0].get('website_url', '')
    cta = cr.get('call_to_action_type') or (vd.get('call_to_action', {}) or {}).get('type') or (ld.get('call_to_action', {}) or {}).get('type', '')

    aset = asets.get(r.get('adset_id'), {})
    camp = camps.get(r.get('campaign_id'), {})

    vp = act(r, 'video_view', 'video_play_actions')
    rows.append(dict(
        ad_id=r['ad_id'], ad_name=r.get('ad_name', ''),
        campaign=r.get('campaign_name', ''), adset=r.get('adset_name', ''),
        objective=camp.get('objective', ''), opt_goal=aset.get('optimization_goal', ''),
        status=ad.get('effective_status', ''), created=(ad.get('created_time') or '')[:10],
        impressions=imp, reach=int(r.get('reach', 0) or 0),
        freq=round(float(r.get('frequency', 0) or 0), 2),
        spend=round(float(r.get('spend', 0) or 0), 2),
        clicks=int(r.get('clicks', 0) or 0),
        ctr=round(float(r.get('ctr', 0) or 0), 3),
        cpm=round(float(r.get('cpm', 0) or 0), 2),
        link_clicks=int(r.get('inline_link_clicks', 0) or 0),
        outbound=int((r.get('outbound_clicks') or [{}])[0].get('value', 0) or 0) if r.get('outbound_clicks') else 0,
        lpv=int(act(r, 'landing_page_view')),
        vc=int(act(r, 'view_content')),
        atc=int(act(r, 'add_to_cart')),
        ic=int(act(r, 'initiate_checkout')),
        api=int(act(r, 'add_payment_info')),
        purch=int(act(r, 'purchase')),
        lead=int(act(r, 'lead')),
        rev=round(act(r, 'purchase', 'action_values'), 2),
        atc_val=round(act(r, 'add_to_cart', 'action_values'), 2),
        vplay=int(vp),
        v25=int(act(r, 'video_view', 'video_p25_watched_actions')),
        v50=int(act(r, 'video_view', 'video_p50_watched_actions')),
        v75=int(act(r, 'video_view', 'video_p75_watched_actions')),
        v100=int(act(r, 'video_view', 'video_p100_watched_actions')),
        thru=int(act(r, 'video_view', 'video_thruplay_watched_actions')),
        v3s=int(act(r, 'video_view', 'video_continuous_2_sec_watched_actions')),
        avg_watch=round(act(r, 'video_view', 'video_avg_time_watched_actions'), 1),
        qual=r.get('quality_ranking', ''), eng=r.get('engagement_rate_ranking', ''),
        convr=r.get('conversion_rate_ranking', ''),
        video_id=video_id or '', image_url=img or '', cta=cta,
        title=title, body=body, link=link,
        creative_id=cr.get('id', ''), creative_name=cr.get('name', ''),
        story_id=cr.get('effective_object_story_id', ''),
        insta=cr.get('instagram_permalink_url', ''),
        thumb=cr.get('thumbnail_url', ''),
    ))

rows.sort(key=lambda x: -x['impressions'])
over = [r for r in rows if r['impressions'] >= 100]
print(f"total insight rows: {len(rows)}")
print(f"ads >= 100 impressions: {len(over)}")
print(f"spend in those: ${sum(r['spend'] for r in over):,.2f} of ${sum(r['spend'] for r in rows):,.2f}")
print(f"impressions in those: {sum(r['impressions'] for r in over):,} of {sum(r['impressions'] for r in rows):,}")
print(f"purchases in those: {sum(r['purch'] for r in over)} of {sum(r['purch'] for r in rows)}")
print(f"unique video_ids: {len({r['video_id'] for r in over if r['video_id']})}")
print(f"ads w/ video: {sum(1 for r in over if r['video_id'])}  image-only: {sum(1 for r in over if not r['video_id'])}")

Path('data').mkdir(exist_ok=True)
json.dump(rows, open('data/ads_flat.json', 'w'), indent=1)
json.dump(over, open('data/ads_over100.json', 'w'), indent=1)

cols = [c for c in over[0].keys() if c not in ('body',)]
with open('data/ads_over100.csv', 'w', newline='', encoding='utf8') as f:
    w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore')
    w.writeheader()
    for r in over: w.writerow(r)
print("\n== by campaign ==")
agg = {}
for r in rows:
    a = agg.setdefault(r['campaign'], dict(spend=0, imp=0, lpv=0, atc=0, ic=0, purch=0, rev=0, lead=0, ads=0))
    a['spend'] += r['spend']; a['imp'] += r['impressions']; a['lpv'] += r['lpv']
    a['atc'] += r['atc']; a['ic'] += r['ic']; a['purch'] += r['purch']; a['rev'] += r['rev']; a['lead'] += r['lead']; a['ads'] += 1
for k, v in sorted(agg.items(), key=lambda x: -x[1]['spend']):
    roas = v['rev']/v['spend'] if v['spend'] else 0
    print(f"  {k[:46]:46s} ads={v['ads']:3d} ${v['spend']:9,.0f} imp={v['imp']:7,d} lpv={v['lpv']:5d} atc={v['atc']:5d} ic={v['ic']:4d} p={v['purch']:4d} rev=${v['rev']:9,.0f} roas={roas:.2f}x lead={v['lead']}")
