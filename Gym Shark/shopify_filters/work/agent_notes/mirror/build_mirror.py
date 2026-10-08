import json, sys
from collections import Counter
sys.stdout.reconfigure(encoding='utf-8')
PT = ["High-Waisted Leggings","Flare Leggings","Scrunch Butt Leggings","Seamless Leggings","Squat Proof Leggings","Leggings With Pockets","Tall Leggings","Short Leggings"]
FE = ["seamless","sweat wicking","breathable","lightweight","Bum Scrunch","pockets","Reflective Branding","Adjustable Waistbands"]
ACT = ["lifting","hybrid","studio","running"]

pv = json.load(open('shopify_filters/work/proposed_values_corrected.json', encoding='utf-8'))['products']
inc = [p for p in pv if p.get('include_in_leggings_filters')]
assert len(inc) == 34

HW = "High-Waisted Leggings"; FL = "Flare Leggings"; SB = "Scrunch Butt Leggings"; SL = "Seamless Leggings"; SQ = "Squat Proof Leggings"; PK = "Leggings With Pockets"
TRAIN_NOTE = "'lifting' comes from the tag 'Training' (rule gym/training -> lifting); Gymshark files its own 'training' range under hybrid, so use 'hybrid' if you prefer that"
SWEAT_ABS = "listing says 'Sweat-absorbing', not 'wicking', so 'sweat wicking' is not set; add it if you count sweat-absorbing as sweat wicking"
CAPRI = "capri/cropped length is not Gymshark fit 'short' / Short Leggings (those are short-inseam variants; Gymshark's Training Cropped Leggings is not in Short Leggings)"
NOT_LEG_COLL = "not in the store 'leggings' collection (denim collections only) - confirm it belongs on the demo leggings page"
CASUAL = "no activity: listing is casual/travel/work (designed_for_list 'Gym' is a store-wide default)"

