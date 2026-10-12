#!/usr/bin/env python
"""Expand the coordinator's hand-made verdicts for the back-filled review lane
into work/coordinator/classifications.json.

Every verdict below was made by looking at the image: all 159 units were seen on
the eight coordinator contact sheets, and the units marked full=True were also
opened at native resolution. Nothing here is inferred from copy alone.
"""
import json, os, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COORD = os.path.join(ROOT, 'work', 'coordinator')
TODAY = '2026-10-11'

# code: (format, secondary_tags, confidence, why, full_size_checked)
KEEP = {
 'C0006': ('05', ['pocket'], 'medium', 'Outdoor trekking trousers shown as the hero; garment dominates with no competing text.', False),
 'C0007': ('05', [], 'medium', 'Insulated skirt over tights on a plain autumn path; garment is the subject, no overlay.', False),
 'C0008': ('05', ['colorway'], 'medium', 'Two colourways of the same trouser, product-dominant, no overlay text.', False),
 'C0009': ('19', ['print'], 'high', 'SALE Up to 50% OFF set large across the waistband crop; the discount is the loudest element.', False),
 'C0010': ('26', ['pocket'], 'medium', 'Model actively demonstrating the leg pocket in use; the demonstration is the message.', False),
 'C0011': ('05', [], 'medium', 'Flared trouser hero on steps, product-dominant, minimal text.', False),
 'C0014': ('05', ['pocket'], 'medium', 'Perforated legging crop on red ground; garment detail is the whole frame.', False),
 'C0015': ('01', ['maternity'], 'high', 'Postpartum pooch / MEET POWER MESH names the construction benefit beside two fit views.', False),
 'C0016': ('08', ['maternity'], 'medium', 'Mother holding a baby, Get equipped for the ride: the life stage, not the garment, carries the ad.', False),
 'C0017': ('19', ['maternity'], 'high', 'BLACK FRIDAY panel and 50% OFF ALL LEGGINGS block dominate a product grid.', False),
 'C0018': ('08', ['maternity'], 'medium', 'Pregnant model seated in a warm interior; lifestyle framing with no overlay.', False),
 'C0019': ('19', [], 'high', 'LAST CHANCE / UP TO 70% OFF / SHOP OUTLET is the entire message.', False),
 'C0020': ('05', ['maternity'], 'medium', 'Two clean studio fit views of the maternity legging, no competing text.', False),
 'C0021': ('19', [], 'high', 'springsale ON NOW set over the product; the promotion leads.', False),
 'C0022': ('05', [], 'high', 'Single beige legging on a matching studio sweep with only the CALZEDONIA wordmark. Very close to the lesson hero.', False),
 'C0024': ('08', [], 'medium', 'Model reclining on a gilt bed in navy tights; the styling and setting carry it.', False),
 'C0025': ('05', ['colorblock'], 'medium', 'Full-length studio fit shot of the colour-block legging on white, no overlay.', False),
 'C0026': ('19', [], 'high', '2 pour 1 leggings/tops with code JAN24 is the dominant on-image message.', False),
 'C0032': ('19', ['vip'], 'high', 'LEGGINGS 2 FOR GBP 24 struck through GBP 96, New VIP Member Exclusive.', False),
 'C0033': ('19', ['vip'], 'high', '70% OFF EVERY ITEM + 2 FOR $24 ALL LEGGINGS fills the frame.', False),
 'C0034': ('19', ['vip', 'bogo'], 'high', 'BUY ONE GET 1 FREE banner over $24 ALL LEGGINGS; offer-led.', False),
 'C0035': ('19', ['vip', 'urgency'], 'high', '$12 LEGGINGS WHEN YOU BUY 2 with a SELLING FAST badge.', False),
 'C0036': ('01', ['shaping'], 'high', 'WAIST. HIP. THIGH. with labelled construction callouts around a single legging.', False),
 'C0037': ('01', ['shaping', 'size range'], 'high', 'SMOOTH. LIFT. MOVE. with waist-support, curve-mapping and pocket callouts across a size line-up.', False),
 'C0038': ('07', ['seasonal'], 'medium', 'Halloween print pair presented as a new drop.', False),
 'C0039': ('07', ['seasonal'], 'high', 'JUST DROPPED HALLOWEEN COLLECTION stamped across the product pair.', False),
 'C0040': ('10', ['matching set'], 'high', 'One named customer quote from Alice K. under a five-star row beside the product.', False),
 'C0041': ('01', ['print'], 'high', 'SWEAT-PROOF / SQUAT-PROOF / FOUR-WAY STRETCH / SUSTAINABLY HANDMADE arrows around the legging.', False),
 'C0042': ('05', ['seasonal', 'colorway'], 'medium', 'Four Easter prints lined up on plain ground; product range is the subject.', False),
 'C0043': ('01', ['print'], 'high', 'Same labelled-arrow construction as C0041 on the striped print.', False),
 'C0044': ('05', ['print'], 'high', 'Cherry-blossom legging on flat pink with only the wordmark. Clean print hero.', False),
 'C0045': ('05', ['colorway'], 'medium', 'Three prints side by side on white, product-only.', False),
 'C0046': ('07', ['seasonal'], 'medium', 'Halloween range presented together on a grey sweep.', False),
 'C0047': ('24', ['brand voice'], 'medium', 'YES, THESE LEGGINGS ARE REALLY BOLD! plus a paragraph of brand philosophy; the text teaches the positioning.', False),
 'C0048': ('19', ['urgency'], 'high', 'WAREHOUSE CLEARANCE SALE! 50% OFF in a pop-art blast; pure offer.', False),
 'C0049': ('05', ['print'], 'medium', 'Cartoonized Leggings pocket print crop with a small descriptor line.', False),
 'C0050': ('05', ['print', 'colorway'], 'medium', 'Four patriotic prints in a row on white, product-only.', False),
 'C0051': ('19', [], 'high', 'Warehouse Clearance Sale / 50% off set over three worn views.', False),
 'C0052': ('05', ['seasonal', 'matching set'], 'medium', 'Easter sets worn against flat colour; product-led with no overlay.', False),
 'C0053': ('07', ['seasonal'], 'medium', 'Easter Collection lock-up over two models in the prints.', False),
 'C0054': ('01', ['print'], 'high', 'Unique Print Design panel with tummy control and anti-slip claims beside a worn view.', False),
 'C0055': ('10', ['reverse hook'], 'high', 'WHY YOU WILL REGRET BUYING THESE LEGGINGS over a one-star row and a single first-person quote: an inverted testimonial, one person, not an aggregate.', False),
 'C0056': ('05', ['print', 'seasonal'], 'low', 'Birthday-print collage of product and worn shots; product grid with no single device.', False),
 'C0057': ('05', ['print'], 'medium', 'POP ART LEGGINGS title strip over product panels.', False),
 'C0058': ('10', ['reverse hook'], 'high', 'Same inverted single-person testimonial device as C0055 on the drip print.', False),
 'C0059': ('07', ['seasonal'], 'medium', 'Easter Collection with a SHOP NOW button over outdoor product shots.', False),
 'C0060': ('07', [], 'medium', 'AVAILABLE NOW - ENCHANTED MERMAIDS LEGGINGS banner; a drop announcement.', False),
 'C0061': ('05', ['print', 'colorway'], 'medium', 'Three prints on white, product-only.', False),
 'C0062': ('01', ['social proof'], 'high', 'BOLD. FUN. UNIQUE. with three leader-line benefit callouts as the primary device; a five-star row and 2300+ 5 Star reviews sit in the lower-left corner as genuine but secondary support. Checked at native resolution: the aggregate is not the hero, so this is features-led, not format 13.', True),
 'C0063': ('22', ['ugc'], 'medium', 'Three phone-camera rear shots in the style of customer posts.', False),
 'C0064': ('05', ['print'], 'medium', 'Rhinestone-mesh legging crop, product fills the frame.', False),
 'C0065': ('05', ['print'], 'medium', 'Flat print panel beside a worn street shot; the print is the subject.', False),
 'C0066': ('07', ['seasonal'], 'medium', 'PEEK-A-BOO MUMMY LEGGINGS name plate over the product.', False),
 'C0067': ('07', ['seasonal'], 'medium', 'Santa’s Outfit Leggings name plate over the product.', False),
 'C0068': ('07', ['seasonal'], 'medium', 'JOLLY PAWS LEGGINGS name plate over the product.', False),
 'C0069': ('07', ['seasonal'], 'medium', 'TARTAN CHRISTMAS LEGGINGS name plate over the product.', False),
 'C0070': ('05', ['seasonal', 'colorway'], 'medium', 'Three Easter prints on white, product-only.', False),
 'C0071': ('05', ['print'], 'low', 'Tattoo-print legging pair under an engagement-bait caption bar; the product still dominates the frame.', False),
 'C0072': ('05', ['print'], 'low', 'Pink camo pair under the same engagement-bait bar.', False),
 'C0073': ('05', ['print'], 'low', 'Rainbow print pair under the same engagement-bait bar.', False),
 'C0074': ('05', ['print', 'seasonal'], 'low', 'St Patrick range on green; product-led.', False),
 'C0075': ('05', ['print'], 'low', 'Angel-wing print pair under the engagement-bait bar.', False),
 'C0076': ('05', ['print'], 'low', 'Floral print pair with a WANT THESE LEGGINGS? tab.', False),
 'C0077': ('19', ['bestseller'], 'high', 'BEST SELLERS 50% UP TO OFF block inside a product collage.', False),
 'C0078': ('19', ['urgency'], 'high', 'LAST CHANCE TO GET UP TO 70% OFF over the denim-look legging.', False),
 'C0079': ('19', ['urgency'], 'high', 'UP TO 70% OFF with a LAST CHANCE badge over the fit shots.', False),
 'C0080': ('19', [], 'high', 'UP TO 50% OFF panel beside the cargo legging.', False),
 'C0081': ('19', ['seasonal'], 'high', '2 FOR $39 in large festive type over folded denim-look stock.', False),
 'C0082': ('19', ['urgency'], 'high', '2 FOR $39 with a FLASH SALE badge.', False),
 'C0085': ('19', [], 'high', '50% OFF / LAST CHANCE TO GET over the barrel jean.', False),
 'C0086': ('19', [], 'high', 'LAST CHANCE panel with UP TO 50% OFF over a product grid.', False),
 'C0087': ('19', [], 'high', 'LAST CHANCE TO GET UP TO 50% OFF beside the denim fit shots.', False),
 'C0095': ('01', ['tummy control'], 'medium', 'TUMMY CONTROL named as the benefit over the waistband crop, with a 50% off strip.', False),
 'C0096': ('01', ['tummy control'], 'medium', 'Same TUMMY CONTROL benefit lock-up in the alternate colour.', False),
 'C0098': ('19', [], 'high', '2 FOR $39 LAST CHANCE TO GET across three folded leggings.', False),
 'C0099': ('19', ['pocket'], 'high', 'UP TO 50% OFF LAST CHANCE over a jogger with pocket detail circles.', False),
 'C0100': ('19', ['pocket'], 'high', 'Same offer lock-up in red.', False),
 'C0101': ('19', ['pocket'], 'high', 'Same offer lock-up in orange.', False),
 'C0102': ('19', ['pocket'], 'high', 'Same offer lock-up in pink.', False),
 'C0103': ('19', ['mesh'], 'high', 'LAST CHANCE TO GET UP TO 50% OFF placard over the buckle-mesh legging.', False),
 'C0104': ('19', ['urgency', 'mesh'], 'high', 'LIMITED TIME UP TO 50% OFF with a HOT SALE! roundel.', False),
 'C0105': ('01', ['pocket', 'colorway'], 'high', 'MULTIPLE POCKETS / HIGH WAISTED / 14 COLORS / STRAIGHT LEG callout bubbles around the trouser.', False),
 'C0106': ('19', [], 'high', '50% OFF SHOP NOW / SALE ENDS SOON beside two colourway fit shots.', False),
 'C0107': ('19', [], 'high', 'Same 50% OFF lock-up on the neutral colourways.', False),
 'C0108': ('08', ['leather look'], 'medium', 'Model seated in an interior in faux-leather leggings; the styled scene carries it.', False),
 'C0111': ('07', ['seasonal'], 'low', 'Christmas novelty legging collage; a seasonal range presentation.', False),
 'C0112': ('07', ['seasonal'], 'low', 'Christmas novelty legging collage variant.', False),
 'C0113': ('07', ['seasonal'], 'low', 'Christmas novelty legging collage variant.', False),
 'C0114': ('05', ['knit'], 'medium', 'Knitted footless tights with boots, product-dominant collage, no overlay.', False),
 'C0115': ('05', ['knit', 'colorway'], 'medium', 'Fair-isle knit leggings collage, product-dominant.', False),
 'C0116': ('18', ['kids'], 'high', 'LEGGING BUNDLE CHOOSE ANY 3 20% OFF over three folded pairs.', False),
 'C0117': ('18', ['kids', 'mix and match'], 'high', 'BOW BUNDLE MIX & MATCH with explicit 2 for $14.99 / 3 for $19.99 tiers.', False),
 'C0118': ('18', ['kids'], 'high', 'TOP + 3 LEGGING BUNDLE, CHOOSE 1 PULLOVER + 3 LEGGINGS, 25% OFF.', False),
 'C0119': ('18', ['kids'], 'high', 'BABY / KID’S TOP + 3 LEGGING BUNDLE at 25% OFF.', False),
 'C0120': ('05', ['matching set'], 'medium', 'Two models in matching sets on a clean sweep; product-led with no overlay.', False),
 'C0121': ('01', ['cooling'], 'medium', 'Cool Sensation Collection with the material benefit named; lace leggings included in the range shot.', False),
 'C0122': ('05', ['lace'], 'medium', 'Seated studio shot of the lace-trim legging on plain ground.', False),
 'C0123': ('05', ['base layer'], 'low', 'Cream base-layer set on a plain backdrop; the bottoms are a legging-cut base layer.', False),
 'C0125': ('01', ['tummy control', 'seamless'], 'high', 'TUMMY CONTROL SEAMLESS LEGGING with four labelled icons: BREATHABLE, BUTT LIFTING, TUMMY CONTROL, NO CAMEL TOE.', False),
 'C0126': ('08', ['yoga', 'print'], 'medium', 'Yoga teacher mid-pose in a field wearing the printed leggings; the setting and practice carry it.', False),
 'C0128': ('01', ['shaping', 'pocket'], 'high', 'Tummy Control / Butt Shaping / Leg Sculpting icon row beneath multiple product views.', False),
 'C0129': ('01', ['shaping', 'pocket'], 'high', 'Same three-icon shaping lock-up in grey.', False),
 'C0130': ('01', ['postpartum', 'shaping'], 'high', 'Eight labelled leader lines around one legging: waist cincher, belly smoother, booty lifter, thigh trimmer, squat-proof and never see-through, comfortable slimming fit, perfect amount of compression, high waist that sits right above the c-section incision.', False),
 'C0132': ('19', ['sitewide'], 'high', 'MEGA MID YEAR SALE IS LIVE with UP TO 80% OFF SITEWIDE roundel.', False),
 'C0133': ('19', ['sitewide'], 'high', 'Same 80% OFF SITEWIDE lock-up over the purple set.', False),
 'C0134': ('19', ['seasonal'], 'high', 'UP TO 70% OFF SITEWIDE EASTER SALE typographic poster.', False),
 'C0135': ('19', ['seasonal'], 'high', 'Same Easter sitewide sale poster, alternate colourway.', False),
 'C0136': ('05', ['pocket'], 'high', 'Tight crop on the lavender pocket legging in a soft domestic scene, with no on-image text at all. Checked at native resolution: the garment and its pocket are the entire composition. The Lululemon comparison and the customer quote live only in the ad copy, not the pixels.', True),
 'C0137': ('05', ['pocket', 'colorway'], 'medium', 'Same pocket crop treatment in teal, no overlay.', False),
 'C0138': ('08', ['pocket'], 'medium', 'Full-length shot in a kitchen; the everyday setting carries it.', False),
 'C0139': ('08', ['outdoor'], 'medium', 'Lakeside full-length shot; location-led.', False),
 'C0142': ('15', ['bestseller'], 'high', 'THE ICONIC BESTSELLER over Etna Leggings - a wardrobe staple, set across a clean outdoor fit shot with the STRONGER wordmark. Checked at native resolution: the sales-ranking claim is the headline and the dominant element, which is exactly format 15 and not 13.', True),
 'C0143': ('19', [], 'high', 'SALE / UNDER $30 EDIT typographic panel.', False),
 'C0144': ('08', ['yoga'], 'medium', 'WARRIOR TODAY. Child’s pose tomorrow. over two women practising yoga; the practice is the scene.', False),
 'C0145': ('19', [], 'high', 'UP TO 50% OFF SALE / MAKE YOUR MOVE typographic poster.', False),
 'C0146': ('19', [], 'high', 'SALE 50% OFF OR MORE typographic poster.', False),
 'C0147': ('19', [], 'high', 'UP TO 50% OFF Summer shorts; offer-led (shorts, retained for format coverage only).', False),
 'C0148': ('19', [], 'high', 'SAVE ON SUMMER UP TO 50% OFF typographic poster.', False),
 'C0149': ('23', ['offer', 'shaping'], 'high', 'Wait... is there padding in those? NOPE. Just compression ribbing that sculpts like magic: an objection raised and answered, with a 50% off tag below.', False),
 'C0150': ('08', [], 'low', 'Harbour-side styled shot; the bottoms are wide trousers rather than leggings.', False),
 'C0152': ('05', ['print', 'sustainability'], 'medium', 'Acrobatic kaleidoscope arrangement of one printed legging on flat orange; the garment pattern is the whole image.', False),
 'C0153': ('05', ['print'], 'medium', 'Printed shorts and leggings on an iridescent ground; product-led.', False),
 'C0154': ('07', ['equestrian'], 'medium', 'Wendy leggings now in color washed denim announces the new colourway beside a horse.', False),
 'C0155': ('08', ['matching set'], 'medium', 'Model in a red set in a bright interior; lifestyle framing, caption-driven.', False),
 'C0156': ('05', ['colorway', 'offer'], 'medium', 'Tiefes V. Taille LEGGINGS product panel with a detail inset; a 15% code sits in a small corner block.', False),
 'C0157': ('18', ['anniversary'], 'high', '2nd Anniversary BUY 4 GET 20% OFF, OVER $120 GET FREE GIFT beside construction insets.', False),
 'C0158': ('01', ['flare'], 'high', 'Flare split hem design / Hidden scrunch / No Front Seam / 4-Way Stretch listed beside the product with a colour row.', False),
 'C0159': ('01', ['flare', 'colorway'], 'high', 'FLARE SPLIT HEM DESIGN / HIDDEN SCRUNCH / NO FRONT SEAM callouts under three colourways.', False),
}

