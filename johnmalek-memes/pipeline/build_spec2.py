"""Bind the 50 concepts to real clips and emit spec2.json.

WHY FORMAT A's CAPTIONS CHANGED FROM THE REFERENCE
@malekunscripted's A-side is students in caps and gowns -- footage of other people
that isn't in this Drive (I checked: every "College"/"School"/"Northridge" folder
holds Lambo, boxing or driving footage; the folder names describe where the vlog was
shot, not what's on screen). Their version is stock or scraped third-party clips.
Scraping another creator's footage onto a monetising page is how you collect strikes,
so instead I kept the format's actual mechanic -- hard A/B turn, caption switches at
the midpoint -- and sourced "them" from mundane footage that genuinely exists here
(empty garage, ordinary rooms, him bored on the phone). Same structure, same
us-vs-them beat, no borrowed content.

Pools are hand-curated from the contact sheets, so every clip here is one I looked at.
"""
import json, os, sys
from concepts_v2 import FORMAT_A, FORMAT_B

c1 = {c['id']: c for c in json.load(open('clips.json'))}
c2 = {c['id']: c for c in json.load(open('clips2.json'))}


def P(pool, cid):
    d = c1 if pool == 1 else c2
    c = d.get(cid)
    if not c:
        raise SystemExit('missing %s clip %s' % (pool, cid))
    return {'file': c['file'].replace('\\', '/'), 'dur': c['dur']}


# ---------------------------------------------------------------- clip pools
# (pool, clip_id, safe_in, safe_out) -- windows verified off the contact sheets
# Clip (2,4) dropped: it's the Urus headlight at full glare and renders as a white
# blowout -- it was the weak payoff frame on A02/B12/B19. Replaced with more Rolls
# coverage (902/903/904) that arrived in the second fetch.
FLEX_CAR = [(2, 3, 3.0, 6.0), (2, 2, 3.0, 6.0), (2, 17, 1.0, 4.0),
            (2, 8, 3.5, 6.5), (2, 7, 2.0, 5.0), (1, 1, 0.5, 3.5),
            (2, 902, 2.0, 5.0), (2, 18, 0.5, 3.0),
            (2, 903, 2.0, 5.0), (2, 904, 1.5, 4.5)]
# Massage clip (1,27) removed from the front of this pool -- as the payoff under
# "My penthouse" / "My floor" it read as a spa treatment, not a home. The rooftop
# pool and city-view shots carry those captions properly.
LUX_CALM = [(1, 29, 3.0, 6.0), (1, 28, 2.0, 5.0), (1, 21, 1.0, 4.0),
            (1, 82, 0.3, 2.5), (1, 18, 1.0, 4.0), (1, 19, 1.0, 4.0),
            (1, 20, 1.0, 4.0), (1, 27, 4.0, 7.0)]
NIGHT = [(1, 48, 3.0, 6.0), (1, 60, 2.0, 5.0), (1, 61, 2.0, 5.0),
         (1, 116, 5.0, 8.0), (1, 112, 8.0, 11.0), (1, 6, 1.0, 4.0),
         (1, 50, 2.0, 5.0), (2, 5, 1.0, 4.0)]
EVENT = [(1, 87, 0.5, 3.5), (1, 103, 2.0, 5.0), (1, 105, 20.0, 23.0),
         (1, 67, 10.0, 13.0), (1, 69, 1.0, 4.0), (1, 106, 25.0, 28.0),
         (1, 74, 0.3, 2.6), (1, 70, 1.0, 4.0)]
TRAVEL = [(1, 33, 1.0, 4.0), (1, 34, 1.0, 4.0), (1, 40, 1.0, 4.0),
          (1, 97, 3.0, 6.0), (1, 37, 2.0, 5.0), (1, 36, 0.5, 3.0),
          (1, 98, 0.5, 3.5), (1, 38, 1.0, 4.0)]
