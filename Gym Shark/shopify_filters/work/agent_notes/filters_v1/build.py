import json, sys, re
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'C:\Users\keita\OneDrive\Desktop\Gym Shark'
W = ROOT + r'\shopify_filters\work'
S = ROOT + r'\shopify_filters\store_snapshot'

prods = json.load(open(W + r'\celeste_leggings_products.json', encoding='utf-8'))
allowed = json.load(open(W + r'\allowed_values_activewear_leggings.json', encoding='utf-8'))['attributes']
audit = {e['node']['handle']: e['node'] for e in json.load(open(S + r'\store_audit_raw.json', encoding='utf-8'))['data']['leggings']['edges']}
detail = {e['node']['handle']: e['node'] for e in json.load(open(S + r'\leggings_detail_raw.json', encoding='utf-8'))['data']['products']['edges']}

CAT_LEG = 'Apparel & Accessories > Clothing > Activewear > Activewear Pants > Leggings'
CAT_PANTS_LEG = 'Apparel & Accessories > Clothing > Pants > Leggings'

VOCAB = {
    'custom_product_line_values': ['UltraSculpt', 'Sculpt', 'Breeze', 'Motion', 'Seamless', 'Cloud', 'Flex', 'Luxe Denim', 'Sheen', 'Pet-Proof', 'Désir'],
    'custom_legging_style_values': ['High-Waisted', 'Scrunch Butt', 'Flare', 'Bootcut', 'Capri', '7/8', 'Pedal Pusher', 'Crossover Waist', 'Pocket', 'Cargo', 'Seamless', 'Ruched', 'Thermal', 'Denim', 'Lace', 'Mesh', 'Faux Leather', 'Skirted'],
    'custom_legging_benefits_values': ['Tummy Control', 'Butt Lifting', 'Shaping', 'Squat Proof', 'Pet Hair Resistant', 'High Stretch', 'Medium Support', 'Lightweight', 'Wrinkle Resistant', 'Warmth'],
}

FW = 'Four-way stretch'; BD = 'Breathable design'; CO = 'Compression'; BC = 'Body contouring fit'
MW = 'Moisture wicking'; UV = 'UV protection'; QD = 'Quick drying'; MP = 'Mesh panels'; SL = 'Seamless'
AW = 'Adjustable waistband'; HP = 'Hidden pockets'; AC = 'Anti-chafing design'
XV = 'Crossover (V-shaped)'

HC_DEMO = "Female/Adults/Regular inferred from women's XS-XL sizing (not stated)"
HC_7_8 = "'7/8 Length' mapped to 'Cropped' (no 7/8 value)"
HC_FLAT = "Waistband style empty: 'Flat Waist' has no exact value (closest 'Wide yoga waistband')"
HC_V = "'V-Shaped Waistband' mapped to 'Crossover (V-shaped)' - confirm (product is not in crossover-leggings)"
HC_TRAIN = "Activity from collections yoga-pilates/running-workout; tag 'Training' has no taxonomy value"
HC_UV = "UV protection rests on a 'UPF50+'/'UV defense' claim - keep only with a UPF test report"
HC_SQUAT = "'Squat Proof' only from description 'Squat-Proof Fabric' - use only if Celeste has tested it"
HC_BACKWB = "'Back Waistband Pocket' mapped to 'Back pockets' ('Hidden pockets' if it is a concealed waistband pocket)"
HC_NOPOCKET = "'No pockets' inferred (no pocket tag, not in pocket-leggings)"
HC_GYM = "Activity 'Other' mapped from 'Gym'/'Training' (no gym value in taxonomy)"
HC_CASUALCAT = "Category choice: Clothing > Pants > Leggings fits a 'Casual'/'Work' legging but uses different attributes (Clothing features/Waistband style/Pocket style); keep Activewear > Leggings if one filter set matters more"
def HC_TM(name, where):
    return f"Name '{name}' ({where}) appears to be a Halara name - confirm trademark rights"

GENERIC_CHART = '[{"size":"XS","waist":"24-26","hips":"34-36","inseam":"27"},{"size":"S","waist":"26-28","hips":"36-38","inseam":"27"}]'

def auto_flags(p):
    h = p['handle']; a = audit[h]; det = detail[h]
    mf = {(m['node']['namespace'] + '.' + m['node']['key']): (m['node']['value'] or '') for m in a['metafields']['edges']}
    f = []
    cat = p['category']
    if cat in (None, 'Uncategorized'):
        f.append('no category')
    elif cat == 'Apparel & Accessories > Clothing > Pants > Jeans':
        f.append('category is Jeans')
    elif cat == 'Apparel & Accessories > Clothing > Pants > Leggings':
        f.append('category is Clothing > Pants > Leggings (not Activewear > Leggings)')
    elif cat == 'Apparel & Accessories > Clothing > Activewear > Activewear Pants':
        f.append("category is parent 'Activewear Pants' (not the Leggings leaf)")
    if not p['productType']:
        f.append('empty product type')
    inv = a['totalInventory']
    if inv is not None:
        if inv > 1_000_000:
            f.append(f'inventory looks wrong (>1,000,000: {inv:,})')
        elif inv > 100_000:
            f.append(f'inventory looks wrong ({inv:,})')
        elif inv < 0:
            f.append(f'negative total inventory ({inv})')
        elif inv == 0 and p['status'] == 'ACTIVE' and not any(t.startswith('pack') or t == 'hidden-pack' for t in p['tags']):
            f.append('totalInventory 0 on ACTIVE product - check tracking before an in-stock filter')
    try:
        pmin = float(p['price_min']); pmax = float(p['price_max'])
        if pmin == 0:
            f.append('price shows 0')
        elif pmin != pmax:
            f.append(f"variant price range {p['price_min']}-{p['price_max']} (check the low-priced variant)")
        cmp_ = float(det['compareAtPriceRange']['maxVariantCompareAtPrice']['amount'])
        if cmp_ >= 1.75 * pmax and not any(t.startswith('pack') or t == 'hidden-pack' for t in p['tags']):
            f.append(f'compare-at ${cmp_:.2f} vs price ${pmax:.2f} - confirm compare-at reflects a genuine former price (FTC)')
    except Exception:
        pass
    if not p['colours'] and 'pack' not in ' '.join(p['tags']):
        f.append('no colour option values')
    if not (p['description_text'] or '').strip():
        f.append('empty description')
    if '-copy' in h:
        f.append("handle contains '-copy'")
    if '™' in h:
        f.append("handle contains the '™' character")
    if 'lululemon' in h.lower():
        f.append("handle contains competitor brand 'lululemon' - rename handle (add a URL redirect)")
    ov = mf.get('custom.pdp_title_override', '')
    if ov.lower().startswith('halara'):
        f.append("custom.pdp_title_override starts with competitor brand 'Halara' - replace with Celeste title")
    cdn = sorted(k for k in ('custom.pdp_fabric_features', 'custom.pdp_highlight_cards') if 'halaracdn' in mf.get(k, ''))
    if cdn:
        f.append(f"{'/'.join(c.split('.')[1] for c in cdn)} images hosted on halaracdn.com (competitor CDN) - replace")
    if 'halaracdn' in mf.get('custom.celeste_reviews', ''):
        f.append('custom.celeste_reviews has review photos hosted on ci.halaracdn.com - verify reviews are genuine Celeste customers (FTC)')
    if any('halara' in c for c in p['collections']):
        f.append("member of collection 'halara-ultrasculpt™-leggings' (competitor brand in collection title/handle)")
    if mf.get('custom.pdp_size_chart_body_measurements') == GENERIC_CHART:
        f.append("size chart inseam '27' is a shared template (same on capri/flare) - ignored")
    ff = [x.strip() for x in (p['fit_features'] or '').split(',')]
    if ff.count('Skinny') > 1:
        f.append("fit_features metafield repeats 'Skinny'")
    odd = [t for t in p['tags'] if ':' not in t and t not in ('hidden-pack', 'pack-2', 'pack-3', 'pack-5', 'pack', 'pack-parent', 'ultrasculpt')]
    for t in odd:
        f.append(f"unprefixed promo tag '{t}'")
    if a['metafields'] and any(m['node']['namespace'] == 'shopify' for m in a['metafields']['edges']):
        keys = [m['node']['key'] for m in a['metafields']['edges'] if m['node']['namespace'] == 'shopify']
        f.append(f"already has Shopify category metafields set ({', '.join(keys)}) - review before overwriting")
    if p['designed_for'] == 'Gym' and any(t in (p['feature_tags'] or '') for t in ('"Casual"', '"Work"')):
        f.append("designed_for 'Gym' contradicts tag 'Casual'/'Work' (looks like a default)")
    return f

TESTIMONIAL = "description contains named customer testimonials and '500+ verified customers' survey percentages - substantiate or remove (FTC)"
CONTRA_COLL = "collection membership is contradictory for one style (crossover-leggings + flare-leggings + softlyzero™-leggings on a scrunch legging) - clean before using collections as filters"
PROMO_TITLE = 'promo text in product title'

base_demo = dict(target_gender=['Female'], age_group=['Adults'], size_type=['Regular'])

def E(**kw):
    d = dict(include_in_leggings_filters=True, exclude_reason='', extra_flags=[], proposed_category=CAT_LEG,
             waist_rise=[], pants_length_type=[], fit=[], activity=[], activewear_clothing_features=[],
             leggings_waistband_style=[], pocket_type=[], size_type=['Regular'], fabric=[], pattern=[],
             target_gender=['Female'], age_group=['Adults'], custom_product_line='', custom_legging_style=[],
             custom_legging_benefits=[], custom_inseam_length='', evidence='', confidence='medium', needs_human_check=[])
    d.update(kw)
    return d

SCRUNCH_DESC_EV = ("description: 'scrunch butt band', 'lifts and rounds your backside', 'High-Waist Tummy Control Panel', "
                   "'double-layer compression waistband', '4-Way Stretch, Squat-Proof Fabric', 'naturally sculpted shape'")
LIVE_US = 'lamour-ultrasculpt-high-waisted-scrunch-butt-lifting-tummy-control-pocket-shaping-training-leggings'

SPEC = {}

