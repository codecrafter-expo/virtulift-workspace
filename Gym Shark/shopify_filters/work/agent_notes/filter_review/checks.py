import json, sys
sys.stdout.reconfigure(encoding='utf-8')
root = 'C:/Users/keita/OneDrive/Desktop/Gym Shark/shopify_filters/'
s = json.load(open(root + 'work/celeste_leggings_products.json', encoding='utf-8'))
P = json.load(open(root + 'work/proposed_values_v1.json', encoding='utf-8'))
A = json.load(open(root + 'work/allowed_values_activewear_leggings.json', encoding='utf-8'))['attributes']
aud = json.load(open(root + 'store_snapshot/store_audit_raw.json', encoding='utf-8'))
audm = {e['node']['handle']: e['node'] for e in aud['data']['leggings']['edges']}
ph = {x['handle']: x for x in P['products']}
fieldmap = {'waist_rise': 'Waist rise', 'pants_length_type': 'Pants length type', 'fit': 'Fit', 'activity': 'Activity',
            'activewear_clothing_features': 'Activewear clothing features', 'leggings_waistband_style': 'Leggings waistband style',
            'pocket_type': 'Pocket type', 'size_type': 'Size type', 'fabric': 'Fabric', 'pattern': 'Pattern',
            'target_gender': 'Target gender', 'age_group': 'Age group'}
