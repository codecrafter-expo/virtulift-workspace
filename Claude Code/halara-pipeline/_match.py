# -*- coding: utf-8 -*-
import json, re, urllib.parse, difflib

HALARA = [
 ("ecocloudful™-fabric-high-waisted-plicated-side-pocket-straight-leg-work-pants",
  "Halara Flex™ DayStretch High Waisted Pocket Straight Leg Work Pants", "39.95", "", "Buy 2, Get 1 Free", 30),
 ("socinched-high-waisted-butt-lifting-tummy-control-side-pocket-shaping-training-ultrasculpt-leggings",
  "Halara UltraSculpt™ High Waisted Scrunch Butt Lifting Tummy Control Pocket Shaping Training Leggings", "39.95","44.95","Buy 2, Get 1 Free", 17),
 ("high-waisted-plicated-side-pocket-wide-leg-solid-palazzo-waffle-casual-pants",
  "Halara Flex™ High Waisted Pocket Wide Leg Waffle Work Pants", "39.95","","Buy 2, Get 1 Free", 27),
 ("HalaraFlexAsymmetricHighWaistedWashedCasualBaggyJeanswithPockets-10-788",
  "Halara Flex™ Asymmetric High Waisted Washed Casual Baggy Jeans with Pockets", "54.95","59.95","", 4),
 ("Halara-Flex-Asymmetric-Low-Rise-Button-Zipper-Multiple-Pockets-Wide-Leg-Washed-Stretchy-Knit-Casual-Jeans-10-534",
  "Halara Flex™ Asymmetric Low Rise Zipper Pockets Baggy Wide Leg Washed Casual Jeans", "44.95","54.95","Buy 2, 10% Off | Buy 3, 20% Off", 9),
 ("mid-rise-button-zipper-side-pocket-corduroy-casual-pants",
  "Mid Rise Zipper Pocket Corduroy Casual Pants", "34.95","","Buy 2 For $59, 4 For $118", 12),
 ("halara-ultrasculpt-high-waisted-tummy-control-color-block-stripes-yoga-baggy-pants-with-pockets-10-944",
  "Halara UltraSculpt™ High Waisted Tummy Control Color Block Stripes Yoga Baggy Pants with Pockets", "39.95","49.95","Buy 2 For $69, 4 For $138", 5),
 ("Halara-Flex-High-Waisted-Side-Zipper-Pocket-Work-Flare-Pants-10-566",
  "Halara Flex™ DayStretch Mid Rise Side Zipper Pocket Work Flare Pants", "39.95","44.95","Buy 2 For $59, 4 For $118", 19),
 ("halaramagic™-high-waisted-front-pockets-washed-stretchy-knit-casual-wide-leg-jeans",
  "Halara Flex™ High Waisted Pockets Washed Casual Wide Leg Jeans", "54.95","59.95","Buy 2, 10% Off | Buy 3, 20% Off", 6),
 ("high-waisted-back-side-pocket-slight-flare-work-pants",
  "Halara Flex™ High Waisted Back Side Pocket Slight Flare Work Pants", "34.95","","Buy 2 For $59, 4 For $118", 20),
 ("everyday-leggings-high-rise-full-length-side-pocket",
  "Halara UltraSculpt™ High Waisted Tummy Control Pocket Shaping Training Leggings", "34.95","39.95","Buy 2 For $59, 4 For $118", 24),
 ("halaramagic™-high-waisted-multiple-pockets-wide-leg-washed-stretchy-knit-casual-jeans",
  "Halara Flex™ High Waisted Pockets Baggy Wide Leg Washed Casual Jeans", "44.95","49.95","Buy 2 For $69, 4 For $138", 6),
]

def norm(s):
    s = urllib.parse.unquote(s).lower()
    s = s.replace('™', '').replace('halaramagic', '').replace('halara', '')
    s = re.sub(r'[^a-z0-9]+', '-', s).strip('-')
    s = re.sub(r'-\d{1,2}-\d{2,4}$', '', s)   # trailing -10-534 style ids
    return s

rows = [l.rstrip('\n').split('\t') for l in open('_catalog.txt', encoding='utf-8') if l.strip()]
store = [{'status': r[0], 'price': r[1], 'handle': r[2], 'title': r[3]} for r in rows if len(r) >= 4]
for s in store:
    s['n'] = norm(re.sub(r'^celeste-', '', s['handle']))

print(f"{'#':<3}{'HALARA SLUG':<58}{'VERDICT':<10}{'STORE HANDLE':<58}{'ST':<8}{'PRICE'}")
print('-'*150)
out = []
for i, (slug, title, price, comp, offer, colors) in enumerate(HALARA, 1):
    key = norm(slug)
    exact = [s for s in store if s['n'] == key]
    if exact:
        best, verdict, score = exact[0], 'EXACT', 1.0
    else:
        scored = sorted(((difflib.SequenceMatcher(None, key, s['n']).ratio(), s) for s in store),
                        key=lambda x: -x[0])
        score, best = scored[0]
        verdict = 'CLOSE' if score >= 0.82 else ('WEAK' if score >= 0.62 else 'MISSING')
    pm = 'price-OK' if best and abs(float(best['price']) - float(price)) < 0.01 else f"price!={best['price'] if best else '-'}"
    print(f"{i:<3}{urllib.parse.unquote(slug)[:56]:<58}{verdict:<10}{(best['handle'][:56] if verdict!='MISSING' else '-'):<58}{(best['status'][:6] if verdict!='MISSING' else ''):<8}{price} {pm if verdict!='MISSING' else ''}")
    out.append({'n': i, 'halara_slug': slug, 'halara_title': title, 'price': price, 'compare_at': comp,
                'offer': offer, 'colors': colors, 'verdict': verdict, 'score': round(score, 3),
                'store_handle': best['handle'] if verdict != 'MISSING' else None,
                'store_title': best['title'] if verdict != 'MISSING' else None,
                'store_status': best['status'] if verdict != 'MISSING' else None,
                'store_price': best['price'] if verdict != 'MISSING' else None})
json.dump(out, open('_match.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
from collections import Counter
print('\n', Counter(o['verdict'] for o in out))
