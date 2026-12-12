"""
rules.py - what counts as a brand name or an off-page offer, for a given landing page.

Generalises the deterministic BRAND_TERMS table from the Foreplay static pipeline
(analysis/foreplay_static1/tools/ads_facts.py) to video, and adds an OFFER table driven
by data/landing_page.json so the same engine can be pointed at any PDP.

Every rule carries a `kind` so the editor can choose the right treatment:
  wordmark / handle / watermark -> mask the pixels, mute the word
  price / promo / cta / policy  -> mask the pixels, mute the phrase
A term is only "off-page" if it contradicts the landing page; the page's OWN price and
offer are whitelisted and deliberately survive the edit.
"""
import json
import os
import re

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_page(path=None):
    return json.load(open(path or os.path.join(HERE, 'data', 'landing_page.json'), encoding='utf-8'))


# --- competitor + marketplace brands -------------------------------------------------
BRANDS = [
    'halara', 'lululemon', 'lulu lemon', 'gymshark', 'gym shark', 'alo yoga', 'aloyoga',
    'vuori', 'aerie', 'offline by aerie', 'shein', 'temu', 'crz yoga', 'crzyoga',
    'comfrt', 'chiccurve', 'chic curve', 'hugcurve', 'hug curve', 'fabletics', 'athleta',
    'nike', 'adidas', 'under armour', 'old navy', 'amazon', 'walmart', 'target',
    'skims', 'spanx', 'buffbunny', 'nvgtn', 'oner active', 'echt', 'yitty', 'popflex',
]

# Halara product-line names ride along with the brand and must go too.
PRODUCT_LINES = [
    'so cinched', 'socinched', 'ultra sculpt', 'cloudful', 'softlyzero', 'breezeful',
    'magic wrap', 'wunder under', 'fast and free', 'vital seamless',
]

# TikTok-Shop-native calls to action that make no sense on a Shopify PDP.
CTA = [
    'link in bio', 'linkinbio', 'orange cart', 'yellow cart', 'yellow basket',
    'tiktok shop', 'tiktokshop', 'shop button', 'click the cart', 'tap the cart',
    'add to cart below', 'cart below', 'in my bio', 'check my bio', 'comment link',
    'swipe up', 'use my code', 'creator code', 'affiliate link',
]

# Dated / urgency promos - they expire and cannot be reused in an evergreen ad.
PROMO = [
    'black friday', 'cyber monday', 'boxing day', 'prime day', 'flash sale',
    'today only', 'ends tonight', 'ends today', 'last day', 'limited time',
    'while supplies last', 'lowest price', 'biggest sale', 'sale ends', 'doorbuster',
    'bogo', 'buy one get one', 'clearance',
]

# Policy claims the brand cannot legally make (see memory: celeste-no-free-exchanges).
POLICY = [
    'free exchanges', 'free exchange', 'free returns', 'free return',
    'free shipping',
    'money back guarantee', 'day guarantee',
]

# Require cents, or at least two digits. A bare "$1" / "$4" is almost always a speech-to-text
# artifact ("a dollar", a truncated "$19.95"), and matching it made QC report price leaks that
# were never in the video.
PRICE_RE = re.compile(r'\$\s?(?:\d{2,4}(?:[.,]\d{2})?|\d[.,]\d{2})')
# A bare percentage is almost never an offer in speech - "100% recommend", "100% cotton",
# "95% of people". Require the word that makes it a discount.
PCT_RE = re.compile(r'\b\d{1,3}\s?%\s*(?:off\b|discount\b)', re.I)
CODE_RE = re.compile(r'\bcode[: ]+([A-Z0-9]{3,12})\b', re.I)
HANDLE_RE = re.compile(r'@[A-Za-z0-9_.]{2,30}')


def _norm(s):
    return re.sub(r'\s+', ' ', (s or '')).strip().lower()