# ---------------- Sculpt-era drafts ----------------
SPEC['seamless-scrunch-workout-sports-fitness-yoga-pants-leggings-womens-sportswear-for-woman-gym-women-high-quality'] = E(
    include_in_leggings_filters=False,
    exclude_reason=f"DRAFT, uncategorized, no description - original of the Sculpt scrunch legging (copied as ...-high-quality-1) and superseded by the live UltraSculpt scrunch legging ({LIVE_US})",
    extra_flags=['duplicate: ...-high-quality-1 is a copy with the same 28 colours'],
    waist_rise=['High'], activity=['Other'],
    custom_product_line='Sculpt', custom_legging_style=['High-Waisted', 'Scrunch Butt', 'Pocket'],
    custom_legging_benefits=['Butt Lifting', 'Tummy Control', 'Shaping'],
    evidence="title: 'High Waisted', 'Scrunch Butt Lifting', 'Tummy Control', 'Pocket', 'Shaping', 'Training'; handle: 'leggings-womens', 'for-woman'. Activity 'Other' mapped from title word 'Training'. No tags, materials or description.",
    confidence='low',
    needs_human_check=["custom_product_line 'Sculpt' inferred: title has no line name, but its copy (...-high-quality-1) is titled 'Celeste Sculpt Scrunch Leggings'", "Pocket type unstated (title only says 'Pocket')", HC_GYM, "Age group/Size type inferred; gender from handle 'womens'"])

SPEC['seamless-scrunch-workout-sports-fitness-yoga-pants-leggings-womens-sportswear-for-woman-gym-women-high-quality-1'] = E(
    include_in_leggings_filters=False,
    exclude_reason='duplicate draft of seamless-scrunch-workout-sports-fitness-yoga-pants-leggings-womens-sportswear-for-woman-gym-women-high-quality (same 28 colours)',
    extra_flags=[TESTIMONIAL],
    waist_rise=['High'], activewear_clothing_features=[FW, CO],
    custom_product_line='Sculpt', custom_legging_style=['High-Waisted', 'Scrunch Butt'],
    custom_legging_benefits=['Butt Lifting', 'Tummy Control', 'Shaping', 'Squat Proof'],
    evidence="title: 'Celeste Sculpt Scrunch Leggings'; " + SCRUNCH_DESC_EV + "; handle: 'leggings-womens'. No materials/tags.",
    confidence='medium',
    needs_human_check=[HC_SQUAT, 'Fabric unknown (no materials text)', "Age group/Size type inferred; gender from handle 'womens'"])

SPEC['celeste-sculpt-scrunch-leggings'] = E(
    include_in_leggings_filters=False,
    exclude_reason='DRAFT stub: no colour or size options, 0 inventory, no category; same title as the celeste-sculpt-scrunch-leggings-copy draft',
    pocket_type=['Side pockets'],
    custom_product_line='Sculpt', custom_legging_style=['Scrunch Butt', 'Pocket'],
    custom_legging_benefits=['Butt Lifting', 'Tummy Control', 'Shaping'],
    evidence="title: 'Celeste Sculpt Scrunch Leggings'; description bullets: 'Instant sculpting lift', 'Smoothing tummy control', 'Buttery-soft stretch', 'Handy side pockets'.",
    confidence='low',
    needs_human_check=["'Butt Lifting' inferred from 'sculpting lift' + 'Scrunch' in title", 'Waist rise not stated', HC_DEMO])

for h, title_note, promo in [
    ('celeste-sculpt-scrunch-leggings-copy', None, False),
    ('celeste-sculpt-scrunch-leggings-copy-copy', '(Buy 2 For $59)', True),
    ('celeste-sculpt-scrunch-leggings-buy-2-for-69', '(Buy 2 For $69)', True),
    ('celeste-sculpt-scrunch-leggings-copy-copy-copy-copy-copy', '(Buy 3 For $99)', True),
]:
    if h == 'celeste-sculpt-scrunch-leggings-copy':
        reason = f'DRAFT; earlier Sculpt scrunch legging draft (17 colours) - superseded by the live UltraSculpt scrunch legging ({LIVE_US})'
    else:
        reason = 'duplicate draft of celeste-sculpt-scrunch-leggings-copy (same description and same 17 colours)'
    fl = [TESTIMONIAL, CONTRA_COLL]
    if promo:
        fl.append(PROMO_TITLE)
    SPEC[h] = E(
        include_in_leggings_filters=False, exclude_reason=reason, extra_flags=fl,
        waist_rise=['High'], activewear_clothing_features=[FW, CO],
        custom_product_line='Sculpt', custom_legging_style=['High-Waisted', 'Scrunch Butt'],
        custom_legging_benefits=['Butt Lifting', 'Tummy Control', 'Shaping', 'Squat Proof'],
        evidence=f"title: 'Celeste Sculpt Scrunch Leggings{(' ' + title_note) if title_note else ''}'; " + SCRUNCH_DESC_EV
                 + ("; tag 'benefit:Flat Tummy Effect'" if promo else '') + '. No materials/tags for length, fit or fabric.',
        confidence='medium',
        needs_human_check=[HC_SQUAT, 'Fabric unknown (no materials text)', HC_DEMO])

SPEC['high-waisted-scrunch-butt-lifting-tummy-control-pocket-shaping-training-leggings'] = E(
    include_in_leggings_filters=False,
    exclude_reason='DRAFT duplicate of the Sculpt scrunch legging drafts (same description); a "(Copy)" of this draft also exists',
    extra_flags=[TESTIMONIAL, CONTRA_COLL],
    waist_rise=['High'], activity=['Other'], activewear_clothing_features=[FW, CO],
    custom_product_line='Sculpt', custom_legging_style=['High-Waisted', 'Scrunch Butt'],
    custom_legging_benefits=['Butt Lifting', 'Tummy Control', 'Shaping', 'Squat Proof'],
    evidence="title: 'High Waisted Scrunch Butt Lifting Tummy Control Shaping Training'; fit_features 'Flat Waist'; designed_for 'Gym' -> Activity 'Other'; " + SCRUNCH_DESC_EV + '.',
    confidence='medium',
    needs_human_check=["custom_product_line 'Sculpt' inferred (no line in title; shares description with the 'Celeste Sculpt Scrunch Leggings' drafts but its PDP metaobjects match the UltraSculpt products - could be 'UltraSculpt')", HC_SQUAT, HC_GYM, HC_FLAT, HC_DEMO])

SPEC['celeste-sculpt-scrunch-leggings-copy-copy-copy-copy'] = E(
    include_in_leggings_filters=False,
    exclude_reason='duplicate draft of celeste-sculpt-scrunch-leggings-copy (same description and 17 colours; retitled Désir™)',
    extra_flags=[TESTIMONIAL],
    waist_rise=['High'], activewear_clothing_features=[FW, CO],
    custom_product_line='Désir', custom_legging_style=['High-Waisted', 'Scrunch Butt', 'Pocket'],
    custom_legging_benefits=['Butt Lifting', 'Tummy Control', 'Shaping', 'Squat Proof'],
    evidence="title: 'Désir™ High Waisted Scrunch Lift Sculpting Pocket Leggings'; tag 'benefit:Flat Tummy Effect'; " + SCRUNCH_DESC_EV + '.',
    confidence='medium',
    needs_human_check=["'Désir' is only used on this draft - merge into 'Sculpt'/'UltraSculpt' if the draft is deleted", HC_SQUAT, 'Pocket type unstated', HC_DEMO])

SPEC['celeste-high-waisted-scrunch-butt-lifting-tummy-control-shaping-training-leggings-copy'] = E(
    include_in_leggings_filters=False,
    exclude_reason='duplicate draft of high-waisted-scrunch-butt-lifting-tummy-control-pocket-shaping-training-leggings (title ends "(Copy)")',
    extra_flags=[TESTIMONIAL, CONTRA_COLL],
    waist_rise=['High'], activity=['Other'], activewear_clothing_features=[FW, CO],
    custom_product_line='Sculpt', custom_legging_style=['High-Waisted', 'Scrunch Butt'],
    custom_legging_benefits=['Butt Lifting', 'Tummy Control', 'Shaping', 'Squat Proof'],
    evidence="title: 'High Waisted Scrunch Butt Lifting Tummy Control Shaping Training Leggings (Copy)'; fit_features 'Flat Waist'; designed_for 'Gym' -> 'Other'; " + SCRUNCH_DESC_EV + '.',
    confidence='medium',
    needs_human_check=["custom_product_line 'Sculpt' inferred (see original draft)", HC_SQUAT, HC_GYM, HC_DEMO])

# ---------------- UltraSculpt ----------------
SPEC['celeste-socinched-high-waisted-butt-lifting-tummy-control-side-pocket-shaping-training-ultrasculpt-leggings'] = E(
    include_in_leggings_filters=False,
    exclude_reason=f'DRAFT; earlier version of the live UltraSculpt scrunch legging ({LIVE_US} shares 18 of its 21 colours and the same title wording)',
    extra_flags=[HC_TM('SoCinched', 'in handle')],
    waist_rise=['High'], pants_length_type=['Cropped'], fit=['Skinny leg'], activity=['Yoga', 'Pilates', 'Running'],
    activewear_clothing_features=[FW, BD, CO, BC], leggings_waistband_style=[XV], pocket_type=['Side pockets'], fabric=['Nylon'],
    custom_product_line='UltraSculpt', custom_legging_style=['High-Waisted', 'Scrunch Butt', '7/8', 'Pocket'],
    custom_legging_benefits=['Butt Lifting', 'Tummy Control', 'Shaping', 'High Stretch', 'Medium Support'],
    evidence="title: 'UltraSculpt™ High Waisted Scrunch Butt Lifting Tummy Control Pocket Shaping Training'; tags: 'Medium Support','V-Shaped Waistband','Training','7/8 Length','High-waisted','Skinny','High Stretch','Four-Way Stretch'; materials '68% nylon and 32% elastane'; fabric_title 'Curve-Hugging'; pdp_fabric_features 'Breathable','Compression for shaping'; handle 'side-pocket'; collections yoga-pilates, running-workout.",
    confidence='medium',
    needs_human_check=[HC_V, HC_7_8, HC_TRAIN, "Side pockets from handle 'side-pocket' (not in tags)", HC_DEMO])

