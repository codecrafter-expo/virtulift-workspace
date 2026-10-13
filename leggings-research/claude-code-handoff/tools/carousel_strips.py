#!/usr/bin/env python
"""Compose each carousel ad's cards into one ordered filmstrip for review.

These strips are DERIVED REVIEW AIDS, not creative and not source assets. Every
original card image remains stored individually in media/ and is referenced by
work/coordinator/carousel-media.json. A strip exists so a reviewer judges the
whole carousel rather than one card, and so a recreation reference shows the
real card order.

Strips are written to media/strips/ and named strip_<ad_id>.jpg.
"""
import os, json, argparse
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MEDIA = os.path.join(ROOT, 'work', 'coordinator', 'carousel-media.json')
STRIPS = os.path.join(ROOT, 'media', 'strips')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--card', type=int, default=430, help='px per card in the strip')
    a = ap.parse_args()
    data = json.load(open(MEDIA, encoding='utf-8'))
    os.makedirs(STRIPS, exist_ok=True)
    try:
        f1 = ImageFont.truetype('arialbd.ttf', 26)
        f2 = ImageFont.truetype('arial.ttf', 20)
    except Exception:
        f1 = f2 = ImageFont.load_default()
    made, skipped = 0, 0
    index = {}
    for ad_id, rec in data.items():
        cards = [c for c in rec['cards'] if c.get('local_image')]
        if not cards:
            skipped += 1
            continue
        out = os.path.join(STRIPS, 'strip_%s.jpg' % ad_id)
        rel = 'media/strips/strip_%s.jpg' % ad_id
        index[ad_id] = {'strip': rel, 'cards_shown': len(cards),
                        'cards_total': rec.get('card_count_total'),
                        'truncated': rec.get('truncated', False)}
        if os.path.exists(out):
            continue
        cw, hdr, lab = a.card, 46, 34
        W = cw * len(cards)
        H = cw + hdr + lab
        strip = Image.new('RGB', (W, H), (255, 255, 255))
        d = ImageDraw.Draw(strip)
        d.rectangle([0, 0, W, hdr], fill=(24, 24, 28))
        note = ('CAROUSEL - %d cards in order (derived review strip; originals stored separately)'
                % rec.get('card_count_total', len(cards)))
        d.text((12, 11), note[:int(W / 9)], fill=(255, 255, 255), font=f1)
        for i, c in enumerate(cards):
            x = i * cw
            try:
                im = Image.open(os.path.join(ROOT, c['local_image'])).convert('RGB')
                im.thumbnail((cw - 10, cw - 10))
                strip.paste(im, (x + (cw - im.width) // 2, hdr + (cw - im.height) // 2))
            except Exception:
                d.text((x + 12, hdr + cw // 2), 'missing', fill=(200, 0, 0), font=f2)
            d.rectangle([x + 2, hdr + 2, x + cw - 3, hdr + cw - 3], outline=(200, 200, 208))
            d.text((x + 10, hdr + cw + 6), 'card %d/%d' % (i + 1, len(cards)),
                   fill=(20, 20, 20), font=f2)
        strip.save(out, quality=86)
        made += 1
    json.dump(index, open(os.path.join(ROOT, 'work', 'coordinator', 'carousel-strips.json'),
                          'w', encoding='utf-8'), indent=1)
    print(json.dumps({'strips_built_this_run': made, 'total_strips': len(index),
                      'carousel_ads_without_any_card_image': skipped}))


if __name__ == '__main__':
    main()