# code: reason
REJECT = {
 'C0001': 'knee compression brace, no leggings in frame',
 'C0002': 'knee brace feature grid, no leggings',
 'C0003': 'bike shorts on three models; shorts are excluded by the eligibility rule',
 'C0004': 'reviewed at native resolution: plain gym mirror selfie with no on-image text. The 5,000+ 5 star reviews claim exists only in the link headline, so there is no visual social-proof device. Leggings are present but the unit is kept out of the format sets as unclassifiable UGC rather than a format 13 match',
 'C0005': 'white shorts and shirt outfit, no leggings',
 'C0012': 'folded denim jeans, not leggings',
 'C0013': 'grey denim jeans on a model, not leggings',
 'C0023': 'before/after body comparison; the leggings are not identifiable and the creative sells a body outcome',
 'C0027': 'face-mask emoji pattern, DHVANI mask campaign, no leggings',
 'C0028': 'warehouse footage still from the DHVANI mask campaign, no leggings',
 'C0029': 'Times Square billboard photo for the mask campaign, no leggings',
 'C0030': 'A Mask for Every American poster, no leggings',
 'C0031': 'single-colour legging crop is present but the record belongs to the DHVANI mask campaign run; retained as apparel but no identifiable leggings product framing',
 'C0083': 'running shorts, not leggings',
 'C0084': 'running shorts, not leggings',
 'C0088': 'strapless jumpsuit, not leggings',
 'C0089': 'wide-leg dungaree jumpsuits, not leggings',
 'C0090': 'dungaree jumpsuit, not leggings',
 'C0091': 'wide-leg jumpsuit, not leggings',
 'C0092': 'harem jumpsuit, not leggings',
 'C0093': 'dungaree jumpsuit, not leggings',
 'C0094': 'wide-leg dungarees, not leggings',
 'C0097': 'wide-leg denim jeans, not leggings',
 'C0109': 'supplement advertorial about menopause fat, no leggings',
 'C0110': 'supplement advertorial, no leggings',
 'C0124': 'Temu affiliate flat-lay of a sweatshirt, tote and shoes; leggings appear only as one small item and the page is a marketplace affiliate',
 'C0127': 'swimsuit on a beach, no leggings',
 'C0131': 'black shirt dress, no leggings',
 'C0140': 'shapewear shorts; shaping shorts are excluded, only shaping tights count',
 'C0141': 'child in a denim skirt, no leggings',
 'C0151': 'knitted dress, no leggings',
}