FACE = [(1, 63, 1.0, 4.0), (1, 64, 1.0, 4.0), (2, 1, 0.2, 2.8),
        (2, 16, 0.3, 2.8), (1, 109, 3.0, 6.0), (1, 77, 2.0, 5.0),
        (2, 13, 1.0, 4.0), (1, 79, 0.3, 2.8)]
# "them" / mundane -- the A-side. THIS POOL IS THE WEAK LINK.
# Everything in this Drive is Malek's luxury lifestyle, so genuinely neutral
# footage is scarce: an empty garage, two empty rooms, a domestic baby shot, an
# ordinary cafe. Beach-restaurant clips were in here and had to come out -- they
# read as luxury and flatly contradict an A-side caption like "Students make
# grades". 6 clips across 25 videos means heavy reuse; the real fix is external
# student/office/commute footage, which this Drive does not contain.
MUNDANE = [(2, 20, 0.5, 3.5), (1, 45, 1.0, 4.0), (1, 46, 1.0, 4.0),
           (2, 19, 0.3, 2.8), (2, 12, 1.0, 4.0), (2, 0, 0.3, 2.8)]

# Which A-side pool each Format A concept contrasts FROM, and B-side pool it lands ON.
# A-side pool is chosen so the caption's claim is literally true of the footage:
# GARAGE-only for anything about parking/cars, ROOMS for anything about living
# space, CAFE for day-of-the-week comparisons.
GARAGE = [(2, 20, 0.5, 3.5)]
# KITCHEN is the real find: clip 900 is 132s of an ordinary domestic kitchen (the
# dad cooking, then sink/counter b-roll). It's the only genuinely "normal life"
# footage in the Drive, so it carries the A-side that empty rooms were straining to
# hold. Several windows from one long take, which is what fixes the repetition.
KITCHEN = [(2, 900, 36.0, 39.0), (2, 900, 49.0, 52.0), (2, 900, 78.0, 81.0),
           (2, 900, 92.0, 95.0), (2, 900, 108.0, 111.0), (2, 900, 5.0, 8.0)]
ROOMS = [(1, 45, 1.0, 4.0), (1, 46, 1.0, 4.0)] + KITCHEN
CAFE = [(2, 12, 1.0, 4.0)] + KITCHEN[:4]

A_ROUTE = {
    'where_they_park':  (GARAGE, FLEX_CAR),
    'their_garage':     (GARAGE, FLEX_CAR),
    'their_car':        (GARAGE, FLEX_CAR),
    'their_apartment':  (ROOMS, LUX_CALM),
    'their_view':       (ROOMS, LUX_CALM),
    # KITCHEN not CAFE: the cafe clip is a smart modern interior, so as the "them"
    # side it read as aspirational and the contrast collapsed. A domestic kitchen
    # is unambiguously ordinary.
    'their_monday':     (KITCHEN, LUX_CALM),
    'their_weekend':    (CAFE, NIGHT),
    'their_first_car':  (GARAGE, FLEX_CAR),
    'same_age':         (CAFE, FLEX_CAR),
    'their_9_5':        (ROOMS, LUX_CALM),
    'their_commute':    (GARAGE, FLEX_CAR),
    'their_ceiling':    (ROOMS, LUX_CALM),
    'what_they_drive':  (GARAGE, FLEX_CAR),
    'their_plan':       (CAFE, EVENT),
    'their_tuesday':    (CAFE, TRAVEL),
}