M = {
 "celeste-everyday-leggings-high-rise-full-length-side-pocket": dict(
   pt=[HW,PK], fe=["breathable","pockets"], act=["lifting","studio"], conf="high",
   ev="tags 'High-waisted', 'Side Pockets', 'Training'; pdp_designed_for_items 'Yoga, Pilates, Workouts, Office/Commute, Travel'; pdp_fabric_features 'Breathable', 'Sweat-absorbing', 'Compression for shaping'; custom_product_line 'UltraSculpt'",
   nc=[SWEAT_ABS, TRAIN_NOTE]),
 "celeste-socinched-high-waisted-butt-lifting-tummy-control-side-pocket-shaping-workout-ultrasculpt-leggings-10-556": dict(
   pt=[HW,PK], fe=["breathable","pockets"], act=["lifting","studio"], conf="high",
   ev="tags 'High-waisted', 'Side Pockets', 'Training'; pdp_designed_for_items 'Yoga, Pilates, Workouts, Office/Commute, Travel'; pdp_fabric_features 'Breathable', 'Sweat-absorbing'; override 'Butt Lifting Tummy Control Pocket Shaping Workout Leggings'; line 'UltraSculpt'",
   nc=["no scrunch seam stated ('Lift' / 'Butt Lifting' only), so not Scrunch Butt Leggings / Bum Scrunch - add both if it has one", SWEAT_ABS, TRAIN_NOTE]),
 "celeste-socinched-high-waisted-tummy-control-side-pocket-shaping-yoga-ultrasculpt-slight-flare-leggings-10-642": dict(
   pt=[HW,FL,PK], fe=["breathable","pockets"], act=["studio"], conf="high",
   ev="title 'UltraSculpt™ Bootcut'; tags 'High-waisted', 'Bootcut', 'Yoga & Pilates'; handle 'side-pocket', 'slight-flare'; override 'Pocket Shaping Yoga Bootcut Leggings'; pdp_fabric_features 'Breathable', 'Sweat-absorbing'; line 'UltraSculpt'",
   nc=["pockets from handle 'side-pocket' and override 'Pocket' only (no pocket tag)", SWEAT_ABS]),
 "celeste-body-shaping-crossover-pocket-leggings-7-8": dict(
   pt=[HW,PK], fe=["sweat wicking","lightweight","pockets"], act=["studio"], conf="high",
   ev="tags 'High-waisted', 'Side Pockets', 'Yoga & Pilates'; short_description 'cool-touch, moisture-wicking fabric'; fabric_title 'Soft and Light, SoftlyZero™ Fabric'; pdp_fabric_description 'weightless and buttery soft'; designed_for_items 'Made for Yoga, Pilates, Errands...'; line 'Breeze'",
   nc=["'breathable' not set: it appears only in customer community points ('breathable, cool-to-the-touch comfort'), not in product copy"]),
 "celeste-high-waisted-back-side-pocket-denim-casual-leggings": dict(
   pt=[HW,PK], fe=["breathable","lightweight","pockets"], act=[], conf="high",
   ev="tags 'High-waisted', 'Back Pockets', 'Casual'; pdp_fabric_features 'Four-way stretch', 'Breathable', 'Lightweight'; designed_for_items 'Made for Travel, Vacations, Workdays, and Day-to-day Activities'; line 'Flex'",
   nc=[CASUAL, NOT_LEG_COLL]),
 "celeste-high-waisted-back-side-pocket-stretchy-knit-denim-capri-casual-leggings": dict(
   pt=[HW,PK], fe=["breathable","lightweight","pockets"], act=[], conf="high",
   ev="tags 'High-waisted', 'Back Pockets', 'Casual', 'Capri Length'; pdp_fabric_features 'Breathable', 'Lightweight'; fabric_title 'Celeste Flex™ Denim'; line 'Flex'",
   nc=[CAPRI, CASUAL, NOT_LEG_COLL]),
 "luxe-denim-legging": dict(
   pt=[HW,PK], fe=["breathable","lightweight","pockets"], act=[], conf="high",
   ev="tags 'High-waisted', 'Back Pockets', 'Side Pockets', 'Casual'; pdp_fabric_features 'Breathable', 'Lightweight'; fabric_title 'Celeste Flex™ Denim'; custom_product_line 'Flex'",
   nc=["collection 'flex' per proposed_values_corrected (verifier moved it from 'Luxe Denim'); use 'luxe denim' if you want the title name as its own range", CASUAL, NOT_LEG_COLL]),
 "celeste-crossover-pocket-washed-stretchy-knit-denim-casual-leggings": dict(
   pt=[HW,PK], fe=["breathable","lightweight","pockets"], act=[], conf="high",
   ev="tags 'High-waisted', 'Side Pockets', 'Crossover Waist', 'Casual'; pdp_fabric_features 'Breathable', 'Lightweight'; override 'Crossover Pocket Washed Denim Work Leggings'; line 'Flex'",
   nc=[CASUAL, NOT_LEG_COLL]),
 "celeste-socinched-high-waisted-butt-lifting-tummy-control-side-pocket-shaping-yoga-ultrasculpt-bootcut-leggings-10-771": dict(
   pt=[HW,FL,SB,PK], fe=["breathable","Bum Scrunch","pockets"], act=["studio"], conf="high",
   ev="title 'UltraSculpt™ Scrunch Bootcut'; override 'Scrunch Butt Lifting Tummy Control Pocket Shaping Yoga Bootcut Leggings'; tags 'High-waisted', 'Bootcut', 'Side Pockets', 'Yoga & Pilates'; pdp_fabric_features 'Breathable', 'Sweat-absorbing'; line 'UltraSculpt'",
   nc=[SWEAT_ABS]),
 "celeste-breezefulhighwaistedpleated2-in-1contrastmeshquickdrydancestirrupskirtedleggingswithpockets-10-743": dict(
   pt=[HW,PK], fe=["sweat wicking","breathable","lightweight","pockets"], act=["studio"], conf="high",
   ev="tags 'High-waisted', 'Back Waistband Pocket', 'Side Pocket', 'Breathable Mesh', 'Dance'; pdp_fabric_features 'Breathable', 'Ultra lightweight', 'Quick-drying'; fabric_title 'Ultra Lightweight, Breezeful™ Fabric'; override 'Contrast Mesh Quick Dry Dance Stirrup Skirted Leggings with Pockets'",
   nc=["collection empty: custom_product_line is blank ('Breezeful™' is a fabric name, not the Breeze™ line); Gymshark also leaves range blank on some styles", "'Dance' mapped to 'studio'"]),
 "celeste-high-waisted-side-pocket-shaping-training-capri-leggings": dict(
   pt=[HW,PK], fe=["breathable","pockets"], act=["lifting","studio"], conf="high",
   ev="tags 'High-waisted', 'Side Pockets', 'Training', 'Capri Length'; highlights 'Breathable, sweat-absorbing fabric', 'The two side pockets'; pdp_designed_for_items 'Yoga, Pilates, Workouts...'; line 'UltraSculpt'",
   nc=[SWEAT_ABS, TRAIN_NOTE, CAPRI]),
 "celeste-socinched-high-waisted-butt-lifting-tummy-control-side-pocket-shaping-capri-training-ultrasculpt-leggings-10-660": dict(
   pt=[HW,SB,PK], fe=["breathable","Bum Scrunch","pockets"], act=["lifting","studio"], conf="high",
   ev="title 'UltraSculpt™ Scrunch Capri'; override 'Scrunch Butt Lifting Tummy Control Pocket Shaping Capri Training Leggings'; tags 'High-waisted', 'Side Pockets', 'Training'; pdp_fabric_features 'Breathable', 'Sweat-absorbing'; designed_for_items 'Yoga, Pilates, Workouts...'; line 'UltraSculpt'",
   nc=[SWEAT_ABS, TRAIN_NOTE, CAPRI]),
 "celeste-high-waisted-back-pocket-flare-yoga-leggings": dict(
   pt=[HW,FL,PK], fe=["pockets"], act=["studio"], conf="high",
   ev="title 'Pocket Flare Legging'; tags 'High-waisted', 'Flare', 'Back Pockets', 'Yoga & Pilates'; highlights 'Flare silhouette', 'Hidden back pockets'; override 'DayStretch High Waisted Pocket Flare Yoga Leggings'; custom_product_line 'Motion'",
   nc=["collection 'motion' is inferred (title has no line; brand name 'DayStretch™' matches the Motion™ styles)"]),
 "ultrasculpt-pedal-pusher": dict(
   pt=[HW,PK], fe=["breathable","pockets"], act=["studio"], conf="high",
   ev="tags 'High-waisted', 'Side Pockets', 'Yoga & Pilates', 'Pedal Pushers'; override 'Pedal Pusher Yoga Leggings with Pockets'; pdp_fabric_features 'Breathable', 'Sweat-absorbing'; line 'UltraSculpt'",
   nc=[SWEAT_ABS, CAPRI]),
 "ultrasculpt-leopard-legging": dict(
   pt=[HW,PK], fe=["breathable","pockets"], act=["lifting","studio"], conf="high",
   ev="tags 'High-waisted', 'Side Pockets', 'Training'; highlights 'Breathable, sweat-absorbing fabric', 'The two side pockets'; override 'Leopard Print High Waisted Tummy Control Yoga Leggings with Pockets'; designed_for_items 'Yoga, Pilates, Workouts...'; line 'UltraSculpt'",
   nc=[SWEAT_ABS, TRAIN_NOTE]),
 "ultrasculpt-ruched-legging": dict(
   pt=[HW,PK], fe=["breathable","pockets"], act=["studio"], conf="medium",
   ev="title 'UltraSculpt™ Ruched Legging'; override 'Tummy Control Butt Lifting Ruched Pocket Shaping Yoga Leggings'; tags 'High-waisted', 'Side Pockets', 'Yoga & Pilates'; pdp_fabric_features 'Breathable', 'Sweat-absorbing'; collection butt-lifting-leggings; line 'UltraSculpt'",
   nc=["if the ruching is on the seat, add 'Scrunch Butt Leggings' + 'Bum Scrunch' (Gymshark's Scrunch Butt filter value is 'ruched-bum'); the listing does not say where the ruching is", SWEAT_ABS]),
 "celeste-highwaisteddrawstringstripedyogaleggingswithpockets-10-764": dict(
   pt=[HW,PK], fe=["sweat wicking","breathable","pockets","Adjustable Waistbands"], act=["studio"], conf="high",
   ev="tags 'High-waisted', 'Side Pockets', 'Drawstring', 'Yoga & Pilates'; highlights 'Stretchy, Breathable Fabric' / 'Moisture-wicking fabric', 'The drawstring waistband allows for a comfy, customizable fit', 'The two side pockets'",
   nc=["collection empty: custom_product_line is blank"]),
 "celeste-highwaistedsheen78leggingswithpockets-10-769": dict(
   pt=[HW,PK], fe=["pockets"], act=["hybrid"], conf="medium",
   ev="tags 'High-waisted', 'Flap Pocket', 'Side Pockets', 'Hiking', '7/8 Length'; override 'High Waisted Sheen 7/8 Leggings with Pockets'",
   nc=["'Hiking' has no Gymshark activity; mapped to 'hybrid' (Gymshark files outdoor training there, e.g. VItal Seamless Warm Legging) - clear it if you prefer no activity", "collection empty: custom_product_line blank (verifier: 'Sheen' is a finish word, not a line); set 'sheen' if you want it as a range"]),
 "ultrasculpt-lace-flare": dict(
   pt=[HW,FL,PK], fe=["breathable","pockets"], act=["studio"], conf="high",
   ev="title 'UltraSculpt™ Lace Flare'; tags 'High-waisted', 'Flare', 'Back Waistband Pocket', 'Yoga & Pilates', 'Floor Length'; pdp_fabric_features 'Breathable', 'Sweat-absorbing'; override 'Contrast Lace Yoga Flare Leggings with Pocket'; line 'UltraSculpt'",
   nc=[SWEAT_ABS]),
 "celeste-high-rise-crossover-flare-full-length-leggings": dict(
   pt=[HW,FL], fe=[], act=["studio"], conf="high",
   ev="title 'Motion™ Flare Legging'; tags 'High-waisted', 'Flare', 'Crossover Waist', 'Yoga & Pilates', 'Floor Length'; highlight 'Flare silhouette'; no pocket tag and not in pocket-leggings; line 'Motion'",
   nc=["no Gymshark feature applies (copy states 4-way stretch and wrinkle resistance only); Gymshark also has styles with no features"]),
 "celeste-softlyzero-high-waisted-crossover-contrast-lace-yoga-7-8-leggings-upf50": dict(
   pt=[HW,PK], fe=["breathable","lightweight","pockets"], act=["studio"], conf="high",
   ev="tags 'High-waisted', 'Back Waistband Pocket', 'Yoga & Pilates'; pdp_fabric_features 'Breathable', 'Sweat-absorbing'; fabric_title 'Soft and Light, SoftlyZero™ Fabric'; pdp_fabric_description 'weightless and buttery soft'; highlight 'The back pockets'; line 'Breeze'",
   nc=[SWEAT_ABS]),
 "celeste-patitoff-2-0-pet-hair-resistant-high-waisted-crossover-side-pocket-yoga-leggings": dict(
   pt=[HW,PK], fe=["breathable","pockets"], act=["studio"], conf="high",
   ev="tags 'High-waisted', 'Side Pockets', 'Yoga & Pilates'; pdp_fabric_features 'Breathable', 'Sweat-absorbing', 'Pet hair resistant'; override 'Pet Hair Resistant High Waisted Crossover Side Pocket Yoga Leggings'; line 'Pet-Proof'",
   nc=[SWEAT_ABS]),
 "celeste-high-rise-back-pocket-skinny-pants": dict(
   pt=[HW,PK], fe=["pockets"], act=["studio"], conf="high",
   ev="title 'Motion™ Cargo Legging'; tags 'High-waisted', 'Back Pockets', 'Cargo Pockets', 'Side Pockets', 'Yoga & Pilates'; highlights 'The two side pockets', 'The cargo pockets'; override 'Cargo Pocket Skinny Yoga Leggings'; line 'Motion'",
   nc=[]),
 "celeste-seamless-flow-high-waisted-ruched-7-8-yoga-leggings": dict(
   pt=[HW,SL], fe=["seamless"], act=["studio"], conf="medium",
   ev="title 'Seamless™ 7/8 Legging'; override 'OneForm Seamless Flow High Waisted Ruched 7/8 Yoga Leggings'; tags 'High-waisted', 'Yoga & Pilates'; collection seamless-flow-leggings; line 'Seamless'",
   nc=["Seamless Leggings / 'seamless' rest on the name 'Seamless Flow' - confirm seamless-knit construction", "'Ruched' location not stated - add Scrunch Butt Leggings + 'Bum Scrunch' only if the ruching is on the seat", "no pockets stated"]),
 "celeste-high-waisted-crossover-back-pocket-lace-flare-yoga-leggings-10-648": dict(
   pt=[HW,FL,PK], fe=["pockets"], act=["studio"], conf="medium",
   ev="title 'Breeze™ Lace Flare'; tags 'High-waisted', 'Bootcut', 'Floor Length', 'Yoga & Pilates'; highlight 'Flare silhouette'; override 'Crossover Pocket Contrast Lace Flare Yoga Leggings'; handle 'back-pocket'; line 'Breeze'",
   nc=["pockets from override 'Pocket' and handle 'back-pocket' only (no pocket tag)", "not 'lightweight': no fabric title/features on this listing ('lightweight' appears only in customer community points)"]),
 "celeste-high-rise-plain-full-length-leggings-2": dict(
   pt=[HW,SL], fe=["seamless"], act=["studio"], conf="medium",
   ev="title 'Seamless™ Ruched Legging'; override 'OneForm Seamless Flow High Waisted Ruched Plain Leggings'; tags 'High-waisted', 'Yoga & Pilates'; collection seamless-flow-leggings; line 'Seamless'",
   nc=["Seamless Leggings / 'seamless' rest on the name 'Seamless Flow' - confirm seamless-knit construction", "'Ruched' location not stated - add Scrunch Butt Leggings + 'Bum Scrunch' only if the ruching is on the seat", "no pockets stated"]),
 "celeste-ecocloudful-fabric-high-waisted-crossover-contrast-mesh-adjustable-buckle-yoga-7-8-leggings": dict(
   pt=[HW], fe=["breathable"], act=["studio"], conf="high",
   ev="title 'Motion™ Mesh Legging'; tags 'High-waisted', 'Breathable Mesh', 'Buckle', 'Yoga & Pilates'; override 'Crossover Contrast Mesh Decorative Buckle Yoga Leggings'; line 'Motion'",
   nc=["not 'Adjustable Waistbands': override calls the buckle 'Decorative' (handle says 'adjustable-buckle') - add it if the buckle adjusts the waist", "no pockets stated"]),
 "celeste-socinched-high-waisted-tummy-control-crossover-back-fleece-running-leggings-with-pockets-10-815": dict(
   pt=[HW,PK], fe=["sweat wicking","breathable","pockets"], act=["studio","running"], conf="high",
   ev="title 'UltraSculpt™ Thermal Legging'; tags 'High-waisted', 'Side Pockets', 'Running'; override 'Crossover Back Fleece Running Leggings with Pockets'; pdp_fabric_features 'Breathable', 'Moisture-wicking'; designed_for_items 'Yoga, Pilates, Workouts...'; line 'UltraSculpt'",
   nc=[]),
 "celeste-socinchedhighwaistedtummycontrolstretchypufleece78skinnycasualleggingswithpockets-10-727": dict(
   pt=[HW,PK], fe=["pockets"], act=[], conf="high",
   ev="title 'Faux-Leather 7/8 Legging'; tags 'High-waisted', 'Back Pockets', 'Casual'; highlight 'Hidden back pockets'; designed_for_items 'Casual Activities'",
   nc=[CASUAL, "collection empty: custom_product_line is blank"]),
 "celeste-socinched-high-waisted-tummy-control-decorative-button-back-zipper-pockets-herringbone-work-leggings-10-529": dict(
   pt=[HW,PK], fe=["breathable","pockets"], act=[], conf="high",
   ev="title 'Herringbone Work Legging'; tags 'High-waisted', 'Back Pockets', 'Zip Pockets', 'Work'; pdp_fabric_features 'Breathable', 'Sweat-absorbing', 'Wrinkle-resistant'; fabric_title 'Celeste Flex™ Luxe Fabric'",
   nc=[CASUAL, "collection empty: custom_product_line blank (fabric is 'Flex™ Luxe' - set 'flex' if you file it there)", SWEAT_ABS]),
 "celeste-softlyzero-plush-thermal-high-waisted-tummy-control-side-pocket-workout-leggings-10-590": dict(
   pt=[HW,PK], fe=["breathable","pockets"], act=["lifting"], conf="high",
   ev="title 'Cloud™ Thermal Legging'; tags 'High-waisted', 'Side Pockets', 'Training'; override 'Plush Thermal High Waisted Tummy Control Pocket Workout Leggings'; pdp_fabric_features 'Breathable', 'Sweat-absorbing'; pdp_fabric_description 'breathability'; line 'Cloud'",
   nc=[TRAIN_NOTE, "not 'running': running comes only from the combined 'Running & Workout' collection", SWEAT_ABS]),
 "celeste-in-my-feels-peach-lifting-legging": dict(
   pt=[HW,SB,SL], fe=["seamless","Bum Scrunch"], act=["studio"], conf="high",
   ev="title 'Seamless™ Scrunch Legging'; override 'OneForm Seamless Flow High Waisted Booty Scrunch Leggings'; highlights 'Seamless One-Piece Design', 'Visible Butt Lift'; tags 'Visually Butt-Lifting', 'High-waisted', 'Yoga & Pilates'; line 'Seamless'",
   nc=["no pockets stated"]),
 "celeste-high-waisted-stretchy-pu-fleece-casual-leggings-with-pockets-10-852": dict(
   pt=[HW,PK], fe=["pockets"], act=[], conf="high",
   ev="title 'Faux-Leather Legging'; tags 'High-waisted', 'Back Pockets', 'Casual'; override 'High Waisted Stretchy PU Fleece Casual Leggings with Pockets'; designed_for_items 'casual activities'",
   nc=[CASUAL, "collection empty: custom_product_line is blank"]),
 "lamour-ultrasculpt-high-waisted-scrunch-butt-lifting-tummy-control-pocket-shaping-training-leggings": dict(
   pt=[HW,SB,SQ,PK], fe=["sweat wicking","breathable","lightweight","Bum Scrunch","pockets"], act=["lifting"], conf="medium",
   ev="title 'UltraSculpt™ Leggings High Rise'; description 'A high-waisted training legging', 'butt-lifting scrunch seam and deep side pockets', 'soft, breathable fabric', 'at the gym'; claim_chips 'Butt-Lifting Scrunch', 'Deep Side Pockets', 'Squat-Proof Opaque'; pdp_key_attributes Waist Type 'High', Feature 'Breathable, Quick Dry, FOUR-WAY STRETCH, Lightweight, Seamless, Scrunch Butt'; line 'UltraSculpt'",
   nc=["not Seamless Leggings / 'seamless': key attributes list 'Seamless' but the description says 'scrunch seam' - add both only if it is seamless-knit", "'lightweight' comes from key attributes, which also give 'Fabric Weight 340 Grams (11.99oz)' - confirm", "Squat Proof Leggings rests on the claim chip 'Squat-Proof Opaque' only", "one of three identical UltraSculpt scrunch listings; only this canonical one is included"]),
}