US_FF_EV = "pdp_fabric_features 'Breathable','Compression for shaping'; fabric_title 'Curve-Hugging, Celeste UltraSculpt Fabric'"
US_TM = "Line name 'UltraSculpt': pdp_title_override reads 'Halara UltraSculpt™' - confirm naming rights"

SPEC['celeste-everyday-leggings-high-rise-full-length-side-pocket'] = E(
    extra_flags=["handle says 'full-length' but tag says '7/8 Length'", "PDP highlight claims ('Perfected through over 50 tests', '1.5× the stretch of regular leggings', 'From petite to curvy' while sizes are XS-XL) need substantiation"],
    waist_rise=['High'], pants_length_type=['Cropped'], fit=['Skinny leg'], activity=['Yoga', 'Pilates', 'Running'],
    activewear_clothing_features=[FW, BD, CO, BC], pocket_type=['Side pockets'], fabric=['Nylon'],
    custom_product_line='UltraSculpt', custom_legging_style=['High-Waisted', '7/8', 'Pocket'],
    custom_legging_benefits=['Tummy Control', 'Shaping', 'High Stretch', 'Medium Support'],
    evidence="title: 'UltraSculpt™ Training Legging'; tags: 'Medium Support','Flat Waist','Side Pockets','Training','7/8 Length','High-waisted','Skinny','High Stretch','Four-Way Stretch'; materials '68% nylon and 32% elastane'; " + US_FF_EV + "; highlight 'Tummy Control Waistband'; pdp_title_override 'Tummy Control Pocket Shaping Training'; collections yoga-pilates, running-workout (Activity).",
    confidence='high',
    needs_human_check=[HC_7_8, HC_TRAIN, HC_FLAT, US_TM, HC_DEMO])

SPEC['celeste-socinched-high-waisted-butt-lifting-tummy-control-side-pocket-shaping-workout-ultrasculpt-leggings-10-556'] = E(
    extra_flags=[HC_TM('SoCinched', 'in handle')],
    waist_rise=['High'], pants_length_type=['Cropped'], fit=['Skinny leg'], activity=['Yoga', 'Pilates', 'Running'],
    activewear_clothing_features=[FW, BD, CO, BC], pocket_type=['Side pockets'], fabric=['Nylon'],
    custom_product_line='UltraSculpt', custom_legging_style=['High-Waisted', '7/8', 'Pocket'],
    custom_legging_benefits=['Butt Lifting', 'Tummy Control', 'Shaping', 'High Stretch', 'Medium Support'],
    evidence="title: 'UltraSculpt™ Lift Legging'; tags: 'Medium Support','Flat Waist','Side Pockets','Training','7/8 Length','High-waisted','Skinny','High Stretch','Four-Way Stretch'; materials '68% nylon and 32% elastane'; " + US_FF_EV + "; pdp_title_override 'Butt Lifting Tummy Control Pocket Shaping Workout'; collections butt-lifting-leggings, tummy-control-leggings, yoga-pilates, running-workout.",
    confidence='high',
    needs_human_check=["Not tagged 'Scrunch Butt': title says 'Lift' and no scrunch seam is stated - add if it has one", HC_7_8, HC_TRAIN, HC_FLAT, US_TM, HC_DEMO])

SPEC['celeste-socinched-high-waisted-tummy-control-side-pocket-shaping-yoga-ultrasculpt-slight-flare-leggings-10-642'] = E(
    extra_flags=["feature tags list both 'Bootcut' and 'Skinny'", "pockets missing from feature tags although override/handle say pocket", HC_TM('SoCinched', 'in handle')],
    waist_rise=['High'], pants_length_type=['Long'], fit=['Other'], activity=['Yoga', 'Pilates'],
    activewear_clothing_features=[FW, BD, CO, BC], leggings_waistband_style=[XV], pocket_type=['Side pockets'], fabric=['Nylon'],
    custom_product_line='UltraSculpt', custom_legging_style=['High-Waisted', 'Bootcut', 'Pocket'],
    custom_legging_benefits=['Tummy Control', 'Shaping', 'High Stretch'],
    evidence="title: 'UltraSculpt™ Bootcut'; tags: 'V-Shaped Waistband','Yoga & Pilates','Long Length','High-waisted','Bootcut','High Stretch','Four-Way Stretch','Skinny'; materials '68% nylon and 32% elastane'; " + US_FF_EV + "; pdp_title_override 'Tummy Control Pocket Shaping Yoga Bootcut'; handle 'side-pocket', 'slight-flare'. Fit 'Other' because bootcut has no taxonomy value (tag 'Skinny' ignored as contradictory).",
    confidence='medium',
    needs_human_check=["Fit 'Other' for bootcut; remove the conflicting 'Skinny' tag", HC_V, "Side pockets from handle/override only", US_TM, HC_DEMO])

SPEC['celeste-socinched-high-waisted-butt-lifting-tummy-control-side-pocket-shaping-yoga-ultrasculpt-bootcut-leggings-10-771'] = E(
    extra_flags=["feature tags list both 'Bootcut' and 'Skinny'", HC_TM('SoCinched', 'in handle')],
    waist_rise=['High'], pants_length_type=['Long'], fit=['Other'], activity=['Yoga', 'Pilates'],
    activewear_clothing_features=[FW, BD, CO, BC], leggings_waistband_style=[XV], pocket_type=['Side pockets'], fabric=['Nylon'],
    custom_product_line='UltraSculpt', custom_legging_style=['High-Waisted', 'Scrunch Butt', 'Bootcut', 'Pocket'],
    custom_legging_benefits=['Butt Lifting', 'Tummy Control', 'Shaping', 'High Stretch'],
    evidence="title: 'UltraSculpt™ Scrunch Bootcut'; tags: 'V-Shaped Waistband','Side Pockets','Yoga & Pilates','Long Length','High-waisted','Bootcut','High Stretch','Four-Way Stretch','Skinny'; materials '68% nylon and 32% elastane'; " + US_FF_EV + "; pdp_title_override 'Scrunch Butt Lifting Tummy Control Pocket Shaping Yoga Bootcut'.",
    confidence='high',
    needs_human_check=["Fit 'Other' for bootcut; remove the conflicting 'Skinny' tag", HC_V, US_TM, HC_DEMO])

SPEC['celeste-high-waisted-side-pocket-shaping-training-capri-leggings'] = E(
    extra_flags=["materials '70% nylon and 30% elastane' differ from the rest of UltraSculpt (68/32) - confirm"],
    waist_rise=['High'], pants_length_type=['Capri'], fit=['Skinny leg'], activity=['Yoga', 'Pilates', 'Running'],
    activewear_clothing_features=[FW, BD, CO, BC], pocket_type=['Side pockets'], fabric=['Nylon'],
    custom_product_line='UltraSculpt', custom_legging_style=['High-Waisted', 'Capri', 'Pocket'],
    custom_legging_benefits=['Tummy Control', 'Shaping', 'High Stretch', 'Medium Support'],
    evidence="title: 'UltraSculpt™ Capri'; tags: 'Medium Support','Shaping','Flat Waist','Side Pockets','Training','Capri Length','High-waisted','Skinny','High Stretch','Four-Way Stretch'; materials '70% nylon and 30% elastane'; " + US_FF_EV + "; highlights 'Tummy Control Without the Squeeze', 'two side pockets'; collections yoga-pilates, running-workout.",
    confidence='high',
    needs_human_check=[HC_TRAIN, HC_FLAT, US_TM, HC_DEMO])

SPEC['celeste-socinched-high-waisted-butt-lifting-tummy-control-side-pocket-shaping-capri-training-ultrasculpt-leggings-10-660'] = E(
    extra_flags=[HC_TM('SoCinched', 'in handle')],
    waist_rise=['High'], pants_length_type=['Capri'], fit=['Skinny leg'], activity=['Yoga', 'Pilates', 'Running'],
    activewear_clothing_features=[FW, BD, CO, BC], pocket_type=['Side pockets'], fabric=['Nylon'],
    custom_product_line='UltraSculpt', custom_legging_style=['High-Waisted', 'Scrunch Butt', 'Capri', 'Pocket'],
    custom_legging_benefits=['Butt Lifting', 'Tummy Control', 'Shaping', 'High Stretch', 'Medium Support'],
    evidence="title: 'UltraSculpt™ Scrunch Capri'; tags: 'Medium Support','Shaping','Flat Waist','Side Pockets','Training','Capri Length','High-waisted','Skinny','High Stretch','Four-Way Stretch'; materials '68% nylon and 32% elastane'; " + US_FF_EV + "; pdp_title_override 'Scrunch Butt Lifting Tummy Control Pocket Shaping Capri Training'; collections yoga-pilates, running-workout.",
    confidence='high',
    needs_human_check=[HC_TRAIN, HC_FLAT, US_TM, HC_DEMO])

SPEC['ultrasculpt-pedal-pusher'] = E(
    waist_rise=['High'], pants_length_type=['Capri'], fit=['Skinny leg'], activity=['Yoga', 'Pilates'],
    activewear_clothing_features=[FW, BD, CO, BC], leggings_waistband_style=[XV], pocket_type=['Side pockets'], fabric=['Nylon'],
    custom_product_line='UltraSculpt', custom_legging_style=['High-Waisted', 'Pedal Pusher', 'Pocket'],
    custom_legging_benefits=['Tummy Control', 'Shaping', 'High Stretch', 'Medium Support'],
    evidence="title: 'UltraSculpt™ Pedal Pusher'; tags: 'Medium Support','V-Shaped Waistband','Side Pockets','Yoga & Pilates','Pedal Pushers','High-waisted','Skinny','High Stretch','Four-Way Stretch'; materials '68% nylon and 32% elastane'; " + US_FF_EV + "; pdp_title_override 'Tummy Control Pedal Pusher Yoga Leggings with Pockets'.",
    confidence='high',
    needs_human_check=["'Pedal Pushers' mapped to 'Capri' (could be 'Knee' depending on hem point)", HC_V, US_TM, HC_DEMO])

