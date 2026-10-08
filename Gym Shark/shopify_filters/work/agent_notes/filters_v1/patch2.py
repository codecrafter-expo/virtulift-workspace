import sys
sys.stdout.reconfigure(encoding='utf-8')
p = r'C:\Users\keita\OneDrive\Desktop\Gym Shark\_agent_scratch\filters_v1\build.py'
s = open(p, encoding='utf-8').read()
reps = [
 ('''HC_DEMO = "Target gender 'Female' / Age group 'Adults' / Size type 'Regular' inferred from women's alpha sizing (XS-XL, no petite/tall/plus variants); not explicitly stated on the listing"''',
  '''HC_DEMO = "Female/Adults/Regular inferred from women's XS-XL sizing (not stated)"'''),
 ('''HC_7_8 = "Pants length: tag '7/8 Length' mapped to 'Cropped' (taxonomy has no 7/8 value)"''',
  '''HC_7_8 = "'7/8 Length' mapped to 'Cropped' (no 7/8 value)"'''),
 ('''HC_FLAT = "Leggings waistband style left empty: tag 'Flat Waist' has no exact taxonomy value (closest would be 'Wide yoga waistband')"''',
  '''HC_FLAT = "Waistband style empty: 'Flat Waist' has no exact value (closest 'Wide yoga waistband')"'''),
 ('''HC_V = "Tag 'V-Shaped Waistband' mapped to 'Crossover (V-shaped)' - confirm it is a V/crossover front (Celeste does not list this product in crossover-leggings)"''',
  '''HC_V = "'V-Shaped Waistband' mapped to 'Crossover (V-shaped)' - confirm (product is not in crossover-leggings)"'''),
 ('''HC_TRAIN = "Activity: tag 'Training' / designed_for 'Gym' have no taxonomy value; Yoga/Pilates/Running taken from Celeste collection membership (yoga-pilates, running-workout)"''',
  '''HC_TRAIN = "Activity from collections yoga-pilates/running-workout; tag 'Training' has no taxonomy value"'''),
 ('''HC_UV = "UV protection comes from a 'UPF50+'/'UV defense' claim - keep only if Celeste holds a UPF test report for this fabric"''',
  '''HC_UV = "UV protection rests on a 'UPF50+'/'UV defense' claim - keep only with a UPF test report"'''),
 ('''HC_SQUAT = "'Squat Proof' only because the description says 'Squat-Proof Fabric' - expose as a filter only if Celeste has run its own squat/opacity test"''',
  '''HC_SQUAT = "'Squat Proof' only from description 'Squat-Proof Fabric' - use only if Celeste has tested it"'''),
 ('''HC_BACKWB = "Tag 'Back Waistband Pocket' mapped to 'Back pockets' - if it is a small concealed waistband pocket, 'Hidden pockets' is the better value"''',
  '''HC_BACKWB = "'Back Waistband Pocket' mapped to 'Back pockets' ('Hidden pockets' if it is a concealed waistband pocket)"'''),
 ('''HC_NOPOCKET = "'No pockets' inferred from absence of any pocket tag and absence from pocket-leggings collection"''',
  '''HC_NOPOCKET = "'No pockets' inferred (no pocket tag, not in pocket-leggings)"'''),
 ('''HC_GYM = "Activity 'Other' mapped from designed_for 'Gym' / 'Training' (no gym/weightlifting value in the taxonomy)"''',
  '''HC_GYM = "Activity 'Other' mapped from 'Gym'/'Training' (no gym value in taxonomy)"'''),
 ('''HC_CASUALCAT = f"Proposed {CAT_PANTS_LEG} because tags say 'Casual'/'Work' (fashion legging, not activewear). That category uses 'Clothing features' / 'Waistband style' / 'Pocket style' instead of the activewear attributes, so values here would need re-mapping; if one filter set across all leggings matters more, keep {CAT_LEG}"''',
  '''HC_CASUALCAT = "Category choice: Clothing > Pants > Leggings fits a 'Casual'/'Work' legging but uses different attributes (Clothing features/Waistband style/Pocket style); keep Activewear > Leggings if one filter set matters more"'''),
 ('''    return f"Name '{name}' ({where}) appears to be a Halara line/fabric name - confirm Celeste has rights before using it as a filter label or on-page"''',
  '''    return f"Name '{name}' ({where}) appears to be a Halara name - confirm trademark rights"'''),
 ('''f.append("category is parent 'Activewear Pants' (not a Leggings leaf category; 'Leggings waistband style' unavailable)")''',
  '''f.append("category is parent 'Activewear Pants' (not the Leggings leaf)")'''),
 ('''f.append('totalInventory 0 on ACTIVE product - confirm inventory tracking before adding an in-stock/availability filter')''',
  '''f.append('totalInventory 0 on ACTIVE product - check tracking before an in-stock filter')'''),
 ('''f.append(f"{' / '.join(cdn)} load icons/images from halaracdn.com (competitor CDN) - replace with Celeste-owned assets")''',
  '''f.append(f"{'/'.join(c.split('.')[1] for c in cdn)} images hosted on halaracdn.com (competitor CDN) - replace")'''),
 ('''f.append('custom.celeste_reviews includes review photos hosted on ci.halaracdn.com - verify every review is from a genuine Celeste customer (FTC fake-review rule)')''',
  '''f.append('custom.celeste_reviews has review photos hosted on ci.halaracdn.com - verify reviews are genuine Celeste customers (FTC)')'''),
 ('''f.append("size-chart metafield inseam '27' is a shared template value (identical on capri, pedal-pusher and floor-length styles) - not used for inseam")''',
  '''f.append("size chart inseam '27' is a shared template (same on capri/flare) - ignored")'''),
 ('''f.append("designed_for 'Gym' contradicts tag 'Casual'/'Work' (designed_for looks like a default on every product)")''',
  '''f.append("designed_for 'Gym' contradicts tag 'Casual'/'Work' (looks like a default)")'''),
 ('''US_TM = "custom_product_line 'UltraSculpt': this product's pdp_title_override reads 'Halara UltraSculpt™' - confirm Celeste may use the UltraSculpt name"''',
  '''US_TM = "Line name 'UltraSculpt': pdp_title_override reads 'Halara UltraSculpt™' - confirm naming rights"'''),
 ('''FLEX_TM = "custom_product_line 'Flex': pdp_title_override reads 'Halara Flex™' - confirm Celeste may use the Flex name"''',
  '''FLEX_TM = "Line name 'Flex': pdp_title_override reads 'Halara Flex™' - confirm naming rights"'''),
 ('''"custom_product_line 'UltraSculpt': sibling UltraSculpt listings carry 'Halara UltraSculpt™' override text - confirm naming rights"''',
  '''"Line name 'UltraSculpt': sibling listings carry 'Halara UltraSculpt™' override text - confirm naming rights"'''),
 ('''    'products_loading_assets_from_halaracdn_com': _count('halaracdn.com (competitor CDN)'),''',
  '''    'products_loading_assets_from_halaracdn_com': _count('halaracdn.com (competitor CDN)'),'''),
]
for a, b in reps:
    if a not in s:
        print('NOT FOUND:', a[:90])
    s = s.replace(a, b)
open(p, 'w', encoding='utf-8').write(s)
print('patched')
