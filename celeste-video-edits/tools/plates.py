"""plates.py - build the one overlay PNG each clip gets, placed around what is already there.

TWO THINGS GO ON EVERY CLIP.

  CELESTE L'AMOUR   top centre, on screen for the whole run. Small, letterspaced,
                    cream, carried by a blurred shadow rather than a bar - the brief
                    is that it is always legible and never the loudest thing in frame.

  THE OFFER BLOCK   BUY 1 / GET 1 FREE / 2 PAIRS FOR $49.95 / SHOP NOW, rebuilt to the
                    measurements taken off out/video/hero-12s.mp4: left margin x 0.069,
                    Impact at cap height 118 for the two hero lines (cream #FDF3DD then
                    lime #DCF4A1), Arial Bold at cap 26 and 23 for the two small lines,
                    cap tops 0.650 / 0.732 / 0.808 / 0.842, a dark gradient scrim under
                    the block and a blurred black shadow behind every glyph.

WHERE THEY GO IS NOT FIXED. Both are placed against the maps built by audit.py and
subject.py: the creator's own burned-in captions, their face, where they move and how
much detail is in the frame. The offer block starts at the hero film's own geometry and
only moves when that position would sit on top of something that matters - and it moves
as little as it can, because the reference placement is the approved one.

A clip where nothing can be placed cleanly is not silently fudged: `conflict` in the
sidecar records what the chosen position still costs, so review can see it.

  python tools/plates.py --ids data/ids.txt
"""
import argparse
import json
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

W, H = 1080, 1920
CONDENSED = 'C:/Windows/Fonts/impact.ttf'
BOLD = 'C:/Windows/Fonts/arialbd.ttf'
CREAM = (253, 243, 221, 255)
LIME = (220, 244, 161, 255)

LEFT = int(0.069 * W)
HERO_CAP, SUB_CAP, CTA_CAP = 118, 26, 23
ROWS = [('BUY 1', 'hero', CREAM), ('GET 1 FREE', 'hero', LIME),
        ('2 PAIRS FOR $49.95', 'sub', CREAM), ('SHOP NOW', 'cta', CREAM)]
# Cap tops of the four lines in the reference film, as fractions of H. The gaps
# between them are what makes the block read as one unit, so the block moves as a
# rigid body: only OFFER_REF[0] is searched for, the rest follow by these offsets.
OFFER_REF = [0.650, 0.732, 0.808, 0.842]
OFFER_DELTA = [t - OFFER_REF[0] for t in OFFER_REF]
OFFER_BOTTOM_PAD = CTA_CAP / float(H)          # cap bottom of the last line
OFFER_HEIGHT = OFFER_DELTA[-1] + OFFER_BOTTOM_PAD

WORDMARK = "CELESTE L'AMOUR"
WORDMARK_CAP = 30            # between the 26 of the price line and the hero lines:
                             # readable at a glance, nowhere near shouting
WORDMARK_TRACK = 0.17        # letterspacing as a fraction of cap height
WORDMARK_HOME = 0.058        # where it wants to be, if the top of frame is free
WORDMARK_MIN = 0.022         # and it may go UP as well as down. Several clips burn
                             # their caption across y 0.08-0.22 for the whole run,
                             # and a search that only moved downward pushed the
                             # wordmark to a third of the way down the frame, which
                             # is not "top middle" by any reading. Above the caption
                             # is both nearer home and more obviously the top.
# How far down it may be pushed and still read as "top middle", which is what the
# brief asked for. This was 0.300, and on five clips the placer used all of it to
# dodge a face - stranding the wordmark a quarter of the way down the frame, across
# a creator's chest. Three separate reviewers called those out as misplaced, and on
# a pale sweatshirt the cream type was close to unreadable as well. A face in the
# top band is a smaller problem than a wordmark that is no longer at the top, so the
# band is now tight and the face weight below does the work of choosing within it.
WORDMARK_MAX = 0.105

BANDS = 24