SPEC['ultrasculpt-leopard-legging'] = E(
    waist_rise=['High'], pants_length_type=['Cropped'], fit=['Skinny leg'], activity=['Yoga', 'Pilates', 'Running'],
    activewear_clothing_features=[FW, BD], leggings_waistband_style=[XV], pocket_type=['Side pockets'], fabric=['Nylon'], pattern=['Animal'],
    custom_product_line='UltraSculpt', custom_legging_style=['High-Waisted', '7/8', 'Pocket'],
    custom_legging_benefits=['Tummy Control', 'Shaping', 'Medium Support'],
    evidence="title: 'UltraSculpt™ Leopard Legging'; tags: 'Medium Support','V-Shaped Waistband','Side Pockets','Training','Leopard Print','7/8 Length','High-waisted','Skinny','Medium Stretch','Four-Way Stretch'; materials '68% nylon and 32% elastane'; highlights 'Breathable, sweat-absorbing fabric', 'Triple-layer tummy control waistband that shapes', 'Classic leopard print', 'two side pockets'; collections yoga-pilates, running-workout. 'Leopard Print' -> Pattern 'Animal'.",
    confidence='high',
    needs_human_check=[HC_7_8, HC_V, HC_TRAIN, US_TM, HC_DEMO])

SPEC['ultrasculpt-ruched-legging'] = E(
    waist_rise=['High'], pants_length_type=['Cropped'], fit=['Skinny leg'], activity=['Yoga', 'Pilates'],
    activewear_clothing_features=[FW, BD, CO, BC], leggings_waistband_style=[XV], pocket_type=['Side pockets'], fabric=['Nylon'],
    custom_product_line='UltraSculpt', custom_legging_style=['High-Waisted', 'Ruched', '7/8', 'Pocket'],
    custom_legging_benefits=['Butt Lifting', 'Tummy Control', 'Shaping', 'High Stretch'],
    evidence="title: 'UltraSculpt™ Ruched Legging'; tags: 'V-Shaped Waistband','Side Pockets','Yoga & Pilates','7/8 Length','High-waisted','Skinny','High Stretch','Four-Way Stretch'; materials '68% nylon and 32% elastane'; " + US_FF_EV + "; pdp_title_override 'Tummy Control Butt Lifting Ruched Pocket Shaping Yoga'; collection butt-lifting-leggings.",
    confidence='high',
    needs_human_check=["If the ruching is on the seat, also add 'Scrunch Butt' (Gymshark files ruched-bum under Scrunch Butt Leggings)", HC_7_8, HC_V, US_TM, HC_DEMO])

SPEC['ultrasculpt-lace-flare'] = E(
    waist_rise=['High'], pants_length_type=['Long'], fit=['Other'], activity=['Yoga', 'Pilates'],
    activewear_clothing_features=[FW, BD, CO, BC], leggings_waistband_style=[XV], pocket_type=['Back pockets'], fabric=['Nylon'], pattern=['Lace'],
    custom_product_line='UltraSculpt', custom_legging_style=['High-Waisted', 'Flare', 'Lace', 'Pocket'],
    custom_legging_benefits=['Tummy Control', 'Shaping', 'High Stretch', 'Medium Support'],
    evidence="title: 'UltraSculpt™ Lace Flare'; tags: 'Medium Support','V-Shaped Waistband','Back Waistband Pocket','Lace','Yoga & Pilates','Floor Length','High-waisted','Flare','High Stretch','Four-Way Stretch'; materials '68% nylon and 32% elastane'; " + US_FF_EV + "; pdp_title_override 'Tummy Control Contrast Lace Yoga Flare Leggings with Pocket'. Fit 'Other' = flare (no taxonomy flare value).",
    confidence='high',
    needs_human_check=["Fit 'Other' used for flare", HC_BACKWB, HC_V, US_TM, HC_DEMO])

SPEC['celeste-socinched-high-waisted-tummy-control-crossover-back-fleece-running-leggings-with-pockets-10-815'] = E(
    extra_flags=[HC_TM('SoCinched', 'in handle')],
    waist_rise=['High'], pants_length_type=['Cropped'], fit=['Skinny leg'], activity=['Running', 'Yoga', 'Pilates'],
    activewear_clothing_features=[FW, BD, CO, MW], leggings_waistband_style=[XV], pocket_type=['Side pockets'], fabric=['Nylon', 'Fleece'],
    custom_product_line='UltraSculpt', custom_legging_style=['High-Waisted', 'Thermal', 'Crossover Waist', '7/8', 'Pocket'],
    custom_legging_benefits=['Tummy Control', 'Shaping', 'Medium Support', 'Warmth'],
    evidence="title: 'UltraSculpt™ Thermal Legging'; tags: 'Medium Support','Flat Waist','Side Pockets','Crossover','Running','7/8 Length','High-waisted','Skinny','Medium Stretch','Four-Way Stretch'; materials '73% nylon and 27% elastane'; fabric_title 'Warmth that sculpts, Celeste UltraSculpt Heat'; pdp_fabric_features 'Brushed interior for added warmth','Compression for shaping','Moisture-wicking','Breathable'; pdp_title_override 'Tummy Control Crossover Back Fleece Running Leggings with Pockets'; collections running-workout, yoga-pilates, crossover-leggings.",
    confidence='medium',
    needs_human_check=["Fabric 'Fleece' from 'Back Fleece' in override + handle 'fleece' (materials list only nylon/elastane) - confirm brushed-fleece interior", "Crossover is at the back ('Crossover Back') - confirm 'Crossover (V-shaped)' / 'Crossover Waist' is how you want it filtered", HC_7_8, US_TM, HC_DEMO])

# ---------------- Breeze ----------------
SPEC['celeste-body-shaping-crossover-pocket-leggings-7-8'] = E(
    extra_flags=[HC_TM('SoftlyZero', 'fabric_title / pdp_brand_name / pdp_title_override')],
    waist_rise=['High'], pants_length_type=['Cropped'], fit=['Skinny leg'], activity=['Yoga', 'Pilates'],
    activewear_clothing_features=[FW, MW, UV], leggings_waistband_style=[XV], pocket_type=['Side pockets'], fabric=['Nylon'], pattern=['Solid'],
    custom_product_line='Breeze', custom_legging_style=['High-Waisted', 'Crossover Waist', '7/8', 'Pocket'],
    custom_legging_benefits=['Shaping', 'High Stretch', 'Lightweight'],
    evidence="title: 'Breeze™ Crossover Legging'; tags: 'Crossover Waist','Side Pockets','Crossover','Yoga & Pilates','7/8 Length','High-waisted','Skinny','High Stretch','Four-Way Stretch'; materials '85% nylon and 15% elastane'; fabric_title 'Soft and Light, SoftlyZero™ Fabric'; description 'moisture-wicking fabric and built-in UV defense'; pdp_title_override 'Crossover Pocket Plain Leggings-UPF50+' ('Plain' -> Pattern 'Solid'); handle 'body-shaping'.",
    confidence='high',
    needs_human_check=[HC_UV, "'Shaping' only from handle 'body-shaping'", "'Lightweight' from fabric_title 'Soft and Light'", HC_7_8, HC_DEMO])

SPEC['celeste-softlyzero-high-waisted-crossover-contrast-lace-yoga-7-8-leggings-upf50'] = E(
    extra_flags=[HC_TM('SoftlyZero', 'handle / fabric_title / pdp_brand_name')],
    waist_rise=['High'], pants_length_type=['Cropped'], fit=['Skinny leg'], activity=['Yoga', 'Pilates'],
    activewear_clothing_features=[FW, BD, UV], leggings_waistband_style=[XV], pocket_type=['Back pockets'], fabric=['Nylon'], pattern=['Lace'],
    custom_product_line='Breeze', custom_legging_style=['High-Waisted', 'Crossover Waist', 'Lace', '7/8', 'Pocket'],
    custom_legging_benefits=['High Stretch'],
    evidence="title: 'Breeze™ Lace Legging'; tags: 'Crossover Waist','Back Waistband Pocket','Crossover','Lace','Yoga & Pilates','7/8 Length','High-waisted','Skinny','High Stretch','Four-Way Stretch'; materials '85% nylon and 15% elastane'; pdp_fabric_features 'Buttery soft','Four-way stretch','Breathable'; highlights 'delicate lace trim', 'The back pockets'; pdp_title_override 'Contrast Lace Pocket Yoga Leggings-UPF50+'; handle 'upf50'.",
    confidence='high',
    needs_human_check=[HC_UV, HC_BACKWB, HC_7_8, HC_DEMO])

SPEC['celeste-high-waisted-crossover-back-pocket-lace-flare-yoga-leggings-10-648'] = E(
    extra_flags=["title says 'Flare' but feature tags say 'Bootcut' and 'Skinny'", 'pockets missing from feature tags although handle/override say pocket'],
    waist_rise=['High'], pants_length_type=['Long'], fit=['Other'], activity=['Yoga', 'Pilates'],
    activewear_clothing_features=[FW], leggings_waistband_style=[XV], pocket_type=['Back pockets'], fabric=['Nylon'], pattern=['Lace'],
    custom_product_line='Breeze', custom_legging_style=['High-Waisted', 'Crossover Waist', 'Flare', 'Lace', 'Pocket'],
    custom_legging_benefits=[],
    evidence="title: 'Breeze™ Lace Flare'; tags: 'Crossover Waist','Yoga & Pilates','Floor Length','High-waisted','Bootcut','Medium Stretch','Four-Way Stretch','Skinny'; materials '89% nylon and 11% elastane'; highlights 'delicate lace trim', 'cross-over waistband', 'Flare silhouette'; pdp_title_override 'Crossover Pocket Contrast Lace Flare Yoga'; handle 'crossover-back-pocket-lace-flare'.",
    confidence='medium',
    needs_human_check=["Back pockets from handle 'back-pocket' only", "Fit 'Other' for flare; fix Bootcut/Skinny tag conflict", HC_TM('SoftlyZero', 'pdp_brand_name / override'), HC_DEMO])

# ---------------- Denim ----------------
DENIM_FF = "pdp_fabric_features 'Four-way stretch','Breathable','Lightweight'; materials '59% cotton, 30% polyester and 11% elastane'; fabric_title 'Celeste Flex™ Denim'"
FLEX_TM = "Line name 'Flex': pdp_title_override reads 'Halara Flex™' - confirm naming rights"
DENIM_FLAGS = ["not in the 'leggings' collection (only denim/denim-leggings/skinny-jeans/high-waisted-jeans)"]