assert len(M) == 34
missing = [p['handle'] for p in inc if p['handle'] not in M]
assert not missing, missing
out = []
for p in inc:
    m = M[p['handle']]
    for v in m['pt']: assert v in PT, v
    for v in m['fe']: assert v in FE, v
    for v in m['act']: assert v in ACT, v
    rise = 'High' if 'High' in (p.get('waist_rise') or []) else ''
    rec = dict(handle=p['handle'], title=p['title'],
        product_type=[v for v in PT if v in m['pt']],
        features=[v for v in FE if v in m['fe']],
        fit='regular', rise=rise,
        activity=[v for v in ACT if v in m['act']],
        collection=(p.get('custom_product_line') or '').strip().lower(),
        evidence=m['ev'] + "; fit 'regular': no tall/short/petite inseam variant; rise 'High' from tag 'High-waisted' (waist_rise 'High')",
        confidence=m['conf'], needs_check=m['nc'])
    assert ('pockets' in rec['features']) == (PK in rec['product_type']), p['handle']
    assert ('Bum Scrunch' in rec['features']) == (SB in rec['product_type']), p['handle']
    assert ('seamless' in rec['features']) == (SL in rec['product_type']), p['handle']
    has_pocket = [x for x in (p.get('pocket_type') or []) if x != 'No pockets']
    if bool(has_pocket) != ('pockets' in rec['features']):
        print('POCKET MISMATCH vs proposed values:', p['title'], p.get('pocket_type'))
    out.append(rec)