voc = P['vocabulary']
print('handles match:', set(ph) == set(r['handle'] for r in s))
for r in s:
    h = r['handle']; q = ph[h]
    for f, a in fieldmap.items():
        for v in q.get(f, []):
            if v not in A[a]:
                print('NOT ALLOWED', h, f, v)
    if q['custom_product_line'] and q['custom_product_line'] not in voc['custom_product_line_values']:
        print('line not in vocab', h, q['custom_product_line'])
    for v in q['custom_legging_style']:
        if v not in voc['custom_legging_style_values']:
            print('style not in vocab', h, v)
    for v in q['custom_legging_benefits']:
        if v not in voc['custom_legging_benefits_values']:
            print('benefit not in vocab', h, v)
    for f, vs in q.items():
        if isinstance(vs, list) and len(vs) != len(set(vs)):
            print('DUP VALUES', h, f, vs)
    if r['status'] != 'ACTIVE' and q['include_in_leggings_filters']:
        print('DRAFT INCLUDED', h)
    if not q['include_in_leggings_filters'] and not q['exclude_reason']:
        print('excluded w/o reason', h)
    if not q['include_in_leggings_filters']:
        continue
    mf = {e['node']['key']: e['node']['value'] for e in audm[h]['metafields']['edges']}
    tags = json.loads(r['feature_tags']) if r['feature_tags'] else []
    text = ' | '.join([r['title'], h, ' '.join(tags), mf.get('pdp_title_override', ''), r.get('description_text') or '',
                       mf.get('pdp_highlight_cards', ''), mf.get('pdp_fabric_features', ''), mf.get('pdp_fabric_description', ''),
                       r.get('fabric_title') or '']).lower()
    def has(*ks):
        return any(k.lower() in text for k in ks)
    iss = []
    L = q['pants_length_type']; ST = q['custom_legging_style']; B = q['custom_legging_benefits']; F = q['activewear_clothing_features']
    if '7/8 Length' in tags and L != ['Cropped']: iss.append(('len7/8', L))
    if 'Capri Length' in tags and L != ['Capri']: iss.append(('capri', L))
    if any(t in tags for t in ['Floor Length', 'Long Length']) and L != ['Long']: iss.append(('long', L))
    if '7/8' in r['title'] and '7/8' not in ST: iss.append('style 7/8 missing')
    if '7/8 Length' in tags and '7/8' not in ST: iss.append('tag 7/8 but style missing')
    if 'Capri' in r['title'] and 'Capri' not in ST: iss.append('style capri missing')
    if 'Flare' in r['title'] and 'Flare' not in ST: iss.append('style flare missing')
    if 'Bootcut' in r['title'] and 'Bootcut' not in ST: iss.append('style bootcut missing')
    if has('pocket') and not q['pocket_type']: iss.append('pocket text but no pocket_type')
    if has('pocket') and q['pocket_type'] == ['No pockets']: iss.append('pocket text but No pockets')
    if q['pocket_type'] and q['pocket_type'] != ['No pockets'] and 'Pocket' not in ST: iss.append('pocket_type but no Pocket style')
    if 'High-waisted' in tags and q['waist_rise'] != ['High']: iss.append('rise')
    if 'Four-Way Stretch' in tags and 'Four-way stretch' not in F: iss.append('4way missing')
    if 'Four-way stretch' in F and not has('four-way', '4-way', 'four way', 'stretches four'): iss.append('4way unsupported')
    if 'High Stretch' in tags and 'High Stretch' not in B: iss.append('High Stretch benefit missing')
    if 'High Stretch' in B and 'High Stretch' not in tags: iss.append('High Stretch benefit unsupported')
    if 'Medium Support' in tags and 'Medium Support' not in B: iss.append('Medium Support missing')
    if 'Medium Support' in B and 'Medium Support' not in tags: iss.append('Medium Support unsupported')
    if has('tummy control', 'tummy-control') and 'Tummy Control' not in B: iss.append('Tummy Control missing')
    if 'Tummy Control' in B and not has('tummy control', 'tummy-control'): iss.append('Tummy Control unsupported')
    if has('butt lifting', 'butt-lifting', 'butt lift') and 'Butt Lifting' not in B: iss.append('Butt Lifting missing')
    if 'Butt Lifting' in B and not has('butt lifting', 'butt-lifting', 'butt lift', 'booty'): iss.append('Butt Lifting unsupported')
    if has('scrunch') and 'Scrunch Butt' not in ST: iss.append('Scrunch missing')
    if 'Scrunch Butt' in ST and not has('scrunch'): iss.append('Scrunch unsupported')
    if 'Shaping' in B and not has('shaping', 'shapes', 'sculpt'): iss.append('Shaping unsupported')
    if has('shaping') and 'Shaping' not in B: iss.append('Shaping missing')
    if has('wrinkle') and 'Wrinkle Resistant' not in B: iss.append('wrinkle missing')
    if has('warmth', 'thermal', 'fleece') and 'Warmth' not in B: iss.append('warmth missing')
    if has('lightweight', 'soft and light', 'weightless') and 'Lightweight' not in B: iss.append('lightweight missing')
    if 'Lightweight' in B and not has('lightweight', 'soft and light', 'weightless'): iss.append('lightweight unsupported')
    if has('breathable') and 'Breathable design' not in F: iss.append('breathable missing')
    if 'Breathable design' in F and not has('breathable'): iss.append('breathable unsupported')
    if has('compression') and 'Compression' not in F: iss.append('compression missing')
    if 'Compression' in F and not has('compression'): iss.append('compression unsupported')
    if has('curve-hugging', 'hugs your curves', 'contour') and 'Body contouring fit' not in F: iss.append('contour missing')
    if 'Body contouring fit' in F and not has('curve-hugging', 'hugs your curves', 'contour'): iss.append('contour unsupported')
    if has('moisture-wicking', 'moisture wicking') and 'Moisture wicking' not in F: iss.append('wicking missing')
    if has('quick-dr', 'quick dry') and 'Quick drying' not in F: iss.append('quickdry missing')
    if has('upf', 'uv ') and 'UV protection' not in F: iss.append('UV missing')
    if has('mesh') and 'Mesh panels' not in F: iss.append('mesh feature missing')
    if has('crossover waist') and 'Crossover (V-shaped)' not in q['leggings_waistband_style']: iss.append('crossover wb missing')
    if 'Crossover (V-shaped)' in q['leggings_waistband_style'] and not has('crossover waist', 'v-shaped'): iss.append('crossover wb weak: tags=%s' % tags)
    if 'Crossover Waist' in ST and 'Crossover Waist' not in tags: iss.append('Crossover Waist style w/o tag')
    if 'Crossover Waist' in tags and 'Crossover Waist' not in ST: iss.append('Crossover Waist tag w/o style')
    if 'Yoga & Pilates' in tags and not {'Yoga', 'Pilates'} <= set(q['activity']): iss.append('yoga missing')
    if 'Running' in tags and 'Running' not in q['activity']: iss.append('running missing')
    if 'yoga-pilates' in r['collections'] and not {'Yoga', 'Pilates'} <= set(q['activity']): iss.append('yoga coll missing')
    if 'running-workout' in r['collections'] and 'Running' not in q['activity']: iss.append('running coll missing')
    if 'Slim Fit' in tags and 'Slim' not in q['fit']: iss.append('slim missing')
    if 'Skinny' in tags and 'Skinny leg' not in q['fit'] and not any(x in tags for x in ['Flare', 'Bootcut']): iss.append('skinny missing')
    if 'nylon' in (r['materials'] or '').lower() and 'Nylon' not in q['fabric']: iss.append('nylon missing')
    if 'polyester' in (r['materials'] or '').lower() and 'Polyester' not in q['fabric'] and 'Denim' not in q['fabric']: iss.append('polyester missing')
    if iss:
        print(h[:60], '|', r['title'], '->', iss)