SPEC['celeste-high-waisted-back-side-pocket-denim-casual-leggings'] = E(
    extra_flags=DENIM_FLAGS, proposed_category=CAT_PANTS_LEG,
    waist_rise=['High'], fit=['Skinny leg'], activewear_clothing_features=[FW, BD], pocket_type=['Back pockets'], fabric=['Denim', 'Cotton'],
    custom_product_line='Flex', custom_legging_style=['High-Waisted', 'Denim', 'Pocket'],
    custom_legging_benefits=['High Stretch', 'Lightweight'],
    evidence="title: 'Flex™ Denim Legging'; tags: 'Flat Waist','Back Pockets','Pull-on','Casual','High-waisted','Skinny','High Stretch','Four-Way Stretch'; " + DENIM_FF + "; description 'Up to 2x side stretch'. designed_for 'Gym' ignored (tag 'Casual'); no length tag.",
    confidence='high',
    needs_human_check=[HC_CASUALCAT, 'Pants length not stated - add a length tag', "Handle says 'back-side-pocket' but tags only list 'Back Pockets'", FLEX_TM, HC_DEMO])

SPEC['celeste-high-waisted-back-side-pocket-stretchy-knit-denim-capri-casual-leggings'] = E(
    extra_flags=DENIM_FLAGS, proposed_category=CAT_PANTS_LEG,
    waist_rise=['High'], pants_length_type=['Capri'], fit=['Skinny leg'], activewear_clothing_features=[FW, BD], pocket_type=['Back pockets'], fabric=['Denim', 'Cotton'],
    custom_product_line='Flex', custom_legging_style=['High-Waisted', 'Denim', 'Capri', 'Pocket'],
    custom_legging_benefits=['Lightweight'],
    evidence="title: 'Denim Capri Legging'; tags: 'Flat Waist','Back Pockets','Pull-on','Casual','Capri Length','High-waisted','Skinny'; " + DENIM_FF + "; pdp_brand_name 'Celeste L'Amour Flex'.",
    confidence='high',
    needs_human_check=[HC_CASUALCAT, "custom_product_line 'Flex' taken from fabric_title/pdp_brand_name (title has no line)", FLEX_TM, HC_DEMO])

SPEC['luxe-denim-legging'] = E(
    extra_flags=DENIM_FLAGS, proposed_category=CAT_PANTS_LEG,
    waist_rise=['High'], pants_length_type=['Cropped'], fit=['Skinny leg'], activewear_clothing_features=[FW, BD], pocket_type=['Back pockets', 'Side pockets'], fabric=['Denim', 'Cotton'],
    custom_product_line='Luxe Denim', custom_legging_style=['High-Waisted', 'Denim', '7/8', 'Pocket'],
    custom_legging_benefits=['High Stretch', 'Lightweight'],
    evidence="title: 'Luxe Denim Legging'; tags: 'Flat Waist','Back Pockets','Side Pockets','Pull-on','Casual','Faded','7/8 Length','High-waisted','Skinny','High Stretch','Four-Way Stretch'; " + DENIM_FF + ".",
    confidence='high',
    needs_human_check=[HC_CASUALCAT, "Line 'Luxe Denim' from title, but pdp_brand_name is 'Celeste L'Amour Flex' and fabric is Flex™ Denim - decide whether it belongs under 'Flex'", "Tag 'Faded' has no Pattern value", HC_7_8, HC_DEMO])

SPEC['celeste-crossover-pocket-washed-stretchy-knit-denim-casual-leggings'] = E(
    extra_flags=DENIM_FLAGS, proposed_category=CAT_PANTS_LEG,
    waist_rise=['High'], fit=['Skinny leg'], activewear_clothing_features=[FW, BD], leggings_waistband_style=[XV], pocket_type=['Side pockets'], fabric=['Denim', 'Cotton'],
    custom_product_line='Flex', custom_legging_style=['High-Waisted', 'Denim', 'Crossover Waist', 'Pocket'],
    custom_legging_benefits=['Lightweight'],
    evidence="title: 'Crossover Denim Legging'; tags: 'Crossover Waist','Side Pockets','Crossover','Pull-on','Casual','High-waisted','Skinny'; " + DENIM_FF + "; pdp_title_override 'Crossover Pocket Washed Denim Work'.",
    confidence='high',
    needs_human_check=[HC_CASUALCAT, "custom_product_line 'Flex' taken from fabric_title/pdp_brand_name", 'Pants length not stated', FLEX_TM, HC_DEMO])

# ---------------- Misc actives ----------------
SPEC['celeste-breezefulhighwaistedpleated2-in-1contrastmeshquickdrydancestirrupskirtedleggingswithpockets-10-743'] = E(
    extra_flags=["description care says 'Iron low heat' but care metafield says 'Do not iron'", HC_TM('Breezeful', 'handle / fabric_title / pdp_brand_name')],
    waist_rise=['High'], pants_length_type=['Cropped'], fit=['Skinny leg'], activity=['Dancing'],
    activewear_clothing_features=[FW, BD, MP, QD], pocket_type=['Back pockets', 'Side pockets'], fabric=['Polyester', 'Mesh'],
    custom_product_line='', custom_legging_style=['High-Waisted', 'Skirted', 'Mesh', '7/8', 'Pocket'],
    custom_legging_benefits=['High Stretch', 'Lightweight'],
    evidence="title: 'Skirted Dance Legging'; tags: 'Flat Waist','Back Waistband Pocket','Side Pocket','Breathable Mesh','Pleated','Dance','7/8 Length','High-waisted','High Stretch','Four-Way Stretch','Skinny'; materials '85% polyester and 15% elastane'; fabric_title 'Ultra Lightweight, Breezeful™ Fabric'; pdp_fabric_features 'Quick-drying','Ultra lightweight','Breathable'; pdp_title_override 'Pleated 2-in-1 Contrast Mesh Quick Dry Dance Stirrup Skirted Leggings with Pockets'; collection dance. 'Dance' -> 'Dancing'.",
    confidence='high',
    needs_human_check=["No Celeste line in title ('Breezeful™' is a fabric name, not the Breeze™ line) - left blank", "Override mentions 'Stirrup' - if it has foot straps consider Pants length 'Footed' instead of 'Cropped'", HC_BACKWB, HC_DEMO])

SPEC['celeste-high-waisted-back-pocket-flare-yoga-leggings'] = E(
    extra_flags=["feature tags list both 'Flare' and 'Skinny'", "pdp_brand_name 'DayStretch™' while sibling products are retitled 'Motion™' - naming inconsistent"],
    waist_rise=['High'], pants_length_type=['Long'], fit=['Other'], activity=['Yoga', 'Pilates'],
    activewear_clothing_features=[FW, HP], pocket_type=['Back pockets', 'Hidden pockets'], fabric=['Polyester'],
    custom_product_line='Motion', custom_legging_style=['High-Waisted', 'Flare', 'Pocket'],
    custom_legging_benefits=['High Stretch', 'Wrinkle Resistant'],
    evidence="title: 'Pocket Flare Legging'; tags: 'Flat Waist','Back Pockets','Yoga & Pilates','Floor Length','High-waisted','Flare','High Stretch','Four-Way Stretch','Skinny'; materials '79% polyester and 21% elastane'; highlights 'Wrinkle Resistant & Easy Care', 'Hidden back pockets', 'Flare silhouette'; pdp_brand_name 'Celeste L'Amour DayStretch™' (same as Motion™ Flare/Cargo/Mesh, same '2x horizontal stretch;1.6x vertical stretch' text).",
    confidence='medium',
    needs_human_check=["custom_product_line 'Motion' inferred: title has no line, but pdp_brand_name, materials and stretch text match the Motion™ products", "Fit 'Other' for flare; remove conflicting 'Skinny' tag", HC_FLAT, HC_DEMO])

SPEC['celeste-highwaisteddrawstringstripedyogaleggingswithpockets-10-764'] = E(
    waist_rise=['High'], pants_length_type=['Cropped'], fit=['Skinny leg'], activity=['Yoga', 'Pilates'],
    activewear_clothing_features=[FW, MW, BD, AW], leggings_waistband_style=['Drawstring'], pocket_type=['Side pockets'], fabric=['Polyester'], pattern=['Striped'],
    custom_product_line='', custom_legging_style=['High-Waisted', '7/8', 'Pocket'],
    custom_legging_benefits=[],
    evidence="title: 'Striped Yoga Legging'; tags: 'Flat Waist','Side Pockets','Drawstring','Yoga & Pilates','Striped','7/8 Length','High-waisted','Skinny','Four-Way Stretch'; materials '79% polyester and 21% elastane'; highlights 'Stretchy, Breathable Fabric', 'Moisture-wicking fabric', 'drawstring waistband allows for a comfy, customizable fit', 'horizontal stripes', 'two side pockets'.",
    confidence='high',
    needs_human_check=["Some colourways ('Burgundy Wine', 'Iron Gray', 'Deep Pine Green', 'Camo Olive Green', 'Zebra Ripple') may not be stripes - Pattern is best set per variant", 'No Celeste line in title - left blank', HC_7_8, HC_DEMO])

SPEC['celeste-highwaistedsheen78leggingswithpockets-10-769'] = E(
    waist_rise=['High'], pants_length_type=['Cropped'], fit=['Skinny leg'], activity=['Hiking'],
    activewear_clothing_features=[FW], pocket_type=['Side pockets'], fabric=['Polyester'],
    custom_product_line='Sheen', custom_legging_style=['High-Waisted', '7/8', 'Pocket'],
    custom_legging_benefits=['Medium Support'],
    evidence="title: 'Sheen 7/8 Legging'; tags: 'Medium Support','Flat Waist','Flap Pocket','Side Pockets','Decorative Buttons','Hiking','7/8 Length','High-waisted','Skinny','Medium Stretch','Four-Way Stretch'; materials '77% polyester and 23% elastane'. 'Flap Pocket' has no exact Pocket type value.",
    confidence='high',
    needs_human_check=["Activity 'Hiking' from tag only (no yoga/running collections)", HC_7_8, HC_FLAT, HC_DEMO])