def build(page=None):
    """Return the rule context for one landing page."""
    page = page or load_page()
    allowed_prices = set()
    for p in page.get('price_strings', []):
        allowed_prices.add(p.replace(' ', '').lower())
    allowed_pct = set(_norm(x) for x in page['offer'].get('volume_ladder', []))
    allowed_offer = set(_norm(x) for x in ([page['offer']['headline']] + page['offer'].get('aliases', [])))

    rules = []

    def add(term, kind):
        rx = r'\b' + re.escape(term).replace(r'\ ', r'\s*') + r'\b'
        rules.append((re.compile(rx, re.I), kind, term))

    for b in BRANDS:
        add(b, 'wordmark')
    for p in PRODUCT_LINES:
        add(p, 'product_line')
    for c in CTA:
        add(c, 'cta')
    for p in PROMO:
        add(p, 'promo')
    for p in POLICY:
        add(p, 'policy')
    for c in page.get('claims_banned', []):
        add(c, 'banned_claim')

    return {'rules': rules, 'allowed_prices': allowed_prices,
            'allowed_pct': allowed_pct, 'allowed_offer': allowed_offer, 'page': page}


def scan(text, ctx):
    """Find every off-page brand/offer token in `text`. Returns a list of hit dicts."""
    t = text or ''
    hits = []
    for rx, kind, label in ctx['rules']:
        for m in rx.finditer(t):
            hits.append({'kind': kind, 'label': label,
                         'span': [m.start(), m.end()], 'text': m.group(0)})

    for m in PRICE_RE.finditer(t):
        if m.group(0).replace(' ', '').lower() not in ctx['allowed_prices']:
            hits.append({'kind': 'price', 'label': m.group(0),
                         'span': [m.start(), m.end()], 'text': m.group(0)})

    for m in PCT_RE.finditer(t):
        if _norm(m.group(0)) not in ctx['allowed_pct']:
            hits.append({'kind': 'discount', 'label': m.group(0),
                         'span': [m.start(), m.end()], 'text': m.group(0)})

    for m in CODE_RE.finditer(t):
        hits.append({'kind': 'code', 'label': m.group(1),
                     'span': [m.start(), m.end()], 'text': m.group(0)})

    for m in HANDLE_RE.finditer(t):
        hits.append({'kind': 'handle', 'label': m.group(0),
                     'span': [m.start(), m.end()], 'text': m.group(0)})

    # de-overlap: keep the longest match at each position
    hits.sort(key=lambda h: (h['span'][0], -(h['span'][1] - h['span'][0])))
    out = []
    end = -1
    for h in hits:
        if h['span'][0] >= end:
            out.append(h)
            end = h['span'][1]
    return out


# --- fuzzy brand matching for SPEECH ------------------------------------------------
# ASR mangles brand names it has never seen: "Halara" comes back as "Hilara", "Halora",
# "Hallara". Exact matching silently misses the single most important token in the clip,
# so speech gets a phonetic-ish second pass. Applied to audio ONLY - OCR text is reliable
# enough that fuzzy matching there would mute innocent words.
FUZZY_BRANDS = [b for b in BRANDS if len(b) >= 5 and ' ' not in b]
FUZZY_MIN_RATIO = 0.82


# Whisper manglings that difflib cannot reach. "Laura" against "halara" scores 0.73,
# under FUZZY_MIN_RATIO, and "Lara" is four letters so scan_fuzzy_brands never even
# looks at it -- its regex needs five. Both are also ordinary English words, so they
# are only read as the brand when a product noun or the word "brand" sits beside them.
# Measured in this corpus: "wearing my Laura leggings, 17 inch", "it's from the brand
# Lara", "They are from Marca Lara" (marca is Spanish for brand).
MANGLED = {
    'laura': 'halara', 'lara': 'halara', 'halaura': 'halara',
    'ultraskull': 'ultra sculpt', 'ultrascult': 'ultra sculpt',
}
MANGLE_CONTEXT = re.compile(
    r"\b(?:leggings?|tights?|pants?|sets?|shorts?|brand|marca|wearing|from|by)\b", re.I)
MANGLE_WINDOW = 45