# OCR reports every piece of text in frame, and most of it is not the creator's.
# A water-bottle label, a picture frame on the wall and a hob dial all become
# "occupied" bands and push the overlays somewhere worse for no reason. A burned-in
# caption is confident, big enough to read, and stays up for most of a second;
# background lettering is none of those. Anything that fails is still counted, at a
# fraction of the weight, because a block sitting over a busy shelf is not ideal
# either - it just is not a collision.
CAP_CONF, CAP_H, CAP_DWELL, CAP_RECUR = 0.55, 0.010, 0.40, 3
INCIDENTAL_WEIGHT = 0.30


def font_for_cap(path, cap_px):
    """Pick the point size whose capital-H height is closest to cap_px.

    Measured, not computed: the ratio of cap height to point size differs per face,
    and matching the reference means matching the cap heights it was measured at.
    """
    best, bd = None, 1e9
    for size in range(10, 260):
        f = ImageFont.truetype(path, size)
        b = f.getbbox('H')
        d = abs((b[3] - b[1]) - cap_px)
        if d < bd:
            best, bd = f, d
    return best


def cap_h(f):
    b = f.getbbox('H')
    return b[3] - b[1]


def tracked_width(f, text, track_px):
    w = 0
    for ch in text:
        w += f.getlength(ch) + track_px
    return w - track_px if text else 0


def draw_tracked(d, xy, text, f, fill, track_px):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=f, fill=fill, anchor='ls')
        x += f.getlength(ch) + track_px


# ---------------------------------------------------------------- placement


def caption_occupancy(audit):
    """Rebuild the occupancy map, weighting real captions over incidental text.

    audit.py stores a flat map that counts every OCR box equally. That is the right
    thing for it to record and the wrong thing to place against.
    """
    dur = max(1e-6, audit.get('duration') or 0)
    cover = [0.0] * BANDS
    boxes = audit.get('boxes', [])
    # Recurrence counted once, on a grid, instead of comparing every box with every
    # other box. The pairwise version was O(n^2) on clips with thousands of OCR
    # boxes and turned a plate rebuild into a ten-minute job.
    cell = {}
    for b in boxes:
        key = (int(b['fy'] / 0.02), int(b['fx'] / 0.04))
        cell[key] = cell.get(key, 0) + 1

    def recurs(b):
        gy, gx = int(b['fy'] / 0.02), int(b['fx'] / 0.04)
        return sum(cell.get((gy + dy, gx + dx), 0)
                   for dy in (-1, 0, 1) for dx in (-1, 0, 1))

    for b in boxes:
        span = max(0.0, b['t1'] - b['t0'])
        strong = (b.get('conf', 0) >= CAP_CONF and b['fh'] >= CAP_H
                  and span >= CAP_DWELL)
        if strong:
            # A caption RECURS. OCR hallucinates short strings out of body and
            # background shapes - 'AWH', 'RIE', 'Eser' - at 0.6 confidence in boxes
            # 14-18% of frame high, which clear every threshold above. Each of those
            # was read exactly once; the one real caption that collided with a block
            # in this set was read 25 times in the same place.
            strong = recurs(b) >= CAP_RECUR
        w = 1.0 if strong else INCIDENTAL_WEIGHT
        y0, y1 = b['fy'] * BANDS, (b['fy'] + b['fh']) * BANDS
        for k in range(BANDS):
            if y1 > k and y0 < k + 1:
                cover[k] += w * span
    return [min(1.0, c / dur) for c in cover]


def band_cost(audit, subject, k, weights):
    """What it costs to put text in band k of this clip."""
    occ = audit.get('_occ') or audit['occupancy']
    text = occ[k] if k < len(occ) else 0.0
    face = subject['face'][k] if k < len(subject['face']) else 0.0
    motion = subject['motion'][k] if k < len(subject['motion']) else 0.0
    detail = subject['detail'][k] if k < len(subject['detail']) else 0.0
    wt, wf, wm, wd = weights
    return wt * text + wf * face + wm * motion + wd * detail


def span_cost(audit, subject, y0, y1, weights):
    """Cost of a block spanning y0..y1 (fractions of H), area-weighted per band."""
    total = 0.0
    b0, b1 = y0 * BANDS, y1 * BANDS
    for k in range(BANDS):
        lo, hi = max(b0, k), min(b1, k + 1)
        if hi > lo:
            total += (hi - lo) * band_cost(audit, subject, k, weights)
    return total