SPEC['celeste-high-rise-crossover-flare-full-length-leggings'] = E(
    extra_flags=["pdp_brand_name 'DayStretch™' vs title 'Motion™' - naming inconsistent"],
    waist_rise=['High'], pants_length_type=['Long'], fit=['Slim'], activity=['Yoga', 'Pilates'],
    activewear_clothing_features=[FW], leggings_waistband_style=[XV], pocket_type=['No pockets'], fabric=['Polyester'],
    custom_product_line='Motion', custom_legging_style=['High-Waisted', 'Crossover Waist', 'Flare'],
    custom_legging_benefits=['High Stretch', 'Wrinkle Resistant'],
    evidence="title: 'Motion™ Flare Legging'; tags: 'Crossover Waist','Crossover','Yoga & Pilates','Floor Length','High-waisted','Flare','High Stretch','Four-Way Stretch','Slim Fit'; materials '79% polyester and 21% elastane'; highlights '2x horizontal stretch;1.6x vertical stretch', 'Wrinkle Resistant & Easy Care', 'cross-over waistband', 'Flare silhouette'. 'Slim Fit' -> 'Slim'.",
    confidence='high',
    needs_human_check=[HC_NOPOCKET, "Fit 'Slim' (stated) although the leg is flared", HC_DEMO])

SPEC['celeste-patitoff-2-0-pet-hair-resistant-high-waisted-crossover-side-pocket-yoga-leggings'] = E(
    extra_flags=[HC_TM('Patitoff', 'handle / fabric_title / pdp_brand_name / override')],
    waist_rise=['High'], pants_length_type=['Cropped'], fit=['Skinny leg'], activity=['Yoga', 'Pilates'],
    activewear_clothing_features=[FW, BD], leggings_waistband_style=[XV], pocket_type=['Side pockets'], fabric=['Nylon'],
    custom_product_line='Pet-Proof', custom_legging_style=['High-Waisted', 'Crossover Waist', '7/8', 'Pocket'],
    custom_legging_benefits=['Pet Hair Resistant', 'High Stretch'],
    evidence="title: 'Pet-Proof Legging'; tags: 'Crossover Waist','Side Pockets','Crossover','Yoga & Pilates','7/8 Length','High-waisted','Skinny','High Stretch','Four-Way Stretch'; materials '78% nylon and 22% elastane'; fabric_title 'Pet Hair Resistant, Patitoff™ 2.0 Fabric'; pdp_fabric_features 'Pet hair resistant','Four-way stretch','Breathable'.",
    confidence='high',
    needs_human_check=["'Pet Hair Resistant' is a performance claim - keep only with Celeste's own test evidence", HC_7_8, HC_DEMO])

SPEC['celeste-high-rise-back-pocket-skinny-pants'] = E(
    extra_flags=["handle says 'skinny-pants' (not leggings)", "pdp_brand_name 'DayStretch™' vs title 'Motion™' - naming inconsistent"],
    waist_rise=['High'], pants_length_type=['Cropped'], fit=['Skinny leg'], activity=['Yoga', 'Pilates'],
    activewear_clothing_features=[FW], pocket_type=['Back pockets', 'Cargo pockets', 'Side pockets'], fabric=['Polyester'],
    custom_product_line='Motion', custom_legging_style=['High-Waisted', 'Cargo', '7/8', 'Pocket'],
    custom_legging_benefits=['High Stretch', 'Wrinkle Resistant'],
    evidence="title: 'Motion™ Cargo Legging'; tags: 'Flat Waist','Back Pockets','Cargo Pockets','Flap Pocket','Side Pockets','Cargo','Yoga & Pilates','7/8 Length','High-waisted','Skinny','High Stretch','Four-Way Stretch'; materials '79% polyester and 21% elastane'; highlights 'Wrinkle Resistant & Easy Care', 'cargo pockets', 'two side pockets'.",
    confidence='high',
    needs_human_check=[HC_7_8, HC_FLAT, HC_DEMO])

SPEC['celeste-ecocloudful-fabric-high-waisted-crossover-contrast-mesh-adjustable-buckle-yoga-7-8-leggings'] = E(
    extra_flags=["handle says 'adjustable-buckle' but pdp_title_override says 'Decorative Buckle' - 'Adjustable waistband' NOT applied", "pdp_brand_name 'DayStretch™' vs title 'Motion™' - naming inconsistent", HC_TM('Cloudful', "handle 'ecocloudful-fabric'")],
    waist_rise=['High'], pants_length_type=['Cropped'], fit=['Skinny leg', 'Slim'], activity=['Yoga', 'Pilates'],
    activewear_clothing_features=[FW, MP, BD], leggings_waistband_style=[XV], pocket_type=['No pockets'], fabric=['Polyester', 'Mesh'],
    custom_product_line='Motion', custom_legging_style=['High-Waisted', 'Crossover Waist', 'Mesh', '7/8'],
    custom_legging_benefits=['High Stretch'],
    evidence="title: 'Motion™ Mesh Legging'; tags: 'Crossover Waist','Crossover','Breathable Mesh','Buckle','Yoga & Pilates','7/8 Length','High-waisted','Skinny','High Stretch','Four-Way Stretch','Slim Fit'; materials '79% polyester and 21% elastane'; pdp_title_override 'Crossover Contrast Mesh Decorative Buckle Yoga Leggings'.",
    confidence='high',
    needs_human_check=[HC_NOPOCKET, "Tags list both 'Skinny' and 'Slim Fit' - both kept", HC_7_8, HC_DEMO])

# ---------------- Seamless ----------------
SPEC['celeste-seamless-flow-high-waisted-ruched-7-8-yoga-leggings'] = E(
    waist_rise=['High'], pants_length_type=['Cropped'], fit=['Skinny leg'], activity=['Yoga', 'Pilates'],
    activewear_clothing_features=[SL], leggings_waistband_style=['Seamless'], pocket_type=['No pockets'], fabric=['Nylon'],
    custom_product_line='Seamless', custom_legging_style=['High-Waisted', 'Seamless', 'Ruched', '7/8'],
    custom_legging_benefits=[],
    evidence="title: 'Seamless™ 7/8 Legging'; tags: 'Flat Waist','Yoga & Pilates','High-waisted','Skinny','Skin-friendly'; materials '90% nylon and 10% elastane'; pdp_title_override 'OneForm Seamless Flow High Waisted Ruched 7/8 Yoga Leggings'; handle 'seamless-flow-high-waisted-ruched-7-8'; collection seamless-flow-leggings.",
    confidence='medium',
    needs_human_check=["'Seamless' feature/waistband assumed from 'Seamless Flow' in override/handle - confirm seamless-knit construction (not just a line name)", HC_NOPOCKET, "Length from title/override '7/8' (no length tag)", HC_DEMO])

SPEC['celeste-high-rise-plain-full-length-leggings-2'] = E(
    extra_flags=['sizes XS-L only (no XL) unlike the rest of the range'],
    waist_rise=['High'], pants_length_type=['Long'], fit=['Skinny leg'], activity=['Yoga', 'Pilates'],
    activewear_clothing_features=[SL], leggings_waistband_style=['Seamless'], pocket_type=['No pockets'], fabric=['Nylon'], pattern=['Solid'],
    custom_product_line='Seamless', custom_legging_style=['High-Waisted', 'Seamless', 'Ruched'],
    custom_legging_benefits=['Medium Support'],
    evidence="title: 'Seamless™ Ruched Legging'; tags: 'Medium Support','Flat Waist','Yoga & Pilates','High-waisted','Skinny'; materials '90% nylon and 10% elastane'; pdp_title_override 'OneForm Seamless Flow High Waisted Ruched Plain Leggings' ('Plain' -> 'Solid'); handle 'high-rise-plain-full-length'.",
    confidence='medium',
    needs_human_check=["Pants length 'Long' from handle 'full-length' only", "'Seamless' feature/waistband from 'Seamless Flow' in override - confirm construction", HC_NOPOCKET, HC_DEMO])

SPEC['celeste-in-my-feels-peach-lifting-legging'] = E(
    extra_flags=[HC_TM('In My Feels', 'handle')],
    waist_rise=['High'], pants_length_type=['Cropped'], fit=['Skinny leg'], activity=['Yoga', 'Pilates'],
    activewear_clothing_features=[SL, BC, AC], leggings_waistband_style=['Seamless'], pocket_type=['No pockets'], fabric=['Nylon'], pattern=['Texture'],
    custom_product_line='Seamless', custom_legging_style=['High-Waisted', 'Scrunch Butt', 'Seamless', '7/8'],
    custom_legging_benefits=['Butt Lifting'],
    evidence="title: 'Seamless™ Scrunch Legging'; tags: 'Visually Butt-Lifting','Flat Waist','Yoga & Pilates','7/8 Length','High-waisted','Skinny'; materials '78% nylon and 22% elastane' / '60% nylon, 30% polyester and 10% elastane' (4 colours); highlights 'Seamless One-Piece Design', 'Hugs your curves and reduces seam friction', 'Visible Butt Lift', 'Stretchy ribbed fabric'; pdp_title_override 'Booty Scrunch'.",
    confidence='high',
    needs_human_check=["'Anti-chafing design' inferred from 'reduces seam friction'", "Pattern 'Texture' from 'ribbed fabric'", "Fabric 'Nylon' only; colours Ash Grey/Antarctica/Hydro/Bridal Rose also contain 30% polyester", HC_7_8, HC_DEMO])