# Format B is a montage under one (or one-switching) caption -- pure Malek lifestyle,
# no A-side needed, which is why all 25 of these were buildable immediately.
# Ordered so the LAST pool is always the payoff. The first pass ended
# 'why_you_want_money' on airline food trays under the caption "My Dream:" --
# a dream has to land on the car or the penthouse, never a meal tray. TRAVEL and
# FOOD now only appear mid-montage, never in the final slot.
B_ROUTE = {
    'why_you_want_money':   [FACE, TRAVEL, LUX_CALM, FLEX_CAR],
    'pov_you_made_it':      [NIGHT, LUX_CALM, FLEX_CAR],
    'every_mans_dream':     [TRAVEL, LUX_CALM, FLEX_CAR],
    'nothing_to_everything':[ROOMS, LUX_CALM, FLEX_CAR],
    'sleepless_nights':     [ROOMS, LUX_CALM, FLEX_CAR],
    'send_to_your_bro':     [NIGHT, NIGHT, FLEX_CAR],
    'grind_paid':           [FACE, EVENT, FLEX_CAR],
    'why_i_dont_sleep':     [FACE, TRAVEL, FLEX_CAR],
    'not_worth_it':         [TRAVEL, LUX_CALM, FLEX_CAR],
    'you_kept_going':       [ROOMS, LUX_CALM, FLEX_CAR],
    'what_4am_does':        [FACE, NIGHT, FLEX_CAR],
    'nobody_believed':      [ROOMS, FLEX_CAR],
    'he_said_hed_make_it':  [ROOMS, FLEX_CAR],
    'two_years_of_nos':     [ROOMS, EVENT],
    'this_was_the_goal':    [TRAVEL, LUX_CALM, FLEX_CAR],
    'never_gave_up':        [FACE, EVENT, FLEX_CAR],
    'why_you_started':      [ROOMS, LUX_CALM, FLEX_CAR],
    'they_laughed_first':   [ROOMS, FLEX_CAR],
    'screenshot_this':      [TRAVEL, LUX_CALM, FLEX_CAR],
    'one_day_it_clicks':    [FACE, EVENT, FLEX_CAR],
    'keep_going_bro':       [EVENT, LUX_CALM, FLEX_CAR],
    'could_be_you':         [NIGHT, LUX_CALM, FLEX_CAR],
}


def pick(pool, k):
    """Deterministic rotation so repeated pools don't reuse the same clip."""
    return pool[k % len(pool)]


def seg(entry, text):
    pool, cid, tin, tout = entry
    c = P(pool, cid)
    out = min(tout, c['dur'] - 0.1)
    if out - tin < 1.2:
        tin = max(0.0, out - 1.8)
    return {'src': c['file'], 'in': round(tin, 2), 'out': round(out, 2),
            'text': text}


def main():
    videos, errs = [], []

    for i, (tag, cap_a, cap_b) in enumerate(FORMAT_A):
        try:
            apool, bpool = A_ROUTE[tag]
            segs = [seg(pick(apool, i), cap_a),
                    seg(pick(apool, i + 3), cap_a),
                    seg(pick(bpool, i), cap_b),
                    seg(pick(bpool, i + 2), cap_b),
                    seg(pick(bpool, i + 5), cap_b)]
            videos.append({'name': 'A%02d_%s' % (i + 1, tag), 'segments': segs})
        except SystemExit as e:
            errs.append('A %s: %s' % (tag, e))

    for i, (tag, cap_a, cap_b) in enumerate(FORMAT_B):
        try:
            pools = B_ROUTE[tag]
            segs = []
            n = len(pools) + 2
            for j in range(n):
                pool = pools[min(j, len(pools) - 1)]
                # caption switches at the midpoint only when a turn line exists
                txt = cap_b if (cap_b and j >= n // 2) else cap_a
                segs.append(seg(pick(pool, i + j), txt))
            videos.append({'name': 'B%02d_%s' % (i + 1, tag), 'segments': segs})
        except SystemExit as e:
            errs.append('B %s: %s' % (tag, e))

    if errs:
        print('ERRORS:')
        for e in errs:
            print(' ', e)
        sys.exit(1)

    json.dump({'outdir': 'out_v2', 'videos': videos},
              open('spec2.json', 'w'), indent=1)
    tot = 0.0
    for v in videos:
        d = sum(s['out'] - s['in'] for s in v['segments'])
        tot += d
    print('%d videos, %d segments, mean %.1fs (ref medians: A 12.3s, B 14.3s)'
          % (len(videos), sum(len(v['segments']) for v in videos),
             tot / len(videos)))
    print('wrote spec2.json')


if __name__ == '__main__':
    main()