# Covering the creator's caption, or her face, is what actually ruins a frame, so
# those two dominate. Motion and detail are TIE-BREAKERS and nothing more.
#
# They were four times this weight in the first pass, and the result was that the
# offer block drifted up to y 0.29 on a dozen clips - because motion and detail are
# normalised per clip, so the busiest band always scores 1.0, and on a leggings video
# the busiest band is always the legs. The block was being pushed off the product by
# the product. The drift penalty below is now the counterweight: leaving the hero
# film's own geometry has to be paid for, and only a real collision can afford it.
W_WORDMARK = (14.0, 11.0, 0.35, 0.25)
W_OFFER = (12.0, 10.0, 0.35, 0.25)
DRIFT_WORDMARK = 9.0
DRIFT_OFFER = 14.0


def search(lo, hi, home, height, audit, subject, weights, drift, step=0.004):
    """Cheapest placement for a block of `height`, paying `drift` to leave `home`.

    `home` is always evaluated exactly, whatever the step lands on, so an unobstructed
    clip gets the reference geometry to the pixel rather than the nearest multiple of
    the step size.
    """
    cands = [home]
    y = lo
    while y <= hi:
        cands.append(round(y, 4))
        y += step
    best, best_c = home, 1e9
    for y in cands:
        if y < lo or y > hi:
            continue
        c = span_cost(audit, subject, y, y + height, weights) + drift * abs(y - home)
        if c < best_c - 1e-9:
            best, best_c = y, c
    return best, round(best_c, 3)


def place_wordmark(audit, subject):
    f = font_for_cap(BOLD, WORDMARK_CAP)
    h = (cap_h(f) + 10) / float(H)          # cap height plus breathing room
    return search(WORDMARK_MIN, WORDMARK_MAX, WORDMARK_HOME, h,
                  audit, subject, W_WORDMARK, DRIFT_WORDMARK)


# The scrim is wider than the type it carries, and it dims whatever is under it.
# One clip came back with the creator's own caption washed from solid white to
# mid-grey for its whole runtime - not covered, but degraded. Dimming is a much
# smaller harm than obscuring, so the scrim's reach is costed too, at a quarter of
# the weight: enough to prefer a position that keeps a caption clean, not enough to
# drag the block away from the reference geometry on its own.
W_SCRIM = (3.0, 0.0, 0.0, 0.0)
SCRIM_LEAD = 0.09


def place_offer(audit, subject, wordmark_top, wordmark_h):
    """Start at the reference geometry, move only as far as the frame forces."""
    floor = max(0.250, wordmark_top + wordmark_h + 0.030)   # never crowd the wordmark
    home = max(OFFER_REF[0], floor)

    def total(y):
        bottom = y + OFFER_HEIGHT
        scrim_end = 1.0 if bottom >= 0.80 else min(1.0, bottom + 0.12)
        return (span_cost(audit, subject, y, bottom, W_OFFER)
                + span_cost(audit, subject, max(0.0, y - SCRIM_LEAD), scrim_end,
                            W_SCRIM))

    best, best_c = home, 1e9
    y = floor
    cands = [home]
    while y <= 0.680:
        cands.append(round(y, 4))
        y += 0.004
    for c in cands:
        if c < floor or c > 0.680:
            continue
        v = total(c) + DRIFT_OFFER * abs(c - home)
        if v < best_c - 1e-9:
            best, best_c = c, v
    return best, round(best_c, 3)


# ---------------------------------------------------------------- rendering


def scrim_for(d, y0, y1):
    """Dark gradient under the offer block.

    A block that reaches the lower third gets the reference film's own scrim: one long
    ramp from 0 at (top - 0.09) to 140 at the bottom edge, power 0.7. A block that has
    been lifted gets a soft band instead - ramp in, hold, ramp out - because the long
    ramp would darken half a frame the block no longer sits in.
    """
    def ramp(a, b, shape, invert=False):
        # int() truncation can put the first row a fraction of a pixel ABOVE `a`,
        # which makes t slightly negative - and a negative base with a fractional
        # exponent is a complex number, not a dark pixel. Clamp rather than round.
        for y in range(int(max(0, a)), int(max(0, b))):
            t = min(1.0, max(0.0, (y - a) / max(1.0, (b - a))))
            if invert:
                t = 1.0 - t
            d.line([(0, y), (W, y)], fill=(0, 0, 0, int(140 * (t ** shape))))

    if y1 >= 0.80:
        ramp((y0 - 0.09) * H, float(H), 0.7)
        return
    lead, trail = 0.10, 0.12
    ramp((y0 - lead) * H, y0 * H, 0.8)
    d.rectangle([0, int(y0 * H), W, int(y1 * H)], fill=(0, 0, 0, 140))
    ramp(y1 * H, min(float(H), (y1 + trail) * H), 1.4, invert=True)