# ---------------- Thermal / casual ----------------
SPEC['celeste-softlyzero-plush-thermal-high-waisted-tummy-control-side-pocket-workout-leggings-10-590'] = E(
    extra_flags=[HC_TM('SoftlyZero', 'handle / fabric_title / pdp_brand_name / override')],
    waist_rise=['High'], pants_length_type=['Cropped'], fit=['Skinny leg'], activity=['Running'],
    activewear_clothing_features=[FW, BD], pocket_type=['Side pockets'], fabric=['Polyester', 'Plush'],
    custom_product_line='Cloud', custom_legging_style=['High-Waisted', 'Thermal', '7/8', 'Pocket'],
    custom_legging_benefits=['Tummy Control', 'Medium Support', 'Warmth'],
    evidence="title: 'Cloud™ Thermal Legging'; tags: 'Medium Support','Flat Waist','Side Pockets','Training','7/8 Length','High-waisted','Skinny','Medium Stretch','Four-Way Stretch'; materials '72% polyester and 28% elastane'; fabric_title 'Soft and Warm, SoftlyZero™ Plush Thermal Fabric'; pdp_fabric_features 'Brushed interior for added warmth','Breathable','Four-way stretch'; pdp_title_override 'Plush Thermal High Waisted Tummy Control Pocket Workout'; collections running-workout, tummy-control-leggings.",
    confidence='high',
    needs_human_check=["Fabric 'Plush' from fabric_title 'Plush Thermal'", "Activity 'Running' from collection running-workout (tag says 'Training')", HC_7_8, HC_FLAT, HC_DEMO])

SPEC['celeste-socinchedhighwaistedtummycontrolstretchypufleece78skinnycasualleggingswithpockets-10-727'] = E(
    extra_flags=[HC_TM('SoCinched', 'in handle')], proposed_category=CAT_PANTS_LEG,
    waist_rise=['High'], pants_length_type=['Cropped'], fit=['Skinny leg'],
    activewear_clothing_features=[FW, HP], pocket_type=['Back pockets', 'Hidden pockets'], fabric=['Faux leather', 'Polyester', 'Fleece'],
    custom_product_line='', custom_legging_style=['High-Waisted', 'Faux Leather', '7/8', 'Pocket'],
    custom_legging_benefits=['Tummy Control', 'Shaping', 'Warmth'],
    evidence="title: 'Faux-Leather 7/8 Legging'; tags: 'Flat Waist','Back Pockets','Pull-on','Casual','7/8 Length','High-waisted','Skinny','Four-Way Stretch'; materials '98% polyester and 2% elastane'; highlights 'Textured faux leather', 'Fleece lining provides warmth', 'Triple-layer tummy control waistband that shapes', 'Hidden back pockets'; pdp_title_override 'Tummy Control Stretchy PU Fleece 7/8 Skinny Casual'. No activity (tag 'Casual').",
    confidence='high',
    needs_human_check=[HC_CASUALCAT, 'No Celeste line in title - left blank', HC_7_8, HC_DEMO])

SPEC['celeste-high-waisted-stretchy-pu-fleece-casual-leggings-with-pockets-10-852'] = E(
    proposed_category=CAT_PANTS_LEG,
    waist_rise=['High'], pants_length_type=['Cropped'], fit=['Skinny leg'],
    activewear_clothing_features=[FW], pocket_type=['Back pockets'], fabric=['Faux leather', 'Polyester', 'Fleece'],
    custom_product_line='', custom_legging_style=['High-Waisted', 'Faux Leather', '7/8', 'Pocket'],
    custom_legging_benefits=['Warmth'],
    evidence="title: 'Faux-Leather Legging'; tags: 'Flat Waist','Back Pockets','Seam Design','Pull-on','Casual','7/8 Length','High-waisted','Skinny','Four-Way Stretch'; materials '98% polyester and 2% elastane'; pdp_title_override 'High Waisted Stretchy PU Fleece Casual Leggings with Pockets'; handle 'pu-fleece'.",
    confidence='medium',
    needs_human_check=["'Fleece' and 'Warmth' from 'PU Fleece' in override/handle only - confirm fleece lining", "Title has no '7/8' but tag says '7/8 Length' - confirm vs the 'Faux-Leather 7/8 Legging'", HC_CASUALCAT, HC_7_8, HC_DEMO])

SPEC['celeste-socinched-high-waisted-tummy-control-decorative-button-back-zipper-pockets-herringbone-work-leggings-10-529'] = E(
    extra_flags=[HC_TM('SoCinched', 'in handle')], proposed_category=CAT_PANTS_LEG,
    waist_rise=['High'], pants_length_type=['Cropped'], fit=['Skinny leg'],
    activewear_clothing_features=[FW, BD], pocket_type=['Back pockets', 'Zippered pockets'], fabric=['Polyester'],
    custom_product_line='', custom_legging_style=['High-Waisted', '7/8', 'Pocket'],
    custom_legging_benefits=['Tummy Control', 'Shaping', 'Wrinkle Resistant'],
    evidence="title: 'Herringbone Work Legging'; tags: 'Shaping','Flat Waist','Back Pockets','Zip Pockets','Decorative Buttons','Work','7/8 Length','High-waisted','Skinny','Medium Stretch','Four-Way Stretch'; materials '76% polyester and 24% elastane'; fabric_title 'Stretchy and Wrinkle Resistant, Celeste Flex™ Luxe Fabric'; pdp_fabric_features 'Wrinkle-resistant','Breathable','Four-way stretch'; pdp_title_override 'Tummy Control Decorative Back Zipper Pockets Herringbone Work'. No activity (tag 'Work').",
    confidence='high',
    needs_human_check=["Pattern left empty: 'Herringbone' has no exact taxonomy value (closest 'Chevron' or 'Texture')", "No line in title; fabric is 'Flex™ Luxe' - decide whether to file under 'Flex'", HC_CASUALCAT, HC_7_8, HC_DEMO])

# ---------------- Live UltraSculpt scrunch legging (3 active listings) ----------------
US_LIVE_EV = ("description: 'high-rise contour waistband', 'butt-lifting scrunch seam and deep side pockets', 'tummy-control waistband', 'soft, breathable fabric stretches four ways', 'at the gym', 'Ankle-length fit'; "
              "feature_tags 'Tummy-Control Waistband','Butt-Lifting Scrunch','Four-Way Stretch','Deep Side Pockets'; designed_for 'Gym' -> Activity 'Other'; size guide 'Women's Size Guide', inseam_in '28'")
US_LIVE_HC = [HC_GYM, "Pants length 'Long' from 'Ankle-length fit' + 28\" inseam", "custom_inseam_length from size-guide metafield inseam_in '28' - confirm it applies to all sizes", 'Fabric/fit empty: no materials or fit tags on the listing - add materials', "Line name 'UltraSculpt': sibling listings carry 'Halara UltraSculpt™' override text - confirm naming rights", "Age group/Size type inferred; gender from 'Women's Size Guide'"]

SPEC[LIVE_US] = E(
    extra_flags=['ACTIVE near-duplicates: celeste-ultrasculpt™-...-training-leggings-copy and ...-training-leggings-lululemon (identical 18 colours, sizes, $39.95 price)'],
    waist_rise=['High'], pants_length_type=['Long'], activity=['Other'],
    activewear_clothing_features=[FW, BD], pocket_type=['Side pockets'],
    custom_product_line='UltraSculpt', custom_legging_style=['High-Waisted', 'Scrunch Butt', 'Pocket'],
    custom_legging_benefits=['Tummy Control', 'Butt Lifting'], custom_inseam_length='28"',
    evidence="title: 'UltraSculpt™ Leggings High Rise'; " + US_LIVE_EV + '. Proposed as the canonical listing of the three (clean handle, full description, earliest).',
    confidence='medium',
    needs_human_check=['Pick ONE canonical listing of the three identical UltraSculpt scrunch leggings (this one proposed)'] + US_LIVE_HC)

SPEC['celeste-ultrasculpt™-high-waisted-scrunch-butt-lifting-tummy-control-pocket-shaping-training-leggings-copy'] = E(
    include_in_leggings_filters=False,
    exclude_reason=f'ACTIVE duplicate of {LIVE_US} (identical 18 colours, sizes and $39.95 price) with an empty description - keep one listing in the leggings grid; values filled in case it is kept',
    waist_rise=['High'], activity=['Other'],
    pocket_type=[],
    custom_product_line='UltraSculpt', custom_legging_style=['High-Waisted', 'Scrunch Butt', 'Pocket'],
    custom_legging_benefits=['Butt Lifting', 'Tummy Control', 'Shaping'],
    evidence="title: 'UltraSculpt™ Scrunch Legging'; fit_features 'Flat Waist'; designed_for 'Gym' -> 'Other'; pdp_title_override 'L'Amour UltraSculpt™ High Waisted Scrunch Butt Lifting Tummy Control Pocket Shaping Training Leggings'. Description empty.",
    confidence='medium',
    needs_human_check=['If this URL is used in ads, keep it live but remove it from the leggings collection (or redirect to the canonical)', HC_GYM, 'Pocket type/length/fabric unstated (empty description)', HC_DEMO])

SPEC['lamour-ultrasculpt-high-waisted-scrunch-butt-lifting-tummy-control-pocket-shaping-training-leggings-lululemon'] = E(
    include_in_leggings_filters=False,
    exclude_reason=f'ACTIVE duplicate of {LIVE_US} (same description, feature tags, 18 colours, sizes and price)',
    waist_rise=['High'], pants_length_type=['Long'], activity=['Other'],
    activewear_clothing_features=[FW, BD], pocket_type=['Side pockets'],
    custom_product_line='UltraSculpt', custom_legging_style=['High-Waisted', 'Scrunch Butt', 'Pocket'],
    custom_legging_benefits=['Tummy Control', 'Butt Lifting'], custom_inseam_length='28"',
    evidence="title: 'UltraSculpt™ Leggings'; " + US_LIVE_EV + '.',
    confidence='medium',
    needs_human_check=['If this URL is an ad landing page, keep it live but out of the leggings collection; rename the handle (with redirect) to drop "lululemon"'] + US_LIVE_HC)