semantics = {
 "product_type": "Membership in Gymshark's standalone type collections; one product can be in several. Counts are from the default panel view. High-Waisted Leggings (109): any high, super-high or mid-high rise. Only true mid-rise styles are left out (Everyday Seamless Leggings and Whitney Mid-High Rise Leggings are in; CottonMove Leggings and Lift Seamless 2.0 Mid-Rise Leggings are out). Flare Leggings (29): flared and straight-leg styles (Whitney Regular Flared Legging, Training Straight Leg Regular Leggings). Scrunch Butt Leggings (32, URL value 'ruched-bum'): bum scrunch or ruched back (Whitney Regular Legging, Lift Seamless 2.0 Mid-Rise Leggings). Seamless Leggings (78): seamless-knit construction (Vital Regular Leggings, Everyday Seamless Leggings). Squat Proof Leggings (48): the listing says squat-proof fabric (Adapt Fleck Seamless Leggings 'Thicker, squat-proof fabric', Flex V4 Leggings). Leggings With Pockets (3): pocket styles only (Lifting Pocket Leggings, Running Pocket Legging). Tall Leggings (5): the tall-inseam version of a style (Training Straight Leg Tall Leggings, Vital Seamless Tall Leggings). Short Leggings (6, URL value 'petite-leggings'): the short-inseam version (Training Straight Leg Short Leggings 'Short length, also comes in tall and regular'; Whitney Short Flared Legging is 75cm against 83cm for regular). Cropped styles are not in it (Training Cropped Leggings).",
 "features": "Rendered labels keep Gymshark's mixed casing: seamless, sweat wicking, breathable, lightweight, Bum Scrunch, pockets, Reflective Branding, Adjustable Waistbands. seamless (64): seamless-knit fabric (Everyday Seamless Leggings, Energise Seamless Leggings). sweat wicking (41): copy or card 'Sweat-wicking tech keeps you dry' (Flex V4 Leggings, Vital Regular Leggings). breathable (39): 'Breathable: Air and moisture flow through the fabric' or breathable mesh (CottonMove Leggings, Storm Seamless Leggings 'BREATHABLE MESH'). lightweight (38): 'Lightweight fabrics keep you free to move' (Everyday Seamless Leggings, Soft Sculpt Flared Leggings). Bum Scrunch (30): scrunched or ruched back seam; same products as Scrunch Butt Leggings (Whitney Mid-High Rise Leggings 'Ruched design on the back enhances the glutes', Intense Bum Scrunch Leggings). pockets (3): same products as Leggings With Pockets (Running Pocket Legging, Lifting Pocket Leggings). Reflective Branding (3): Running Pocket Leggings only. Adjustable Waistbands (1): Running Elite Leggings only. The tagging is not complete: 23 of 169 records have no feature at all (Whitney Regular Flared Legging, Crossover Back Leggings).",
 "fit": "Fit means leg-length version, not silhouette. regular (101) is the default for almost everything (Everyday Seamless Leggings, Whitney Regular Legging). short (6) is the short-inseam version (Training Straight Leg Short Leggings, Whitney Short Flared Legging). tall (5) is the tall-inseam version (Training Straight Leg Tall Leggings, Vital Seamless Tall Leggings). short and tall match Short Leggings and Tall Leggings exactly. A cropped length does not make a product 'short'. The panel also shows a junk value, '*final sale - non returnable*' (2); it is not a fit and is not used for Celeste.",
 "rise": "Taken from the size and fit copy. High (81): 'High-waisted', 'High-rise' or 'Super high-rise waistband' (Vital Regular Leggings, Whitney Regular Flared Legging). Mid (17): 'Mid-rise' (Lift Seamless 2.0 Mid-Rise Leggings, Steel Seamless Leggings, CottonMove Leggings with its 'mid- or low-rise' adjustable waistband). Mid-High (7): 'Mid-high rise' (Whitney Mid-High Rise Leggings, Whitney Mid Rise Flared Legging). Gymshark leaves rise blank on many high-waisted records (44 of 169, e.g. Flex High Waisted Leggings), so blank is acceptable when rise is not stated.",
 "activity": "Follows the 'Designed for...' copy and the range's segment; a product can have several. lifting (64): 'Designed for lifting' and the squat-proof, scrunch and sculpt ranges (Adapt Fleck Seamless Leggings, Whitney Regular Legging). All-round styles that name lifting also get it (Everyday Seamless Leggings, 'hybrid, lifting and studio', is lifting and studio). hybrid (40): 'Designed for hybrid training', 'any kind of training, including lifting, HIIT, running and Pilates', 'outdoor training' and basic training-range pieces (Relay Seamless High-Rise Leggings, Vital Regular Leggings, VItal Seamless Warm Legging, Training Leggings 2.0). studio (39): 'Designed for the studio' or 'studio workouts', yoga and Pilates styles, and most flares (CottonMove Flared Leggings, Crossover Back Leggings, Soft Sculpt Leggings). running (15): 'Designed for running' and the running ranges (Running Pocket Leggings, Running Seamless Legging), plus all-round styles that name running (Training Straight Leg Regular Leggings, 'running, lifting and studio').",
 "collection": "The product's range name in lowercase, one per product (filter param 'range'). The panel shows 16: whitney simmons 17 (Whitney Regular Legging, Whitney Short Flared Legging), training 16 (Training Leggings 2.0), everyday seamless 11 (Everyday Seamless Leggings), vital 10, cottonmove 9, lift seamless 9, soft sculpt 7, relay 6, adapt animal 4, form (conditioning) 4, gymshark x bratz 4, apex 3, energise seamless 3, flex 3, gym-kit 3, hybrid 3. Some styles have no range (Running Seamless Legging). The Celeste mirror uses custom_product_line in lowercase (ultrasculpt, breeze, motion, seamless, cloud, flex, pet-proof) and leaves it blank where the verified line is blank."
}
res = dict(semantics=semantics, products=out)
json.dump(res, open('shopify_filters/work/gymshark_mirror_values_v1.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for k, vals in [('product_type', PT), ('features', FE), ('activity', ACT)]:
    c = Counter(v for r in out for v in r[k]); print(k, [(v, c[v]) for v in vals])
print('collection', Counter(r['collection'] for r in out))
print('rise', Counter(r['rise'] for r in out), 'fit', Counter(r['fit'] for r in out), 'conf', Counter(r['confidence'] for r in out))
print('no activity', [r['title'] for r in out if not r['activity']])