BRIGHT_BEHIND = 132      # mean luma, 0-255, above which the wordmark needs a halo


def background_luma(src_dir, vid, y0, y1, samples=24):
    """Mean brightness of the footage behind the wordmark, over the whole clip.

    Sampled rather than exhaustive: the question is whether this clip is broadly
    light or broadly dark behind the title, not what any single frame does.
    """
    import cv2
    path = os.path.join(src_dir, vid + '.mp4')
    cap = cv2.VideoCapture(path)
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
    if not n or not h:
        cap.release()
        return 0.0
    step = max(1, n // samples)
    a, b = int(y0 * h), max(int(y0 * h) + 1, int(y1 * h))
    vals, i = [], 0
    while len(vals) < samples:
        ok = cap.grab()
        if not ok:
            break
        if i % step == 0:
            ok, f = cap.retrieve()
            if ok and f is not None:
                vals.append(float(cv2.cvtColor(f[a:b], cv2.COLOR_BGR2GRAY).mean()))
        i += 1
    cap.release()
    return sum(vals) / len(vals) if vals else 0.0


def build(audit, subject, bright_behind=False):
    f_hero = font_for_cap(CONDENSED, HERO_CAP)
    f_sub = font_for_cap(BOLD, SUB_CAP)
    f_cta = font_for_cap(BOLD, CTA_CAP)
    f_mark = font_for_cap(BOLD, WORDMARK_CAP)
    fonts = {'hero': f_hero, 'sub': f_sub, 'cta': f_cta}

    mark_h = (cap_h(f_mark) + 10) / float(H)
    mark_top, mark_cost = place_wordmark(audit, subject)
    offer_top, offer_cost = place_offer(audit, subject, mark_top, mark_h)
    tops = [offer_top + d for d in OFFER_DELTA]

    # The two blocks are drawn on separate layers first, purely so each one's real
    # ink bounding box can be measured. Verification compares those boxes against the
    # creator's captions; comparing against the full frame width instead would report
    # a collision whenever anything at all shared a row with the centred wordmark.
    wm_layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    dw = ImageDraw.Draw(wm_layer)
    track = WORDMARK_TRACK * cap_h(f_mark)
    tw = tracked_width(f_mark, WORDMARK, track)
    draw_tracked(dw, ((W - tw) / 2.0, mark_top * H + cap_h(f_mark)),
                 WORDMARK, f_mark, CREAM, track)

    of_layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    do = ImageDraw.Draw(of_layer)
    for (text, key, fill), top in zip(ROWS, tops):
        f = fonts[key]
        do.text((LEFT, top * H + cap_h(f)), text, font=f, fill=fill, anchor='ls')

    ink = Image.alpha_composite(wm_layer, of_layer)

    scrim = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    scrim_for(ImageDraw.Draw(scrim), tops[0], tops[-1] + OFFER_BOTTOM_PAD)

    # Every glyph carries its own blurred black backing. This is what lets the
    # wordmark sit over a bright window or a white wall with no bar behind it.
    # Shadow has to be scaled to the type it carries. The reference's blur of 9 is
    # tight against a 118px cap and reads as a contact shadow; against the 30px cap
    # of the wordmark the same blur is a vague cloud, and cream on a white ceiling
    # came out barely legible. The offer block therefore keeps the reference value
    # exactly, and the wordmark gets a two-part shadow instead: a near-opaque one at
    # blur 3 that draws an edge around every glyph, under a soft one at blur 12 that
    # lifts it off whatever is behind. Still no bar, still cream.
    # On a pale ceiling the wordmark is cream on cream and the glyph shadows are not
    # enough - two clips came back from review with the brand title unreadable for
    # most of their runtime, which fails the one thing it has to do. Where the
    # footage behind it is bright, a third shadow pass goes on: very low alpha, very
    # wide blur, so it reads as a faint vignette rather than a bar and stays off the
    # 'high impact' line. Measured per clip, so dark clips are untouched and only
    # the ones that need it change.
    wm_passes = [(120, 12), (235, 3)]
    if bright_behind:
        wm_passes.insert(0, (105, 30))

    shadow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for layer, passes in ((of_layer, ((200, 9),)),
                          (wm_layer, tuple(wm_passes))):
        alpha = layer.split()[3]
        for a, blur in passes:
            s = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            s.paste((0, 0, 0, a), (0, 0, W, H), alpha)
            shadow = Image.alpha_composite(shadow, s.filter(ImageFilter.GaussianBlur(blur)))

    plate = Image.alpha_composite(Image.alpha_composite(scrim, shadow), ink)

    def frac_bbox(layer):
        b = layer.getbbox()
        if not b:
            return None
        return [round(b[0] / W, 4), round(b[1] / H, 4),
                round(b[2] / W, 4), round(b[3] / H, 4)]

    meta = {
        'wordmark_ink': frac_bbox(wm_layer), 'offer_ink': frac_bbox(of_layer),
        'wordmark_top': round(mark_top, 4), 'wordmark_cost': mark_cost,
        'wordmark_moved': round(mark_top - WORDMARK_HOME, 4),
        'offer_top': round(offer_top, 4), 'offer_cost': offer_cost,
        'offer_moved': round(offer_top - OFFER_REF[0], 4),
        'offer_tops': [round(t, 4) for t in tops],
        'offer_bottom': round(tops[-1] + OFFER_BOTTOM_PAD, 4),
        'scrim_mode': 'low' if (tops[-1] + OFFER_BOTTOM_PAD) >= 0.80 else 'band',
    }
    return plate, meta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ids', default=os.path.join(HERE, 'data', 'ids.txt'))
    ap.add_argument('--audit', default=os.path.join(HERE, 'data', 'audit'))
    ap.add_argument('--subject', default=os.path.join(HERE, 'data', 'subject'))
    ap.add_argument('--out', default=os.path.join(HERE, 'data', 'plates'))
    ap.add_argument('--src', default=None,
                    help='source clips; enables the bright-background halo test')
    ap.add_argument('--only', default=None)
    a = ap.parse_args()

    ids = [x.strip() for x in open(a.ids, encoding='utf-8') if x.strip()]
    if a.only:
        ids = [x for x in ids if x in set(a.only.split(','))]
    os.makedirs(a.out, exist_ok=True)

    index = {}
    for vid in ids:
        ap_, sp_ = os.path.join(a.audit, vid + '.json'), os.path.join(a.subject, vid + '.json')
        if not (os.path.exists(ap_) and os.path.exists(sp_)):
            print('skip %s (missing audit or subject)' % vid)
            continue
        audit = json.load(open(ap_, encoding='utf-8'))
        subject = json.load(open(sp_, encoding='utf-8'))
        audit['_occ'] = caption_occupancy(audit)
        bright = False
        if a.src:
            f = font_for_cap(BOLD, WORDMARK_CAP)
            h = (cap_h(f) + 10) / float(H)
            wm, _ = place_wordmark(audit, subject)
            luma = background_luma(a.src, vid, wm, wm + h)
            bright = luma >= BRIGHT_BEHIND
        plate, meta = build(audit, subject, bright)
        meta['bg_luma_bright'] = bool(bright)
        plate.save(os.path.join(a.out, vid + '.png'))
        index[vid] = meta
        print('%s  wordmark %.3f (%+.3f)  offer %.3f (%+.3f)  %s%s'
              % (vid, meta['wordmark_top'], meta['wordmark_moved'],
                 meta['offer_top'], meta['offer_moved'], meta['scrim_mode'],
                 '  +halo' if meta.get('bg_luma_bright') else ''))
    with open(os.path.join(a.out, 'index.json'), 'w', encoding='utf-8') as f:
        json.dump(index, f, indent=1)
    print('wrote %d plates' % len(index))


if __name__ == '__main__':
    main()
