# -*- coding: utf-8 -*-
"""Every pack tier, every quantity 1..4: does the bag's copy agree with Shopify's charge?

The bag now tells a shopper "Add 1 more item for $118!". That sentence is a promise about money,
so it is checked against money - /cart.js, the same data the bag renders from - and not against
the arithmetic that produced it.

Asserted per step, from Halara's own bag measured 2026-09-30:
  * heading names the NEXT rung, "Buy [n] For [price]"
  * below the first rung: action "Add Now", tip "Please add more than 2 items!", NO allocation
  * at or above it:       action "Save More", tip counts down to the next rung
  * the group KEY never changes as quantity grows - a qty-1 line and a qty-4 line are one group
  * PROMISE = CHARGE: at every rung the cart total equals that rung's price, exactly

Run against the live storefront; the theme is whichever is published unless PREVIEW is set.

RATE LIMIT, measured: the storefront answers 429 to cart calls from `requests` well before this
finishes all four tiers, however politely it backs off - a real browser session is not throttled
the same way. Tier 1 completes; if a later tier stalls, drive the same steps in a browser and
read .hl-group + /cart.js there. Both were done for the 2026-09-30 sign-off.

  python _verify_offer_ladder.py
"""
from __future__ import annotations

import json
import re
import sys
import time

import requests

SHOP = 'https://celestelamour.com'
PREVIEW = ''            # e.g. '?preview_theme_id=146024824883'
UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) '
      'Chrome/131.0.0.0 Safari/537.36')

# variant, list price, family label, and the rung ladder that family promises
TIERS = [
    ('44935892992051', 34.95, 'Buy 2 For $59, 4 For $118 ($34.95 styles)',
     [(2, 59.0), (4, 118.0), (6, 177.0)]),
    ('44935842529331', 39.95, 'Buy 2 For $59, 4 For $118 ($39.95 styles)',
     [(2, 59.0), (4, 118.0), (6, 177.0)]),
    ('44935837646899', 39.95, 'Buy 2 For $69, 4 For $138 ($39.95 styles)',
     [(2, 69.0), (4, 138.0), (6, 207.0)]),
    ('44935868121139', 44.95, 'Buy 2 For $69, 4 For $138 ($44.95 styles)',
     [(2, 69.0), (4, 138.0), (6, 207.0)]),
]

GROUP = re.compile(
    r'<section class="hl-group"[^>]*data-hl-offer-state="(?P<state>[^"]*)"'
    r'[^>]*data-hl-offer-title="(?P<key>[^"]*)"[^>]*>(?P<body>.*?)</section>', re.S)
TITLE = re.compile(r'<h2 class="hl-group__title"[^>]*>(.*?)</h2>', re.S)
LINK = re.compile(r'<a class="hl-group__link"[^>]*>(.*?)<svg', re.S)
TIP = re.compile(r'<p class="hl-group__tip">(.*?)</p>', re.S)


def clean(x):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', x)).strip().replace('&#36;', '$') \
        .replace('&amp;', '&').replace('&quot;', '"').replace('&#39;', "'")


def money(x):
    return ('$%.2f' % x).replace('.00', '')


def get(s, url, tries=6):
    for a in range(tries):
        r = s.get(url, timeout=90)
        if r.status_code != 429:
            return r
        time.sleep(4 * (a + 1))
    return r


def next_rung(rungs, qty):
    for n, price in rungs:
        if n > qty:
            return n, price
    return None, None


def run_tier(vid, unit, key, rungs):
    s = requests.Session()
    s.headers.update({'User-Agent': UA, 'Referer': SHOP + '/'})
    get(s, SHOP + '/cart/clear')
    fails, first_n = [], rungs[0][0]
    for qty in range(1, 5):
        get(s, '%s/cart/add?id=%s&quantity=1' % (SHOP, vid))
        html = get(s, SHOP + '/cart' + PREVIEW).text
        cart = json.loads(get(s, SHOP + '/cart.js').text)

        groups = [m.groupdict() for m in GROUP.finditer(html)]
        mine = [g for g in groups if clean(g['key']) == key]
        if len(mine) != 1:
            fails.append('qty %d: expected 1 group keyed %r, found %d (%s)'
                         % (qty, key, len(mine), [clean(g['key']) for g in groups]))
            continue
        g = mine[0]
        heading = clean((TITLE.search(g['body']) or [''])[1] if TITLE.search(g['body']) else '')
        action = clean(LINK.search(g['body']).group(1)) if LINK.search(g['body']) else ''
        tip = clean(TIP.search(g['body']).group(1)) if TIP.search(g['body']) else ''

        n, price = next_rung(rungs, qty)
        want_head = 'Buy %d For %s' % (n, money(price)) if n else ''
        allocs = [a for i in cart['items']
                  for a in (i.get('line_level_discount_allocations') or [])]
        paid = cart['total_price'] / 100.0

        if heading != want_head:
            fails.append('qty %d: heading %r != %r' % (qty, heading, want_head))
        if qty < first_n:
            if action != 'Add Now':
                fails.append('qty %d: action %r != Add Now' % (qty, action))
            if tip != 'Please add more than %d items!' % first_n:
                fails.append('qty %d: tip %r' % (qty, tip))
            if allocs:
                fails.append('qty %d: discount fired below the first rung' % qty)
            if abs(paid - unit * qty) > 0.005:
                fails.append('qty %d: paid $%.2f, list is $%.2f' % (qty, paid, unit * qty))
        else:
            if action != 'Save More':
                fails.append('qty %d: action %r != Save More' % (qty, action))
            gap = n - qty
            word = 'item' if gap == 1 else 'items'
            want_tip = 'Add %d more %s for %s!' % (gap, word, money(price))
            if tip != want_tip:
                fails.append('qty %d: tip %r != %r' % (qty, tip, want_tip))
            if not allocs:
                fails.append('qty %d: at or above the first rung but nothing discounted' % qty)
        # PROMISE = CHARGE, at the rungs themselves
        for rn, rp in rungs:
            if qty == rn and abs(paid - rp) > 0.005:
                fails.append('qty %d: rung promises %s, cart charges $%.2f' % (qty, money(rp), paid))
        print('   qty %d  pay $%-7.2f  %-18s %-10s %s' % (qty, paid, heading, action, tip))
    return fails


def main():
    bad = 0
    for vid, unit, key, rungs in TIERS:
        print('\n%s   list $%.2f   variant %s' % (key, unit, vid))
        fails = run_tier(vid, unit, key, rungs)
        for f in fails:
            print('   FAIL %s' % f)
        bad += len(fails)
    print('\n%s' % ('ALL CHECKS PASSED' if not bad else '%d FAILURES' % bad))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