# ---------------- Packs ----------------
for h, line, n, sup in [
    ('sculpt-leggings-2-pack', 'Sculpt', 2, 'ultrasculpt-leggings-2-pack'),
    ('sculpt-leggings-3-pack', 'Sculpt', 3, 'ultrasculpt-leggings-3-pack'),
    ('sculpt-leggings-5-pack', 'Sculpt', 5, None),
    ('ultrasculpt-leggings-2-pack', 'UltraSculpt', 2, None),
    ('ultrasculpt-leggings-3-pack', 'UltraSculpt', 3, None),
    ('ultrasculpt-leggings-4-pack', 'UltraSculpt', 4, None),
]:
    fl = ["ACTIVE and in 'all' + 'avada-best-sellers' collections despite pack/hidden tag - make sure it is hidden from collection grids and search"]
    if line == 'Sculpt':
        fl.append('Sculpt packs look superseded by the UltraSculpt packs (created 3 days later)' + (f' - compare with {sup}' if sup else ''))
    fl.append("size option includes 'Mixed'" if line == 'Sculpt' else 'pack parent - size/colour chosen on the leggings page')
    SPEC[h] = E(
        include_in_leggings_filters=False,
        exclude_reason=f'{n}-pack bundle parent with no colour options (tags {", ".join(repr(t) for t in [x for x in prods if x["handle"] == h][0]["tags"])}) - not a filterable style',
        extra_flags=fl, proposed_category=CAT_LEG,
        size_type=[], target_gender=[], age_group=[],
        custom_product_line=line,
        evidence=f"title: '{[x for x in prods if x['handle'] == h][0]['title']}'; description '{n if line == 'Sculpt' else ['','','Two','Three','Four'][n]} pairs of {line}{'™' if line == 'UltraSculpt' else ''} Leggings'; no colour options.",
        confidence='high',
        needs_human_check=[])

# ---------------- assemble ----------------
STD = {'waist_rise': 'Waist rise', 'pants_length_type': 'Pants length type', 'fit': 'Fit', 'activity': 'Activity',
       'activewear_clothing_features': 'Activewear clothing features', 'leggings_waistband_style': 'Leggings waistband style',
       'pocket_type': 'Pocket type', 'size_type': 'Size type', 'fabric': 'Fabric', 'pattern': 'Pattern',
       'target_gender': 'Target gender', 'age_group': 'Age group'}

out = []
errors = []
for p in prods:
    h = p['handle']
    if h not in SPEC:
        errors.append('missing spec ' + h); continue
    s = SPEC[h]
    for k, attr in STD.items():
        for v in s[k]:
            if v not in allowed[attr]:
                errors.append(f'{h}: {k} value {v!r} not allowed')
        if len(set(s[k])) != len(s[k]):
            errors.append(f'{h}: dup in {k}')
    if s['custom_product_line'] and s['custom_product_line'] not in VOCAB['custom_product_line_values']:
        errors.append(f"{h}: line {s['custom_product_line']}")
    for v in s['custom_legging_style']:
        if v not in VOCAB['custom_legging_style_values']:
            errors.append(f'{h}: style {v}')
    for v in s['custom_legging_benefits']:
        if v not in VOCAB['custom_legging_benefits_values']:
            errors.append(f'{h}: benefit {v}')
    if not s['include_in_leggings_filters'] and not s['exclude_reason']:
        errors.append(f'{h}: missing exclude reason')
    flags = auto_flags(p) + [f for f in s['extra_flags'] if f not in auto_flags(p)]
    rec = {
        'handle': h, 'title': p['title'], 'status': p['status'],
        'include_in_leggings_filters': s['include_in_leggings_filters'], 'exclude_reason': s['exclude_reason'],
        'cleanup_flags': flags, 'proposed_category': s['proposed_category'],
    }
    for k in STD:
        rec[k] = s[k]
    rec.update({
        'custom_product_line': s['custom_product_line'], 'custom_legging_style': s['custom_legging_style'],
        'custom_legging_benefits': s['custom_legging_benefits'], 'custom_inseam_length': s['custom_inseam_length'],
        'evidence': s['evidence'], 'confidence': s['confidence'], 'needs_human_check': s['needs_human_check'],
    })
    out.append(rec)

used_lines = sorted({r['custom_product_line'] for r in out if r['custom_product_line']})
used_styles = {v for r in out for v in r['custom_legging_style']}
used_ben = {v for r in out for v in r['custom_legging_benefits']}
for v in VOCAB['custom_product_line_values']:
    if v not in used_lines: errors.append('unused line ' + v)
for v in VOCAB['custom_legging_style_values']:
    if v not in used_styles: errors.append('unused style ' + v)
for v in VOCAB['custom_legging_benefits_values']:
    if v not in used_ben: errors.append('unused benefit ' + v)

if errors:
    print('ERRORS:'); print('\n'.join(errors)); sys.exit(1)

def _count(sub):
    return sum(1 for r in out if any(sub in f for f in r['cleanup_flags']))
STORE_FINDINGS = {
    'active_products_with_Halara_pdp_title_override': [r['handle'] for r in out if r['status']=='ACTIVE' and any("starts with competitor brand 'Halara'" in f for f in r['cleanup_flags'])],
    'products_loading_assets_from_halaracdn_com': _count('halaracdn.com (competitor CDN)'),
    'products_whose_review_metafield_has_halaracdn_review_photos': [r['handle'] for r in out if any('ci.halaracdn.com' in f for f in r['cleanup_flags'])],
    'competitor_brand_in_handle_or_collection': ['handle ...-training-leggings-lululemon', "collection 'halara-ultrasculpt™-leggings' (title 'Halara UltraSculpt™ Leggings')"],
    'active_duplicate_listings': [LIVE_US, 'celeste-ultrasculpt™-high-waisted-scrunch-butt-lifting-tummy-control-pocket-shaping-training-leggings-copy', 'lamour-ultrasculpt-high-waisted-scrunch-butt-lifting-tummy-control-pocket-shaping-training-leggings-lululemon'],
    'note': 'These are outside the filter task but affect trademark/FTC exposure; review before publishing filter labels that reuse these names.',
}
doc = {
    'generated': '2026-09-14',
    'version': 'v1',
    'sources': ['shopify_filters/work/celeste_leggings_products.json', 'shopify_filters/work/allowed_values_activewear_leggings.json',
                'shopify_filters/store_snapshot/store_audit_raw.json (inventory, pdp_* metafields)', 'shopify_filters/store_snapshot/leggings_detail_raw.json (compare-at, existing category metafields)',
                'output/leggings_womens/csv/filter_panel.csv (Gymshark filter reference)'],
    'target_category': CAT_LEG,
    'mapping_rules': {
        'Waist rise': "'High-waisted' tag / 'High Waisted' or 'High Rise' in title -> High",
        'Pants length type': "'7/8 Length' -> Cropped; 'Capri Length' -> Capri; 'Pedal Pushers' -> Capri (check); 'Long Length'/'Floor Length'/'Ankle-length' -> Long; empty when not stated",
        'Fit': "'Skinny' -> Skinny leg; 'Slim Fit' -> Slim; Flare/Bootcut -> Other (tag 'Skinny' ignored when it contradicts Flare/Bootcut)",
        'Activity': "tags 'Yoga & Pilates' -> Yoga + Pilates, 'Running' -> Running, 'Dance' -> Dancing, 'Hiking' -> Hiking; Celeste collections yoga-pilates / running-workout / dance add the same values; 'Training'/'Gym' -> Other only when nothing else maps; 'Casual'/'Work' -> no activity (designed_for 'Gym' is a default on every product and was ignored when tags contradict it)",
        'Activewear clothing features': "'Four-Way Stretch' -> Four-way stretch; 'Breathable' -> Breathable design; 'Compression for shaping' / 'compression waistband' -> Compression; 'Curve-Hugging'/'Hugs your curves' -> Body contouring fit; 'Moisture-wicking' -> Moisture wicking; 'UPF50+'/'UV defense' -> UV protection; 'Quick-drying' -> Quick drying; 'Breathable Mesh'/'Contrast Mesh' -> Mesh panels; 'Seamless' construction -> Seamless; drawstring 'customizable fit' -> Adjustable waistband; 'Hidden back pockets' -> Hidden pockets. 'Sweat-absorbing' NOT mapped to Moisture wicking.",
        'Leggings waistband style': "'Crossover Waist' / 'V-Shaped Waistband' -> Crossover (V-shaped); 'Drawstring' -> Drawstring; seamless knit -> Seamless; 'Flat Waist' -> left empty (no exact value)",
        'Pocket type': "'Side Pockets'/'Deep Side Pockets' -> Side pockets; 'Back Pockets'/'Back Waistband Pocket' -> Back pockets; 'Cargo Pockets' -> Cargo pockets; 'Zip Pockets' -> Zippered pockets; 'Hidden back pockets' -> Back + Hidden pockets; No pockets only when no pocket tag AND not in pocket-leggings",
        'Fabric': "nylon + elastane -> Nylon; polyester + elastane -> Polyester; cotton/polyester/elastane 'Flex™ Denim' -> Denim + Cotton; faux leather / 'PU' -> Faux leather; fleece lining -> Fleece; 'Plush Thermal' -> Plush; mesh panels -> Mesh; Lycra never used (not stated)",
        'Pattern': "'Leopard Print' -> Animal; 'Striped' -> Striped; 'Lace' -> Lace; 'Plain' -> Solid; 'ribbed' -> Texture; otherwise empty (Solid not assumed)",
        'Target gender / Age group / Size type': 'Female / Adults / Regular for single-style leggings (women\'s XS-XL sizing); empty for pack parents',
        'custom_inseam_length': "only where a product-specific inseam is stated (size-guide v2 inseam_in '28'); the shared size-chart value '27' is a template and was not used",
    },
    'gymshark_equivalents': {
        'custom_legging_style': "Gymshark 'Product Type' (High-Waisted, Flare, Scrunch Butt, Seamless, Squat Proof, With Pockets) + 'Features' (seamless, bum-scrunch, pockets)",
        'custom_product_line': "Gymshark 'Collection' (range) filter",
        'Waist rise': "Gymshark 'Rise'", 'Activity': "Gymshark 'Activity' (lifting/hybrid/studio/running)", 'Fit': "Gymshark 'Fit' (regular/short/tall) - closest Celeste equivalent is Size type",
    },
    'vocabulary': VOCAB,
    'store_level_findings': STORE_FINDINGS,
    'summary': {
        'products': len(out),
        'include_true': sum(r['include_in_leggings_filters'] for r in out),
        'include_false': sum(not r['include_in_leggings_filters'] for r in out),
    },
    'products': out,
}
json.dump(doc, open(W + r'\proposed_values_v1.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('OK', doc['summary'])
json.dump({'products': out, 'vocabulary': VOCAB}, open(ROOT + r'\_agent_scratch\filters_v1\structured.json', 'w', encoding='utf-8'), ensure_ascii=False)