def scan_mangled(text, ctx, exclude_spans=()):
    """Brand manglings that need a nearby product noun before they count."""
    hits = []
    for m in re.finditer(r"[A-Za-z][A-Za-z'\u2019]{2,20}", text or ''):
        word = m.group(0).lower().strip("'\u2019")
        label = MANGLED.get(word)
        if not label:
            continue
        if any(not (m.end() <= a or m.start() >= b) for a, b in exclude_spans):
            continue
        lo = max(0, m.start() - MANGLE_WINDOW)
        around = (text[lo:m.start()] + ' ' + text[m.end():m.end() + MANGLE_WINDOW])
        if not MANGLE_CONTEXT.search(around):
            continue
        hits.append({'kind': 'wordmark_mangled', 'label': label,
                     'span': [m.start(), m.end()], 'text': m.group(0)})
    # "ultra sculptural" -- the product line with an ASR suffix. A word-boundary match
    # on "ultra sculpt" cannot see it.
    for m in re.finditer(r"\bultra[\s-]*sculpt[a-z]*\b", text or '', re.I):
        if any(not (m.end() <= a or m.start() >= b) for a, b in exclude_spans):
            continue
        if m.group(0).lower().replace(' ', '').replace('-', '') == 'ultrasculpt':
            continue                      # scan() already has this one
        hits.append({'kind': 'wordmark_mangled', 'label': 'ultra sculpt',
                     'span': [m.start(), m.end()], 'text': m.group(0)})
    return hits


# OCR mangles the brand in ways the ASR matcher cannot reach, and differently. Measured
# on 24 videos whose captions are known to carry it: 64 of 559 brand fragments -- 11% --
# were spelled so that an exact match could not see them. Real examples, all from this
# corpus: HALARALEGGING, HALARASULTRASCULPT, "HALARAS BUTTERY SOFT", "Halera drop ped the
# price", "HALRA TUMMY CONTROL", Jalara, Halar.
#
# Rendered text carries far more signal than a phonetic guess, so this can be stricter
# than the ASR path AND reach further: the brand glued to the next word is still the
# brand, which is why a substring test on the letters-only form is the first check.
OCR_MIN_RATIO = 0.80
OCR_LETTERS = re.compile(r'[^a-z]+')


def _squash(text):
    return OCR_LETTERS.sub('', (text or '').lower())


def scan_ocr(text, ctx, targets=('halara',)):
    """Brand names as OCR renders them. Returns hits shaped like scan()."""
    import difflib
    raw = text or ''
    hits = []
    flat = _squash(raw)
    for t in targets:
        # 1. embedded or split across tokens: HALARALEGGING, "HALA RA"
        if t in flat:
            hits.append({'kind': 'wordmark_ocr', 'label': t,
                         'span': [0, len(raw)], 'text': raw})
            return hits
    # 2. a single token misread: Jalara, Halera, HALRA, Halar
    for m in re.finditer(r'[A-Za-z]{4,12}', raw):
        word = m.group(0).lower()
        for t in targets:
            if t in word:
                continue                       # check 1 already owns this
            if difflib.SequenceMatcher(None, word, t).ratio() >= OCR_MIN_RATIO:
                hits.append({'kind': 'wordmark_ocr', 'label': t,
                             'span': [m.start(), m.end()], 'text': m.group(0)})
                break
    return hits


def scan_fuzzy_brands(text, ctx, exclude_spans=()):
    """Catch ASR-mangled brand names. Returns hits shaped like scan()."""
    import difflib
    hits = []
    for m in re.finditer(r"[A-Za-z][A-Za-z'’]{4,20}", text or ''):
        word = m.group(0).lower().replace('’', "'")
        if any(not (m.end() <= a or m.start() >= b) for a, b in exclude_spans):
            continue
        for brand in FUZZY_BRANDS:
            if abs(len(word) - len(brand)) > 2:
                continue
            if word == brand:
                continue                       # exact match is scan()'s job
            if difflib.SequenceMatcher(None, word, brand).ratio() >= FUZZY_MIN_RATIO:
                hits.append({'kind': 'wordmark_fuzzy', 'label': brand,
                             'span': [m.start(), m.end()], 'text': m.group(0)})
                break
    return hits


if __name__ == '__main__':
    ctx = build()
    print('fuzzy check:')
    for probe in ['Hilara', 'Halora', 'Hallara', 'booty', 'Gymshart', 'Lululemom', 'lifting']:
        f = scan_fuzzy_brands(probe, ctx)
        print('   %-12s -> %s' % (probe, f[0]['label'] if f else '(no match)'))
    samples = [
        'Halara so cinched leggings $19.95 50% off link in bio code SAVE20 @halara_official free shipping',
        'These are $49.90 with buy 2 get 1 free and 20% off - keep this one',
    ]
    for s in samples:
        print()
        print(s)
        for h in scan(s, ctx):
            print('    %-14s %s' % (h['kind'], repr(h['text'])))