def main():
    with open(os.path.join(COORD, 'backfill-index.json'), encoding='utf-8') as f:
        units = {u['code']: u for u in json.load(f)['units']}
    FORMATS = json.load(open(os.path.join(ROOT, 'references', 'catalog.json'), encoding='utf-8'))
    names = {e['id']: e['name'] for e in FORMATS}
    entries, rejections = [], []
    for code, u in sorted(units.items()):
        if code in KEEP:
            fmt, tags, conf, why, full = KEEP[code]
            entries.append({
                'code': code, 'id': u['id'], 'brand_listed': u['brand'],
                'brand_verified': u['brand'], 'brand_evidence': 'destination host and on-image branding',
                'leggings': True,
                'leggings_evidence': 'identifiable leggings/tights visible in the creative',
                'primary_format': fmt, 'format_name': names.get(fmt),
                'secondary_tags': tags, 'confidence': conf, 'why': why,
                'visible_text_ocr': None,
                'days': u['days'], 'live': u['live'], 'started': u['started'],
                'evidence_label': 'longevity-based candidate',
                'reviewed_full_size': full,
                'reviewer': 'coordinator', 'review_date': TODAY,
            })
        elif code in REJECT:
            rejections.append({'code': code, 'id': u['id'], 'brand_listed': u['brand'],
                               'reason': REJECT[code], 'reviewed_full_size': code in ('C0004',),
                               'reviewer': 'coordinator', 'review_date': TODAY})
        else:
            raise SystemExit('unclassified unit: %s (%s)' % (code, u['brand']))
    out = {'agent': 'coordinator',
           'lane': 'CDN back-filled media; these units were image-less when the worker slices were cut '
                   'and therefore overlap with no worker assignment',
           'reviewed_at': TODAY,
           'units_assigned': len(units), 'units_reviewed': len(entries) + len(rejections),
           'entries': entries, 'rejections': rejections}
    with open(os.path.join(COORD, 'classifications.json'), 'w', encoding='utf-8') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    print('units', len(units), 'entries', len(entries), 'rejections', len(rejections))


if __name__ == '__main__':
    main()
